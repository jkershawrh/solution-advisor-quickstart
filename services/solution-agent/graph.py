"""LangGraph StateGraph for the Solution Architect Agent.

Linear pipeline: understand requirements -> lookup hardware ->
lookup platform -> get architecture -> generate brief.
Inference uses the configured external endpoint; hardware is not inferred.
"""

import json
import logging
import re
import os
import time
from pathlib import Path
from typing import Optional

import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from grounding import evaluate_citations
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph
from typing_extensions import TypedDict

from prompts import BRIEF_PROMPT, REQUIREMENTS_PROMPT

logger = logging.getLogger("solution-agent.graph")

LITELLM_API_BASE = os.environ.get("LITELLM_API_BASE", "")
LITELLM_API_KEY = os.environ.get("LITELLM_API_KEY", "")
ADVISOR_MODEL = os.environ.get("ADVISOR_MODEL", "")
MCP_SERVER_URL = os.environ.get("MCP_SERVER_URL", "http://solution-tools:8095")
PROMPT_PATH = os.environ.get("PROMPT_PATH", "/etc/advisor/system_prompt")


class SolutionState(TypedDict):
    messages: list
    query: str
    industry: Optional[str]
    scale: Optional[str]
    selection: dict
    catalog_version: str
    grounding: dict
    requirements: Optional[dict]
    hardware_options: list
    platform_capabilities: list
    architecture: Optional[dict]
    brief: Optional[str]
    inference_log: list


def _get_llm(max_tokens: int = 2048) -> ChatOpenAI:
    if not LITELLM_API_BASE or not ADVISOR_MODEL:
        raise RuntimeError("Configure model endpoint and authorized model name")
    return ChatOpenAI(
        model=ADVISOR_MODEL,
        base_url=LITELLM_API_BASE.rstrip("/") if LITELLM_API_BASE.rstrip("/").endswith("/v1") else f"{LITELLM_API_BASE.rstrip(chr(47))}/v1",
        api_key=LITELLM_API_KEY or "no-key",
        temperature=0.1,
        max_tokens=max_tokens,
        timeout=60,
        max_retries=0,
    )


def _safe_llm_error(exc: Exception) -> str:
    """Return a bounded diagnostic without exposing the configured credential."""
    message = str(exc)
    if LITELLM_API_KEY:
        message = message.replace(LITELLM_API_KEY, "[redacted]")
    return message[:500]


def _get_advisor_prompt() -> str:
    """Return the learner-managed advisor prompt when one is mounted."""
    prompt_file = Path(PROMPT_PATH)
    if prompt_file.is_file():
        prompt = prompt_file.read_text().strip()
        if prompt:
            return prompt
    return "You are a Red Hat + Intel Solution Architect."


def _unwrap_mcp_result(payload: dict) -> dict:
    """Return the machine-readable payload from a JSON-RPC MCP response."""
    if payload.get("error"):
        raise RuntimeError("MCP request failed")
    result = payload.get("result", payload)
    if not isinstance(result, dict) or result.get("isError"):
        raise RuntimeError("MCP tool failed")
    if isinstance(result, dict) and isinstance(result.get("structuredContent"), dict):
        structured = result["structuredContent"]
        if structured.get("error"):
            raise RuntimeError("Catalog lookup failed")
        return structured
    return result


def _select_vertical(query: str, workload: str) -> Optional[str]:
    """Choose the reference-architecture vertical from all customer context."""
    context = query.lower()
    patterns = {
        "financial_services": r"\b(financial|fraud|banking|insurance)\b",
        "retail": r"\b(retail|stores?|inventory)\b",
        "manufacturing": r"\b(manufacturing|manufacturers?|factories|factory|maintenance)\b",
        "telco": r"\b(telco|telecom|telecommunications|5g)\b",
        "healthcare": r"\b(healthcare|clinical|medical|hospital)\b",
    }
    matches = [name for name, pattern in patterns.items() if re.search(pattern, context)]
    return matches[0] if len(matches) == 1 else None


def _capability_areas(query: str) -> list[str]:
    areas = ["ai_ml"]  # This QuickStart is specifically an AI advisory workflow.
    patterns = {"edge": r"\b(edge|stores?|factories|factory)\b",
                "security": r"\b(security|privacy|regulated|confidential)\b",
                "storage": r"\b(storage|persistent|documents?|records?)\b",
                "virtualization": r"\b(vms?|virtualization|virtual machines?)\b",
                "networking": r"\b(network|networking|traffic)\b"}
    return areas + [key for key, pattern in patterns.items() if re.search(pattern, query.lower())]



async def _mcp_call(tool_name: str, arguments: dict) -> dict:
    """Call an MCP tool via JSON-RPC 2.0."""
    try:
        async with asyncio.timeout(30):
            async with streamable_http_client(f"{MCP_SERVER_URL.rstrip('/')}/mcp") as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    result = await session.call_tool(tool_name, arguments)
                    return _unwrap_mcp_result({"result":result.model_dump(by_alias=True)})
    except Exception as e:
        raise RuntimeError("Catalog service unavailable or invalid response") from e


async def list_catalog_tools() -> dict:
    async with asyncio.timeout(15):
        async with streamable_http_client(f"{MCP_SERVER_URL.rstrip('/')}/mcp") as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.list_tools()
                return {"tools":[tool.model_dump(by_alias=True) for tool in result.tools]}


def _extract_json(text: str) -> dict:
    """Extract a JSON object from LLM output."""
    text = text.strip()
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            pass
    raise ValueError("Model did not return a requirements object")

def _checked_text(response) -> str:
    metadata = getattr(response, "response_metadata", {}) or {}
    if metadata.get("finish_reason") in {"length", "content_filter"}:
        raise ValueError("Model output was truncated or filtered")
    if not isinstance(response.content, str) or not response.content.strip():
        raise ValueError("Model returned no text")
    return response.content.strip()


def _ground_requirements(requirements: dict, query: str) -> dict:
    """Only retain exact user-provided spans; inferred values remain unknown."""
    result = {}
    for field in ("workload_type", "throughput_needed", "latency_requirements", "budget_range", "current_stack"):
        value = requirements.get(field)
        result[field] = value if isinstance(value, str) and value.strip() and value.casefold() in query.casefold() else "not specified"
    constraints = requirements.get("constraints", [])
    result["constraints"] = [x for x in constraints if isinstance(x, str) and x.strip() and x.casefold() in query.casefold()] if isinstance(constraints, list) else []
    return result


async def understand_requirements(state: SolutionState) -> dict:
    """Node 1: LLM extracts structured requirements from the customer query."""
    llm = _get_llm(max_tokens=512)
    start = time.monotonic()
    try:
        response = await llm.ainvoke([
            SystemMessage(content=REQUIREMENTS_PROMPT),
            HumanMessage(content=state["query"]),
        ])
        latency_ms = int((time.monotonic() - start) * 1000)
        requirements = _extract_json(_checked_text(response))
        if not isinstance(requirements.get("workload_type"), str) or not requirements["workload_type"].strip():
            raise ValueError("Missing workload type")
        requirements = _ground_requirements(requirements, state["query"])
    except Exception as exc:
        error = _safe_llm_error(exc)
        logger.error("RACMaaS requirement extraction failed: %s", error)
        raise RuntimeError("Requirement extraction failed") from exc

    return {
        "requirements": requirements,
        "messages": [AIMessage(content=f"Requirements: {json.dumps(requirements)}")],
        "inference_log": state.get("inference_log", []) + [{
            "node": "understand_requirements", "model": ADVISOR_MODEL,
            "latency_ms": latency_ms,
            "finish_reason": (getattr(response, "response_metadata", {}) or {}).get("finish_reason"),
            **({"error": error} if "error" in locals() else {}),
        }],
    }

async def lookup_hardware(state: SolutionState) -> dict:
    """Node 2: MCP tool call to find matching Intel hardware."""
    arguments = {"family": "xeon6"}
    start = time.monotonic()
    result = await _mcp_call("intel_hardware_lookup", arguments)
    return {"hardware_options": result["products"],
            "inference_log": state.get("inference_log", []) + [{"node":"lookup_hardware", "tool":"intel_hardware_lookup", "arguments":arguments, "result":result, "latency_ms":int((time.monotonic()-start)*1000)}]}


async def lookup_platform(state: SolutionState) -> dict:
    caps, logs = [], list(state.get("inference_log", []))
    for area in _capability_areas(state["query"]):
        arguments = {"capability_area":area,"detail_level":"detailed"}
        start = time.monotonic()
        result = await _mcp_call("openshift_capabilities", arguments)
        caps.extend(result["capabilities"])
        logs.append({"node":"lookup_platform", "tool":"openshift_capabilities", "arguments":arguments, "result":result, "latency_ms":int((time.monotonic()-start)*1000)})
    return {"platform_capabilities":caps,"inference_log":logs}


async def get_architecture(state: SolutionState) -> dict:
    vertical = state.get("industry") or _select_vertical(state["query"], "")
    if vertical is None:
        raise ValueError("Select one supported industry")
    arguments = {"vertical":vertical}
    if state.get("scale"):
        arguments["scale"] = state["scale"]
    start = time.monotonic()
    result = await _mcp_call("reference_architectures", arguments)
    selection = {"industry":vertical, "basis":"explicit industry selection" if state.get("industry") else "unambiguous industry keyword in user request", "scale":state.get("scale"), "policy_version":"industry-pattern-v1", "limitations":"Illustrative pattern selected by industry, not a validated fit or sizing recommendation"}
    return {"architecture":result["architecture"], "catalog_version":result["catalog_version"], "selection":selection,
            "inference_log":state.get("inference_log", []) + [{"node":"get_architecture", "tool":"reference_architectures", "arguments":arguments,"result":result,"latency_ms":int((time.monotonic()-start)*1000)}]}


async def generate_brief(state: SolutionState) -> dict:
    """Node 5: LLM synthesizes all tool results into a solution brief."""
    task_context = BRIEF_PROMPT.format(
        requirements=json.dumps(state.get("requirements", {}), indent=2),
        hardware_options=json.dumps(state.get("hardware_options", []), indent=2),
        platform_capabilities=json.dumps(state.get("platform_capabilities", []), indent=2),
        architecture=json.dumps(state.get("architecture", {}), indent=2),
    )
    prompt = f"{_get_advisor_prompt()}\n\n{task_context}\nSelection rationale: {json.dumps(state.get('selection', {}))}"
    records = state.get("hardware_options", []) + state.get("platform_capabilities", []) + [state.get("architecture", {})]
    citation_ids = [record["id"] for record in records if record.get("id")]
    prompt += "\nOUTPUT CONTRACT: Cite only these exact record IDs: " + json.dumps(citation_ids) + ". End with an Evidence used line listing all of them. Do not generate URLs or markdown links; the application displays the authoritative source URLs separately. Do not invent latency, budget, sizing, or compatibility claims."
    llm = _get_llm(max_tokens=2048)
    start = time.monotonic()
    try:
        response = await llm.ainvoke([
            SystemMessage(content=prompt),
            HumanMessage(content=f"Generate the solution brief for: {state['query']}"),
        ])
        latency_ms = int((time.monotonic() - start) * 1000)
        brief = _checked_text(response)
        if not brief:
            raise ValueError("Empty model response")
    except Exception as exc:
        error = _safe_llm_error(exc)
        logger.error("RACMaaS brief generation failed: %s", error)
        raise RuntimeError("Brief generation failed") from exc

    return {
        "brief": brief,
        "grounding": evaluate_citations(brief, state),
        "messages": [AIMessage(content=brief)],
        "inference_log": state.get("inference_log", []) + [{
            "node": "generate_brief", "model": ADVISOR_MODEL,
            "latency_ms": latency_ms,
            "finish_reason": (getattr(response, "response_metadata", {}) or {}).get("finish_reason"),
            **({"error": error} if "error" in locals() else {}),
        }],
    }

async def build_graph():
    """Build and compile the solution architect StateGraph."""
    builder = StateGraph(SolutionState)
    builder.add_node("understand_requirements", understand_requirements)
    builder.add_node("lookup_hardware", lookup_hardware)
    builder.add_node("lookup_platform", lookup_platform)
    builder.add_node("get_architecture", get_architecture)
    builder.add_node("generate_brief", generate_brief)

    builder.set_entry_point("understand_requirements")
    builder.add_edge("understand_requirements", "lookup_hardware")
    builder.add_edge("lookup_hardware", "lookup_platform")
    builder.add_edge("lookup_platform", "get_architecture")
    builder.add_edge("get_architecture", "generate_brief")
    builder.add_edge("generate_brief", END)

    return builder.compile()
