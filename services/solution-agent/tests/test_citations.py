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
