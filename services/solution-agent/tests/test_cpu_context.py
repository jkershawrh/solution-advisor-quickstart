import asyncio
import copy
from types import SimpleNamespace
import pytest
import graph
from models import InferenceLogEntry


def test_compact_record_keeps_claims_and_limits_without_repeating_source_urls():
    record = {'id': 'platform-edge', 'name': 'MicroShift',
              'description': 'OpenShift AI is not supported on MicroShift.',
              'limitations': ['Validate host support'],
              'evidence_status': 'product_capability_reference',
              'sources': [{'url': 'https://example.org/long-reference',
                           'review_status': 'product_version_review_required'}]}
    before = copy.deepcopy(record)
    compact = graph._brief_record(record)
    assert compact['id'] == record['id']
    assert compact['description'] == record['description']
    assert compact['limitations'] == record['limitations']
    assert compact['evidence_status'] == record['evidence_status']
    assert compact['review_status'] == ['product_version_review_required']
    assert 'sources' not in compact
    assert record == before  # UI and citation validation still receive the full record.


def test_cpu_draft_has_bounded_completion_and_retains_citations(monkeypatch):
    record = {'id':'intel-xeon6', 'name':'Xeon 6 candidate',
              'sources':[{'url':'https://example.org/reference', 'review_status':'product_version_review_required'}]}
    state = {'query':'Retail inventory assistant', 'hardware_options':[record],
             'architecture':{'id':'pattern-retail-v1','name':'Illustrative retail pattern'},
             'inference_log':[]}
    seen = {}
    class Model:
        async def ainvoke(self, messages):
            text = '\n'.join(m.content for m in messages)
            assert 'https://example.org/reference' not in text
            assert 'product_version_review_required' in text
            assert 'not supported on MicroShift' in text
            assert '"intel-xeon6"' in text and '"pattern-retail-v1"' in text
            return SimpleNamespace(content='Draft. Evidence used: intel-xeon6, pattern-retail-v1',
                response_metadata={'finish_reason':'stop'},
                usage_metadata={'input_tokens':700,'output_tokens':80,'total_tokens':780})
    def model(**kwargs):
        seen.update(kwargs)
        return Model()
    monkeypatch.setattr(graph,'_get_llm',model)
    monkeypatch.setattr(graph,'BRIEF_MAX_TOKENS',768)
    result = asyncio.run(graph.experimental_generate_brief(state))
    assert seen['max_tokens'] == 768
    assert result['grounding']['status'] == 'citation_check_passed'
    entry = InferenceLogEntry(**result['inference_log'][0])
    assert entry.input_tokens == 700 and entry.output_tokens == 80
    assert state['hardware_options'][0]['sources'] == record['sources']


def test_usage_unknown_stays_unknown():
    entry = InferenceLogEntry(node='generate_brief',model='test',latency_ms=1)
    assert entry.input_tokens is None and entry.output_tokens is None


@pytest.mark.parametrize('limit', [0, 127, 32769, 'invalid'])
def test_chart_rejects_unsupported_output_limits(limit):
    import subprocess
    from pathlib import Path
    root = Path(__file__).resolve().parents[3]
    result = subprocess.run(['helm', 'template', 'advisor', str(root/'chart'),
        '--set', 'model.endpoint=https://example.invalid/v1', '--set', 'model.name=test',
        '--set', 'model.existingSecret=test', '--set', f'model.maxOutputTokens={limit}',
        '--set', 'images.agent=test', '--set', 'images.tools=test', '--set', 'images.ui=test'],
        capture_output=True, text=True)
    assert result.returncode != 0
    assert 'model.maxOutputTokens must be between 128 and 32768' in result.stderr


def test_model_call_has_wall_clock_deadline(monkeypatch):
    class Stalled:
        async def ainvoke(self, messages):
            await asyncio.sleep(10)
    monkeypatch.setattr(graph, 'MODEL_TIMEOUT_SECONDS', .01)
    with pytest.raises(TimeoutError):
        asyncio.run(graph._invoke_model(Stalled(), []))


def test_larger_model_settings_reach_client(monkeypatch):
    seen = {}
    monkeypatch.setattr(graph, 'LITELLM_API_BASE', 'https://example.invalid/v1')
    monkeypatch.setattr(graph, 'ADVISOR_MODEL', 'user-selected-model')
    monkeypatch.setattr(graph, 'MODEL_TIMEOUT_SECONDS', 180)
    monkeypatch.setattr(graph, 'ChatOpenAI', lambda **kwargs: seen.update(kwargs))
    graph._get_llm(max_tokens=8192)
    assert seen['model'] == 'user-selected-model'
    assert seen['max_tokens'] == 8192
    assert seen['timeout'] == 180


def test_chart_aligns_larger_model_proxy_deadlines():
    import subprocess
    import yaml
    from pathlib import Path
    root = Path(__file__).resolve().parents[3]
    command = ['helm','template','advisor',str(root/'chart')]
    for value in ('model.endpoint=https://example.invalid/v1','model.name=larger-model',
                  'model.existingSecret=existing','model.maxOutputTokens=4096',
                  'model.timeoutSeconds=180','images.agent=test','images.tools=test','images.ui=test'):
        command += ['--set',value]
    docs = list(yaml.safe_load_all(subprocess.check_output(command,text=True)))
    route = next(d for d in docs if d['kind']=='Route')
    assert route['metadata']['annotations']['haproxy.router.openshift.io/timeout']=='540s'
    for component, expected in [('agent',{'BRIEF_MAX_TOKENS':'4096','MODEL_TIMEOUT_SECONDS':'180'}),
                                ('ui',{'PROXY_READ_TIMEOUT':'600'})]:
        deployment=next(d for d in docs if d['kind']=='Deployment' and d['metadata']['name']=='advisor-'+component)
        env={item['name']:item.get('value') for item in deployment['spec']['template']['spec']['containers'][0]['env']}
        for name,value in expected.items(): assert env[name]==value


def test_legacy_server_receives_requested_token_allowance(monkeypatch):
    from langchain_core.messages import HumanMessage
    monkeypatch.setattr(graph, 'LITELLM_API_BASE', 'https://example.invalid/v1')
    monkeypatch.setattr(graph, 'ADVISOR_MODEL', 'legacy-cpu')
    monkeypatch.setattr(graph, 'MODEL_LEGACY_MAX_TOKENS', True)
    payload = graph._get_llm(768)._get_request_payload([HumanMessage(content='test')])
    assert payload['extra_body']['max_tokens'] == 768
