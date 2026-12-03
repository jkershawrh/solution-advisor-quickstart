import asyncio
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request
import pytest
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
import graph

@pytest.fixture(scope="module")
def catalog_url():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port=sock.getsockname()[1]
    server=Path(__file__).resolve().parents[2]/"solution-tools/server.py"
    proc=subprocess.Popen([sys.executable,str(server)],env={**os.environ,"SERVICE_PORT":str(port)},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        url=f"http://127.0.0.1:{port}"
        for _ in range(100):
            if proc.poll() is not None: pytest.fail("catalog server exited")
            try:
                urllib.request.urlopen(url+"/health",timeout=1)
                break
            except OSError: time.sleep(.05)
        else: pytest.fail("catalog server did not become ready")
        yield url
    finally:
        proc.terminate()
        proc.wait(timeout=10)

def test_sdk_initialize_discover_call_and_invalid_input(catalog_url):
    async def run():
        async with streamable_http_client(catalog_url+"/mcp") as (read,write,_):
            async with ClientSession(read,write) as session:
                hello=await session.initialize()
                assert hello.serverInfo.name=="Solution Advisor Catalog"
                tools=await session.list_tools()
                assert {t.name for t in tools.tools}=={"intel_hardware_lookup","openshift_capabilities","reference_architectures"}
                response=await session.call_tool("reference_architectures",{"vertical":"retail"})
                assert not response.isError
                assert response.structuredContent["architecture"]["id"]=="pattern-retail-v1"
                invalid=await session.call_tool("reference_architectures",{"vertical":"invalid"})
                assert invalid.isError
    asyncio.run(run())

def test_agent_uses_real_sdk_transport(catalog_url,monkeypatch):
    monkeypatch.setattr(graph,"MCP_SERVER_URL",catalog_url)
    result=asyncio.run(graph._mcp_call("intel_hardware_lookup",{"family":"xeon6"}))
    assert result["products"][0]["id"]=="intel-xeon6"
