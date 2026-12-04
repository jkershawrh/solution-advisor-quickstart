"""Triforce Solution Tools — MCP tool server for Intel + Red Hat Solution Architect Agent.

Implements MCP JSON-RPC 2.0 over HTTP. Provides hardware lookup, OpenShift
capabilities, and joint reference architecture tools for solution design.

Loads all data from JSON files at startup — no hardcoded product data.
"""

import json
import os
import pathlib
from contextlib import asynccontextmanager
from typing import Literal, Any
from mcp.server.fastmcp import FastMCP
from starlette.responses import JSONResponse
from jsonschema import validate, ValidationError

CATALOG_VERSION = "2026-12-04.1"
from typing import Optional



SERVICE_PORT = int(os.environ.get("SERVICE_PORT", "8095"))
DATA_DIR = pathlib.Path(os.environ.get("DATA_DIR", str(pathlib.Path(__file__).parent / "data")))
CONTRACTS_DIR = pathlib.Path(os.environ.get("CONTRACTS_DIR", str(pathlib.Path(__file__).parent / "contracts")))

# Data stores — loaded from JSON at startup
INTEL_CATALOG: list[dict] = []
OPENSHIFT_CATALOG: dict[str, list[dict]] = {}
ARCHITECTURES: dict[str, dict] = {}

# Tool registry — loaded from contract schemas
TOOL_REGISTRY: dict[str, dict] = {}


async def load_data():
    global INTEL_CATALOG, OPENSHIFT_CATALOG, ARCHITECTURES

    with open(DATA_DIR / "intel_catalog.json") as f:
        INTEL_CATALOG = json.load(f)["products"]

    with open(DATA_DIR / "openshift_catalog.json") as f:
        OPENSHIFT_CATALOG = json.load(f)["capabilities"]

    with open(DATA_DIR / "architectures.json") as f:
        ARCHITECTURES = json.load(f)["architectures"]

    for schema_file in CONTRACTS_DIR.glob("*.json"):
        with open(schema_file) as f:
            schema = json.load(f)
        for tool in schema.get("tools", []):
            TOOL_REGISTRY[tool["name"]] = {
                "server": schema["name"],
                "tool": tool,
            }


@asynccontextmanager
async def lifespan(server):
    await load_data()
    yield {}


mcp = FastMCP("Solution Advisor Catalog", host=os.environ.get("SERVICE_HOST", "0.0.0.0"), port=SERVICE_PORT,
              stateless_http=True, json_response=True, lifespan=lifespan)


@mcp.custom_route("/health", methods=["GET"])
async def health(request):
    return JSONResponse({"status":"healthy", "tools":len(TOOL_REGISTRY), "catalog_version":CATALOG_VERSION})


@mcp.tool(structured_output=True)
def intel_hardware_lookup(family: Literal["xeon6"], use_case: Optional[str] = None) -> dict[str, Any]:
    """Return source-linked Intel family discovery inputs, not validated sizing."""
    args = {"family":family}
    if use_case is not None:
        args["use_case"] = use_case
    return execute_tool("intel_hardware_lookup", args)


@mcp.tool(structured_output=True)
def openshift_capabilities(capability_area: Literal["ai_ml","networking","storage","security","virtualization","edge"], detail_level: Literal["summary","detailed"] = "summary") -> dict[str, Any]:
    """Return source-linked platform capabilities and their review status."""
    return execute_tool("openshift_capabilities", {"capability_area":capability_area,"detail_level":detail_level})


@mcp.tool(structured_output=True)
def reference_architectures(vertical: Literal["retail","financial_services","manufacturing","healthcare","telco"], scale: Optional[Literal["small","medium","large"]] = None) -> dict[str, Any]:
    """Return a QuickStart-authored illustrative pattern, never validated sizing."""
    args = {"vertical":vertical}
    if scale is not None:
        args["scale"] = scale
    return execute_tool("reference_architectures", args)


def execute_tool(tool_name: str, arguments: dict) -> dict[str, Any]:
    """Execute an MCP tool and validate its input and output contracts."""
    contract = TOOL_REGISTRY[tool_name]["tool"]
    validate(arguments, contract["inputSchema"])
    result = _execute_tool(tool_name, arguments)
    validate(result, contract["outputSchema"])
    return result


def _execute_tool(tool_name: str, arguments: dict) -> dict[str, Any]:

    if tool_name == "intel_hardware_lookup":
        family = arguments.get("family", "xeon6")
        use_case = arguments.get("use_case")
        min_cores = arguments.get("min_cores")

        products = [p for p in INTEL_CATALOG if p["family"] == family]

        if use_case:
            products = [p for p in products if use_case in p.get("use_cases", [])]

        if min_cores is not None:
            products = [p for p in products if p.get("cores", 0) >= min_cores]

        return {"products": products, "catalog_version": CATALOG_VERSION}

    if tool_name == "openshift_capabilities":
        area = arguments.get("capability_area", "ai_ml")
        detail_level = arguments.get("detail_level", "summary")

        capabilities = OPENSHIFT_CATALOG.get(area, [])

        if detail_level == "summary":
            capabilities = [
                {key: c[key] for key in ("id", "name", "description", "when_to_use", "sources", "evidence_status", "excluded_hosts") if key in c}
                for c in capabilities
            ]

        return {"capability_area": area, "capabilities": capabilities, "catalog_version": CATALOG_VERSION}

    if tool_name == "reference_architectures":
        vertical = arguments.get("vertical", "healthcare")
        scale = arguments.get("scale")

        arch = ARCHITECTURES.get(vertical)
        if not arch:
            return {"vertical": vertical, "architecture": None, "error": f"No architecture found for vertical: {vertical}"}

        result = {"vertical": vertical, "architecture": dict(arch), "catalog_version": CATALOG_VERSION}

        if scale:
            result["architecture"]["requested_scale"] = scale
            result["architecture"]["scale_note"] = "User-selected context only; no node count or sizing is implied."

        return result

    return {"error": f"No implementation for tool: {tool_name}"}


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
