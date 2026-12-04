#!/usr/bin/env python3
"""Run the local application; never installs, downloads or starts a model."""
import argparse
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def environment(path):
    values = {}
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            key, sep, value = line.partition('=')
            if not sep or not key.strip().isidentifier():
                raise ValueError('Invalid environment file; use KEY=value lines')
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            values[key.strip()] = value
    return {**values, **os.environ}  # Exported values override the file; no shell evaluation.


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--env-file', type=Path, default=ROOT / '.env')
    parser.add_argument('--port', type=int, default=8080)
    parser.add_argument('--agent-port', type=int, default=8082)
    parser.add_argument('--tools-port', type=int, default=8095)
    args = parser.parse_args()
    env = environment(args.env_file)
    if not env.get('LITELLM_API_BASE') or not env.get('ADVISOR_MODEL'):
        parser.error('Set LITELLM_API_BASE and ADVISOR_MODEL in .env or your environment')
    ports = [args.port, args.agent_port, args.tools_port]
    if len(set(ports)) != 3 or any(not 1024 <= p <= 65535 for p in ports):
        parser.error('Use three distinct ports between 1024 and 65535')
    for port in ports:
        with socket.socket() as sock:
            try:
                sock.bind(('127.0.0.1', port))
            except OSError:
                parser.error(f'Local port {port} is unavailable; choose another port')
    env.update(SERVICE_HOST='127.0.0.1', MCP_SERVER_URL=f'http://127.0.0.1:{args.tools_port}',
               LOCAL_AGENT_URL=f'http://127.0.0.1:{args.agent_port}')
    children = []
    def stop(signum, frame):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, stop)
    try:
        for component, port in [('tools', args.tools_port), ('agent', args.agent_port)]:
            filename = 'server.py' if component == 'tools' else 'agent.py'
            children.append(subprocess.Popen([sys.executable, str(ROOT / 'services' / ('solution-' + component) / filename)],
                env={**env, 'SERVICE_PORT':str(port)}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        children.append(subprocess.Popen([sys.executable, '-m', 'uvicorn', 'local_ui:app', '--app-dir', str(ROOT / 'scripts'),
            '--host','127.0.0.1','--port',str(args.port)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
        for _ in range(100):
            if any(p.poll() is not None for p in children):
                raise RuntimeError('A local service exited; verify dependencies and configuration')
            try:
                with urllib.request.urlopen(f'http://127.0.0.1:{args.port}/api/v1/tools',timeout=1) as response:
                    if response.status == 200:
                        break
            except OSError:
                time.sleep(.2)
        else:
            raise RuntimeError('Local services did not become ready')
        print(f'Open http://127.0.0.1:{args.port} — Ctrl+C stops this application. Model availability is checked when you submit a request.',flush=True)
        while all(p.poll() is None for p in children):
            time.sleep(.5)
        raise RuntimeError('A local service stopped')
    except KeyboardInterrupt:
        print('Stopping local application; your model server remains running.',flush=True)
    finally:
        for p in reversed(children):
            if p.poll() is None:
                p.terminate()
        for p in children:
            try:
                p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                p.kill(); p.wait()


if __name__ == '__main__':
    main()
