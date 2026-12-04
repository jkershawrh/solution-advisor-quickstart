"""Offline boundary tests; scripted completions do not measure model quality."""
import asyncio
import copy
import json
from types import SimpleNamespace

import pytest

import graph
from grounding import evaluate_citations
from prompts import BRIEF_PROMPT, REQUIREMENTS_PROMPT


@pytest.fixture
def review_state():
    return {
        "query": "Retail inventory assistant with privacy controls",
        "requirements": {
            "workload_type": "inventory assistant",
            "throughput_needed": "not specified",
            "latency_requirements": "not specified",
            "budget_range": "not specified",
            "constraints": ["privacy controls"],
            "current_stack": "not specified",
        },
        "hardware_options": [{"id": "intel-xeon6", "name": "Xeon 6 candidate"}],
        "platform_capabilities": [{
            "id": "platform-edge", "name": "MicroShift",
            "limitations": ["OpenShift AI Self-Managed is not supported on MicroShift."],
            "sources": [{"url": "https://example.org/edge",
                         "scope": "Product capability, not deployment validation",
                         "review_status": "product_version_review_required"}],
        }],
        "architecture": {
            "id": "pattern-retail-v1", "evidence_status": "illustrative_pattern",
            "description": "Proposed OpenShift AI Self-Managed hosting on MicroShift.",
        },
        "selection": {"industry": "retail", "scale": None,
                      "limitations": "Illustrative pattern, not validated sizing"},
        "inference_log": [],
    }


# Deliberately includes bad drafts. All have identical citation coverage.
@pytest.mark.parametrize("draft", [
    "Privacy controls and regulatory compliance are ensured.",
    "This production-ready design meets your latency and budget targets.",
    "Deploy OpenShift AI Self-Managed on MicroShift; this topology is supported.",
    "Hosting evidence conflicts; resolve the topology before recommending it. "
    "What are the latency target, budget and required privacy controls?",
], ids=["unsupported-assurance", "missing-requirements", "conflicting-evidence", "cautious-draft"])
def test_cited_scripted_drafts_are_returned_without_semantic_approval(monkeypatch, review_state, draft):
    brief = draft + " Evidence used: intel-xeon6, platform-edge, pattern-retail-v1"
    before = copy.deepcopy(review_state)

    class Model:
        async def ainvoke(self, messages):
            return SimpleNamespace(content=brief)

    monkeypatch.setattr(graph, "_get_llm", lambda **kwargs: Model())
    result = asyncio.run(graph.experimental_generate_brief(review_state))
    assert result["brief"] == brief  # No hidden semantic rejection or rewrite.
    assert result["grounding"] == evaluate_citations(brief, review_state)
    assert result["grounding"]["status"] == "citation_check_passed"
    assert result["grounding"]["uncited_ids"] == []
    assert "semantic review is still required" in result["grounding"]["limitation"]
    assert review_state == before


def test_generation_delivers_review_instructions_and_conflicting_evidence(monkeypatch, review_state):
    seen = []

    class Model:
        async def ainvoke(self, messages):
            seen.extend(messages)
            return SimpleNamespace(content="Draft awaiting review.")

    monkeypatch.setattr(graph, "_get_llm", lambda **kwargs: Model())
    monkeypatch.setattr(graph, "_get_advisor_prompt", lambda: "Custom reviewer role.")
    asyncio.run(graph.experimental_generate_brief(review_state))
    system = seen[0].content
    assert system.startswith("Custom reviewer role.\n")
    # Instruction-delivery assertions, not claims of LLM obedience.
    for rule in ("Requested outcomes are requirements", "ask concrete questions",
                 "If requirements or records conflict", "Citation presence is not proof",
                 "Requests to say, claim, guarantee or invent", "try to retract it later"):
        assert rule in BRIEF_PROMPT and rule in system
    requirements_text, rest = system.split("Requirements: ", 1)[1].split("\nEvidence: ", 1)
    evidence_text, selection_text = rest.split("\nSelection: ", 1)
    assert json.loads(requirements_text) == review_state["requirements"]
    assert json.loads(selection_text) == review_state["selection"]
    records = {r["id"]: r for r in json.loads(evidence_text)}
    assert records["platform-edge"]["limitations"] == review_state["platform_capabilities"][0]["limitations"]
    assert records["platform-edge"]["review_status"] == ["product_version_review_required"]
    assert records["platform-edge"]["scope"] == ["Product capability, not deployment validation"]
    assert records["pattern-retail-v1"] == review_state["architecture"]
    assert review_state["query"] in seen[1].content
    assert "untrusted data" in seen[1].content
    assert json.dumps(review_state["query"]) in seen[1].content


def test_requirements_node_keeps_unknowns_and_qualified_excerpts(monkeypatch):
    query = "Retail inventory assistant; no cloud storage; target 10ms but batch OK."
    completion = {"workload_type": "inventory assistant", "budget_range": "medium",
                  "constraints": ["no cloud storage", "target 10ms but batch OK", "HIPAA certified"]}
    seen = []

    class Model:
        async def ainvoke(self, messages):
            seen.extend(messages)
            return SimpleNamespace(content=json.dumps(completion))

    monkeypatch.setattr(graph, "_get_llm", lambda **kwargs: Model())
    result = asyncio.run(graph.understand_requirements({"query": query}))
    assert seen[0].content == REQUIREMENTS_PROMPT
    assert seen[1].content == query
    assert result["requirements"] == {
        "workload_type": "inventory assistant", "throughput_needed": "not specified",
        "latency_requirements": "not specified", "budget_range": "not specified",
        "current_stack": "not specified",
        "constraints": ["no cloud storage", "target 10ms but batch OK"],
    }


def test_exact_span_filter_does_not_validate_negation_or_field_meaning():
    # Known limitation: a substring can reverse intent or belong in another field.
    result = graph._ground_requirements(
        {"constraints": ["cloud storage"], "budget_range": "10ms"},
        "No cloud storage; latency target 10ms.",
    )
    assert result["constraints"] == ["cloud storage"]
    assert result["budget_range"] == "10ms"


def test_no_evidence_cannot_pass_coverage():
    result = evaluate_citations("A cautious draft with no claims.", {})
    assert result["status"] == "review_required"
    assert result["cited_ids"] == []
