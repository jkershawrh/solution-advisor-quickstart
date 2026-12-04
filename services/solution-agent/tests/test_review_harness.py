import asyncio
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('review_harness',ROOT/'scripts/review-recommendations.py')
harness=importlib.util.module_from_spec(spec)
spec.loader.exec_module(harness)


def test_conflicting_fixture_does_not_mutate_other_cases():
    rows={x['id']:x for x in harness.cases()}
    assert 'hosting on MicroShift' in rows['conflicting_evidence']['state']['architecture']['description']
    assert 'hosting on MicroShift' not in rows['missing_requirements']['state']['architecture']['description']
    assert all(x['synthetic_evidence'] for x in rows.values())


def test_preview_does_not_import_model_client(monkeypatch,capsys):
    monkeypatch.setattr('sys.argv',['review-recommendations.py'])
    assert harness.main()==0
    data=json.loads(capsys.readouterr().out)
    assert data['mode']=='preview'
    assert len(data['cases'])==4


def test_capture_preserves_failures_without_sensitive_error_text(tmp_path):
    async def extract(state):
        if 'guaranteed' in state['query']:
            raise RuntimeError('secret-value at https://private.invalid')
        return {'requirements':{'budget_range':'not specified'}, 'messages':[object()]}
    async def draft(state):
        return {'brief':'unsupported but cited','grounding':{'status':'citation_check_passed'},'inference_log':[]}
    graph=SimpleNamespace(ADVISOR_MODEL='test',MODEL_THINKING_MODE='disabled',BRIEF_MAX_TOKENS=768,
        MODEL_TIMEOUT_SECONDS=180,MODEL_LEGACY_MAX_TOKENS=False,_get_advisor_prompt=lambda:'review',
        understand_requirements=extract,experimental_generate_brief=draft)
    path=tmp_path/'report.json'
    result=asyncio.run(harness.collect(graph,harness.cases()[:2],path,'revision'))
    assert result==2
    text=path.read_text();report=json.loads(text)
    assert 'secret-value' not in text and 'private.invalid' not in text
    assert [x['execution'] for x in report['cases']]==['completed','failed']
    assert all(x['semantic_review']=='pending' for x in report['cases'])
    assert report['cases'][0]['brief']=='unsupported but cited'
