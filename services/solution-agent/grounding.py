"""Deterministic citation coverage, not a factual-correctness evaluator.

An ID anywhere in the brief counts, including a list of unused candidates. No
claim/source entailment, requirements completeness or conflict resolution is
checked. Model output needs separate semantic review even when this check passes.
"""
import re


def evaluate_citations(brief: str, state: dict) -> dict:
    """Report syntactic coverage without approving or rewriting the brief.

    ``citation_check_passed`` means expected IDs were found and no recognized
    unknown IDs or unlisted URLs were found. It is not a recommendation verdict.
    """
    records = state.get("hardware_options", []) + state.get("platform_capabilities", []) + [state.get("architecture", {})]
    expected = {r["id"] for r in records if r.get("id")}
    cited = set(re.findall(r"(?<![\w-])(?:intel-[a-z0-9-]+|platform-[a-z0-9_-]+|pattern-[a-z0-9_-]+)(?![\w-])", brief))
    allowed_urls = {source["url"].rstrip("/") for r in records for source in r.get("sources", [])}
    urls = {url.rstrip("/.,;:") for url in re.findall(r"https?://[^\s<>)\]\"']+", brief)}
    missing, unknown = expected - cited, cited - expected
    unknown_urls = urls - allowed_urls
    return {"status":"citation_check_passed" if expected and not (missing or unknown or unknown_urls) else "review_required",
            "cited_ids":sorted(cited & expected), "uncited_ids":sorted(missing), "unknown_ids":sorted(unknown), "unknown_urls":sorted(unknown_urls),
            "limitation":"Checks citation coverage only; does not establish factual correctness, suitability, sizing, or product support. Does not check claim-source agreement, missing requirements, unsupported assurances, or conflicting evidence; semantic review is still required."}
