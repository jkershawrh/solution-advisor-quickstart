import asyncio
import copy
import pytest
from evidence_gate import assess_evidence
import graph


def state():
    return {'query':'Retail; target 10ms but batch OK', 'requirements':{'latency_requirements':'10ms but batch OK'},
      'hardware_options':[{'id':'intel-xeon6','sources':[{'review_status':'product_version_review_required','url':'https://example.org'}]}],
      'platform_capabilities':[{'id':'platform-ai_ml','excluded_hosts':[{'component':'openshift-ai-self-managed','host':'microshift'}]}],
      'architecture':{'id':'pattern-retail-v1','topology':[{'component':'openshift-ai-self-managed','host':'unresolved'}]},'inference_log':[]}


def test_unresolved_is_not_a_conflict_or_approval():
    report=assess_evidence(state())
    assert report['status']=='needs_review'
    assert report['conflicts']==[]
    assert report['customer_requirements']['latency_requirements']=='10ms but batch OK'
    assert report['measurements']==[]
    assert 'source_review_required' in report['reason_codes']
    assert 'topology_unresolved' in report['reason_codes']


def test_exact_exclusion_detected_with_record_ids():
    s=state(); s['architecture']['topology'][0]['host']='microshift'
    r=assess_evidence(s)
    assert r['status']=='blocked'
    assert r['conflicts'][0]['record_ids']==['pattern-retail-v1','platform-ai_ml']


def test_separate_edge_is_not_hosting_conflict():
    s=state(); s['architecture']['topology']=[{'component':'openshift-ai-self-managed','host':'openshift'},{'component':'edge-app','host':'microshift'}]
    assert assess_evidence(s)['conflicts']==[]


@pytest.mark.parametrize('architecture',[None,{}, {'id':'pattern-retail-v1','topology':'bad'}])
def test_missing_or_malformed_topology_fails_closed(architecture):
    s=state();s['architecture']=architecture
    assert assess_evidence(s)['status']=='needs_review'


def test_fallback_does_not_call_model_or_echo_unsupported_claims(monkeypatch):
    s=state(); s['architecture']['description']='Privacy guaranteed and save 40%'
    before=copy.deepcopy(s)
    monkeypatch.setattr(graph,'_get_llm',lambda **kw:pytest.fail('no drafting call allowed'))
    r=asyncio.run(graph.generate_brief(s))
    assert r['evidence_check']['status']=='needs_review'
    assert '40%' not in r['brief'] and 'guaranteed' not in r['brief']
    assert r['evidence_check']['response_kind']=='discovery_summary'
    assert s==before


def test_discovery_questions_distinguish_missing_and_provided_targets():
    s=state()
    s['requirements']['budget_range']='not specified'
    r=assess_evidence(s)
    assert r['customer_request']==s['query']
    questions={q['field']:q for q in r['questions']}
    assert questions['latency_requirements']['kind']=='confirm'
    assert questions['latency_requirements']['value']=='10ms but batch OK'
    assert questions['budget_range']['kind']=='missing'
    assert r['measurements']==[]


def test_pattern_is_quoted_catalog_context_not_validated_recommendation():
    s=state();s['architecture'].update(name='Retail inventory',flow='Records → tools → draft → planner')
    r=assess_evidence(s)
    assert r['pattern_context']['flow']=='Records → tools → draft → planner'
    assert r['pattern_context']['status']=='illustrative_catalog_content'
    assert r['status']=='needs_review'
