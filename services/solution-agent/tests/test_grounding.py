import asyncio
import importlib.util
import json
from pathlib import Path
import pytest
import jsonschema
import graph

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("catalog_server", ROOT / "solution-tools/server.py")
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)

@pytest.fixture(autouse=True)
def catalogs():
    asyncio.run(server.load_data())

def test_ambiguous_industry_requires_choice():
    assert graph._select_vertical("retail and healthcare", "AI") is None

def test_edge_does_not_mean_manufacturing():
    assert graph._select_vertical("edge inference", "AI") is None

def test_explicit_selection_and_no_invented_scale(monkeypatch):
    seen = []
    async def call(name, arguments):
        seen.append(arguments)
        return server.execute_tool(name, arguments)
    monkeypatch.setattr(graph, "_mcp_call", call)
    result = asyncio.run(graph.get_architecture({"query":"healthcare and retail", "industry":"retail", "scale":None, "requirements":{}, "inference_log":[]}))
    assert seen == [{"vertical":"retail"}]
    assert result["selection"]["basis"] == "explicit industry selection"
    assert result["selection"]["scale"] is None
    assert result["architecture"]["evidence_status"] == "illustrative_pattern"

@pytest.mark.parametrize("tool,args", [
    ("intel_hardware_lookup", {"family":"xeon6"}),
    ("openshift_capabilities", {"capability_area":"ai_ml", "detail_level":"summary"}),
    ("reference_architectures", {"vertical":"retail"}),
])
def test_tool_outputs_match_contract_and_keep_sources(tool,args):
    result=server.execute_tool(tool,args)
    schema=server.TOOL_REGISTRY[tool]["tool"]["outputSchema"]
    jsonschema.validate(result,schema)
    records=result.get("products", result.get("capabilities", [result.get("architecture")]))
    assert records
    for record in records:
        assert record["sources"]
        assert record["evidence_status"]
        assert "count_per_site" not in json.dumps(record)
        assert "resource_requirements" not in record

def test_invalid_tool_arguments_are_rejected():
    with pytest.raises(jsonschema.ValidationError):
        server.execute_tool("reference_architectures", {"vertical":"unknown"})


def test_model_failure_does_not_call_any_tool(monkeypatch):
    class Failed:
        async def ainvoke(self,messages): raise RuntimeError("provider failure")
    monkeypatch.setattr(graph,"_get_llm",lambda **kw:Failed())
    async def forbidden(*args,**kwargs): pytest.fail("tool called after model failed")
    monkeypatch.setattr(graph,"_mcp_call",forbidden)
    async def run():
        workflow=await graph.build_graph()
        await workflow.ainvoke({"query":"retail", "inference_log":[]})
    with pytest.raises(RuntimeError): asyncio.run(run())


def test_complete_workflow_preserves_catalog_evidence(monkeypatch):
    from types import SimpleNamespace
    calls = []
    class Model:
        async def ainvoke(self, messages):
            calls.append(messages)
            if len(calls) == 1:
                return SimpleNamespace(content='{"workload_type":"AI inference"}')
            assert "pattern-retail-v1" in messages[0].content
            assert "product_version_review_required" in messages[0].content
            return SimpleNamespace(content="Illustrative retail draft citing pattern-retail-v1; validate before use.")
    monkeypatch.setattr(graph, "_get_llm", lambda **kw: Model())
    async def call(name, arguments):
        return server.execute_tool(name, arguments)
    monkeypatch.setattr(graph, "_mcp_call", call)
    async def run():
        workflow = await graph.build_graph()
        return await workflow.ainvoke({"query":"retail inventory records with privacy controls", "industry":"retail", "scale":None, "inference_log":[]})
    result=asyncio.run(run())
    assert len(calls)==1
    assert result["evidence_check"]["response_kind"] == "discovery_summary"
    assert result["selection"]["scale"] is None
    assert result["catalog_version"] == "2026-12-04.1"
    assert {x["arguments"]["capability_area"] for x in result["inference_log"] if x.get("tool")=="openshift_capabilities"} == {"ai_ml","storage","security"}
    assert all(x.get("result") for x in result["inference_log"] if x.get("tool"))


def test_api_requires_industry_before_inference(monkeypatch):
    from fastapi.testclient import TestClient
    import agent
    class Forbidden:
        async def ainvoke(self,state): pytest.fail("model should not be invoked")
    monkeypatch.setattr(agent,"solution_graph",Forbidden())
    response=TestClient(agent.app).post("/api/v1/advise",json={"query":"A generic application"})
    assert response.status_code==422
    assert "Select one industry" in response.json()["detail"]


def test_api_does_not_expose_provider_error(monkeypatch):
    from fastapi.testclient import TestClient
    import agent
    class Failed:
        async def ainvoke(self,state): raise RuntimeError("secret-token")
    monkeypatch.setattr(agent,"solution_graph",Failed())
    response=TestClient(agent.app).post("/api/v1/advise",json={"query":"Retail inventory","industry":"retail"})
    assert response.status_code==502
    assert "secret-token" not in response.text


def test_chart_scopes_resources_and_references_existing_secret():
    import shutil, subprocess, yaml
    if not shutil.which("helm"):
        pytest.fail("helm is required for the QuickStart test suite")
    root=ROOT.parent
    args=["helm","template","advisor",str(root/"chart"),"--namespace","quickstart-test"]
    for item in ("model.name=test", "model.endpoint=https://example.invalid/v1", "model.existingSecret=existing-key", "images.agent=example.invalid/agent:test", "images.tools=example.invalid/tools:test", "images.ui=example.invalid/ui:test"):
        args.extend(["--set",item])
    args.extend(["--set", "imagePullSecrets[0].name=registry-access"])
    docs=list(yaml.safe_load_all(subprocess.check_output(args,text=True)))
    assert len([d for d in docs if d["kind"]=="Deployment"])==3
    assert len([d for d in docs if d["kind"]=="Route"])==1
    route=next(d for d in docs if d["kind"]=="Route")
    assert route["metadata"]["annotations"]["haproxy.router.openshift.io/timeout"]=="300s"
    assert not any(d["kind"] in ("Namespace","Secret","ClusterRole","ClusterRoleBinding") for d in docs)
    deployment=next(d for d in docs if d["kind"]=="Deployment" and d["metadata"]["name"]=="advisor-agent")
    assert deployment["spec"]["template"]["spec"]["imagePullSecrets"] == [{"name":"registry-access"}]
    env=deployment["spec"]["template"]["spec"]["containers"][0]["env"]
    key=next(x for x in env if x["name"]=="LITELLM_API_KEY")
    assert key["valueFrom"]["secretKeyRef"]["name"]=="existing-key"
