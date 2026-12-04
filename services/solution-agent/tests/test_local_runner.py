"""Real local processes and MCP with a synthetic model protocol fixture."""
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[3]


def free_port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0)); return sock.getsockname()[1]


def test_local_workflow_and_owned_process_cleanup(tmp_path):
    calls=[]
    class Model(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def do_POST(self):
            calls.append(json.loads(self.rfile.read(int(self.headers['Content-Length']))))
            body=json.dumps({'id':'fixture','object':'chat.completion','created':0,'model':'fixture',
                'choices':[{'index':0,'finish_reason':'stop','message':{'role':'assistant','content':json.dumps({'workload_type':'retail inventory','latency_requirements':'10ms but batch OK'})}}]}).encode()
            self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(body)
    model=ThreadingHTTPServer(('127.0.0.1',0),Model)
    threading.Thread(target=model.serve_forever,daemon=True).start()
    ports=[]
    while len(ports)<3:
        p=free_port()
        if p not in ports: ports.append(p)
    env={**os.environ,'LITELLM_API_BASE':f'http://127.0.0.1:{model.server_port}/v1','ADVISOR_MODEL':'fixture','LITELLM_API_KEY':'fixture-not-a-secret'}
    child=subprocess.Popen([sys.executable,str(ROOT/'scripts/run-local.py'),'--env-file',str(tmp_path/'absent'),
        '--port',str(ports[0]),'--agent-port',str(ports[1]),'--tools-port',str(ports[2])],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    try:
        url=f'http://127.0.0.1:{ports[0]}'
        for _ in range(100):
            assert child.poll() is None
            try:
                with urllib.request.urlopen(url+'/api/v1/tools',timeout=1) as r:
                    if r.status==200: break
            except OSError: time.sleep(.1)
        else: raise AssertionError('local app not ready')
        with urllib.request.urlopen(url) as r: assert b'Discovery' in r.read()
        req=urllib.request.Request(url+'/api/v1/advise',data=json.dumps({'query':'retail inventory; target 10ms but batch OK','industry':'retail'}).encode(),headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=30) as r: result=json.load(r)
        assert result['evidence_check']['response_kind']=='discovery_summary'
        assert result['requirements']['latency_requirements']=='10ms but batch OK'
        assert result['evidence_check']['measurements']==[]
        assert len(calls)==1
        assert {x['tool'] for x in result['inference_log'] if x.get('tool')}=={'intel_hardware_lookup','openshift_capabilities','reference_architectures'}
    finally:
        child.terminate()
        try: child.communicate(timeout=20)
        finally: model.shutdown(); model.server_close()
    assert child.returncode==0
    for p in ports:
        with socket.socket() as sock: assert sock.connect_ex(('127.0.0.1',p))!=0


def test_env_file_never_executes_shell(tmp_path,monkeypatch):
    spec=importlib.util.spec_from_file_location('local_runner',ROOT/'scripts/run-local.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    path=tmp_path/'env';path.write_text('ADVISOR_MODEL="$(echo unsafe)"\n')
    monkeypatch.delenv('ADVISOR_MODEL',raising=False)
    assert module.environment(path)['ADVISOR_MODEL']=='$(echo unsafe)'
