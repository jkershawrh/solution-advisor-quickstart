import asyncio
import pytest
import graph


def test_rpc_error_stops_workflow():
    with pytest.raises(RuntimeError):
        graph._unwrap_mcp_result({"error": {"code": -32602, "message": "bad tool"}})


def test_tool_error_stops_workflow():
    with pytest.raises(RuntimeError):
        graph._unwrap_mcp_result({"result": {"isError": True, "content": []}})


def test_malformed_requirements_are_rejected():
    with pytest.raises(ValueError):
        graph._extract_json("not JSON")


def test_unknown_domain_is_not_healthcare():
    assert graph._select_vertical("An unspecified application", "unknown") is None


def test_failed_model_stops_before_tools(monkeypatch):
    class FailedModel:
        async def ainvoke(self, messages):
            raise RuntimeError("provider rejected secret-token")
    monkeypatch.setattr(graph, "_get_llm", lambda **kwargs: FailedModel())
    with pytest.raises(RuntimeError, match="Requirement extraction failed"):
        asyncio.run(graph.understand_requirements({"query": "retail", "inference_log": []}))
