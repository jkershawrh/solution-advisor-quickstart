from grounding import evaluate_citations

STATE={"hardware_options":[{"id":"intel-xeon6","sources":[{"url":"https://example.org/doc"}]}], "architecture":{"id":"pattern-retail-v1","sources":[]}}

def test_citation_coverage_is_not_factual_validation():
    result=evaluate_citations("[intel-xeon6] [pattern-retail-v1] https://example.org/doc",STATE)
    assert result["status"]=="citation_check_passed"
    assert "does not establish factual correctness" in result["limitation"]

def test_missing_fabricated_and_unknown_url_require_review():
    result=evaluate_citations("[intel-made-up] https://untrusted.invalid/claim",STATE)
    assert result["status"]=="review_required"
    assert result["unknown_ids"]==["intel-made-up"]
    assert result["unknown_urls"]==["https://untrusted.invalid/claim"]
    assert result["uncited_ids"]==["intel-xeon6","pattern-retail-v1"]


def test_invented_requirements_are_removed():
    from graph import _ground_requirements
    requirements={"workload_type":"inventory assistant", "latency_requirements":"sub-100ms", "budget_range":"medium", "current_stack":"on-premises", "constraints":["privacy controls","HIPAA compliance"]}
    grounded=_ground_requirements(requirements,"We need an inventory assistant with privacy controls")
    assert grounded["workload_type"]=="inventory assistant"
    assert grounded["latency_requirements"]=="not specified"
    assert grounded["budget_range"]=="not specified"
    assert grounded["current_stack"]=="not specified"
    assert grounded["constraints"]==["privacy controls"]


def test_truncated_completion_is_not_a_successful_brief():
    from types import SimpleNamespace
    import pytest
    from graph import _checked_text
    with pytest.raises(ValueError,match="truncated"):
        _checked_text(SimpleNamespace(content="unfinished",response_metadata={"finish_reason":"length"}))


def test_citation_contract_uses_only_observed_record_ids(monkeypatch):
    import asyncio
    from types import SimpleNamespace
    import graph
    class Model:
        async def ainvoke(self,messages):
            assert '"intel-xeon6"' in messages[0].content
            assert '"pattern-retail-v1"' in messages[0].content
            assert "Do not generate URLs" in messages[0].content
            return SimpleNamespace(content="Draft. Evidence used: intel-xeon6, pattern-retail-v1",response_metadata={"finish_reason":"stop"})
    monkeypatch.setattr(graph,"_get_llm",lambda **kw:Model())
    result=asyncio.run(graph.experimental_generate_brief({**STATE,"query":"retail inventory","inference_log":[]}))
    assert result["grounding"]["status"]=="citation_check_passed"
