#!/usr/bin/env python3
"""Exercise built images together without credentials or an external model.

Requires the development requirements (MCP SDK) and Podman. This verifies transport,
non-root startup and fail-closed behavior, not live model quality or OpenShift SCCs.
"""
import argparse
import asyncio
import json
import subprocess
import time
import urllib.error
import urllib.request
import uuid
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


def command(*args):
    return subprocess.check_output(['podman', *args], text=True).strip()


async def check_mcp(url):
    async with streamable_http_client(url + '/mcp') as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool('reference_architectures', {'vertical': 'retail'})
            assert not result.isError
            assert result.structuredContent['architecture']['id'] == 'pattern-retail-v1'
            invalid = await session.call_tool('reference_architectures', {'vertical': 'invalid'})
            assert invalid.isError


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--prefix', required=True)
    parser.add_argument('--tag', required=True)
    args = parser.parse_args()
    name = 'advisor-smoke-' + uuid.uuid4().hex[:10]
    created = []
    command('network', 'create', name)
    try:
        for component in ('tools', 'agent', 'ui'):
            container = name + '-' + component
            extra = []
            if component == 'agent':
                extra = ['-e', 'MCP_SERVER_URL=http://solution-tools:8095']
            if component == 'ui':
                extra = ['-p', '127.0.0.1::8080']
            command('run', '-d', '--platform', 'linux/amd64', '--user', '10001:0',
                    '--network', name, '--network-alias', 'solution-' + component,
                    '--name', container, *extra, f'{args.prefix}-{component}:{args.tag}')
            created.append(container)
        inspection = json.loads(command('inspect', name + '-ui'))[0]
        port = inspection['NetworkSettings']['Ports']['8080/tcp'][0]['HostPort']
        url = 'http://127.0.0.1:' + port
        for attempt in range(60):
            try:
                with urllib.request.urlopen(url + '/api/v1/tools', timeout=2) as response:
                    tools = json.load(response)
                assert tools
                break
            except (OSError, AssertionError):
                time.sleep(.5)
        else:
            raise RuntimeError('UI/agent/MCP chain did not become ready')
        with urllib.request.urlopen(url, timeout=5) as response:
            assert b'<html' in response.read()
        asyncio.run(check_mcp(url))
        # Exercise the packaged gate with real MCP records and a clearly synthetic
        # extraction fixture. This is not a live model or semantic-quality test.
        gate_code = """
import asyncio, json
import graph
async def check():
    state = {'query':'Retail inventory records with privacy controls',
             'industry':'retail', 'scale':None, 'requirements':{}, 'inference_log':[]}
    for step in (graph.lookup_hardware, graph.lookup_platform, graph.get_architecture):
        state.update(await step(state))
    result = await graph.generate_brief(state)
    assert result['evidence_check']['status'] == 'needs_review'
    assert result['evidence_check']['response_kind'] == 'discovery_summary'
    assert result['evidence_check']['topology_unresolved']
    assert 'source_review_required' in result['evidence_check']['reason_codes']
    assert not any(entry.get('model') for entry in result['inference_log'])
    assert result['grounding']['status'] == 'citation_check_passed'
    state['architecture']['topology'][0]['host'] = 'microshift'
    blocked = await graph.generate_brief(state)
    assert blocked['evidence_check']['status'] == 'blocked'
    assert blocked['evidence_check']['conflicts'][0]['record_ids'] == ['pattern-retail-v1','platform-ai_ml']
    print(json.dumps({'packaged_evidence_gate':'passed','model_inference':False}))
asyncio.run(check())
"""
        gate_result = json.loads(command('exec', name + '-agent', 'python3.12', '-c', gate_code))
        assert gate_result['packaged_evidence_gate'] == 'passed'
        for payload, expected in [({'query': 'An unspecified workload'}, 422),
                                  ({'query': 'Retail inventory assistant', 'industry': 'retail'}, 502)]:
            request = urllib.request.Request(url + '/api/v1/advise',
                data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'})
            try:
                urllib.request.urlopen(request, timeout=10)
            except urllib.error.HTTPError as error:
                assert error.code == expected, (error.code, expected)
                assert 'brief' not in json.load(error)
            else:
                raise AssertionError('Expected fail-closed response')
        print(json.dumps({'status': 'passed', 'uid': '10001:0',
            'checks': ['UI HTTP', 'agent-to-MCP discovery', 'MCP call through nginx',
                       'packaged discovery/conflict gate with real MCP and synthetic extraction',
                       'invalid tool input', '422 clarification', '502 without model'],
            'live_model_test': False}))
    finally:
        for container in reversed(created):
            subprocess.run(['podman', 'rm', '-f', container], check=False, stdout=subprocess.DEVNULL)
        subprocess.run(['podman', 'network', 'rm', name], check=False, stdout=subprocess.DEVNULL)


if __name__ == '__main__':
    main()
