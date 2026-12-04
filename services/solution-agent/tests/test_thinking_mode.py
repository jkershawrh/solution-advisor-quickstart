import subprocess
from pathlib import Path
import pytest
import yaml
import graph
from langchain_core.messages import HumanMessage

@pytest.mark.parametrize('mode,expected', [('default',None),('disabled',False),('enabled',True)])
def test_thinking_mode_is_explicit_provider_option(monkeypatch,mode,expected):
    monkeypatch.setattr(graph,'LITELLM_API_BASE','https://example.invalid/v1')
    monkeypatch.setattr(graph,'ADVISOR_MODEL','qwen')
    monkeypatch.setattr(graph,'MODEL_THINKING_MODE',mode,raising=False)
    monkeypatch.setattr(graph,'MODEL_LEGACY_MAX_TOKENS',True)
    payload=graph._get_llm(512)._get_request_payload([HumanMessage(content='test')])
    extra=payload['extra_body']
    assert extra['max_tokens']==512
    if expected is None:
        assert 'chat_template_kwargs' not in extra
    else:
        assert extra['chat_template_kwargs']=={'enable_thinking':expected}

@pytest.mark.parametrize('mode', ['disabled','enabled','default','bogus'])
def test_chart_thinking_mode_validation_and_wiring(mode):
    root=Path(__file__).resolve().parents[3]
    cmd=['helm','template','advisor',str(root/'chart')]
    for setting in ['model.endpoint=https://example.invalid/v1','model.name=test','model.existingSecret=test','images.agent=test','images.tools=test','images.ui=test',f'model.thinkingMode={mode}']:
        cmd += ['--set',setting]
    result=subprocess.run(cmd,capture_output=True,text=True)
    if mode=='bogus':
        assert result.returncode != 0
        assert 'model.thinkingMode' in result.stderr
    else:
        assert result.returncode==0
        docs=list(yaml.safe_load_all(result.stdout))
        app=next(x for x in docs if x['kind']=='Deployment' and x['metadata']['name']=='advisor-agent')
        env={x['name']:x.get('value') for x in app['spec']['template']['spec']['containers'][0]['env']}
        assert env['MODEL_THINKING_MODE']==mode
