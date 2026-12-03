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
                       'invalid tool input', '422 clarification', '502 without model'],
            'live_model_test': False}))
    finally:
        for container in reversed(created):
            subprocess.run(['podman', 'rm', '-f', container], check=False, stdout=subprocess.DEVNULL)
        subprocess.run(['podman', 'network', 'rm', name], check=False, stdout=subprocess.DEVNULL)


if __name__ == '__main__':
    main()
