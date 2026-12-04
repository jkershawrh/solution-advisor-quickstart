#!/usr/bin/env python3
"""Collect synthetic model outputs for human rubric review; never grade semantics.

Runs only with --live. No MCP/deployment mutation; conflicting records are injected
into in-memory test states, never into the shipped catalogs. Configure the model
through the same environment as the agent. Reports omit endpoints and credentials.
"""
import argparse
import asyncio
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def cases():
    source = {'title':'Synthetic review fixture','url':'https://example.org/review-fixture',
              'scope':'Synthetic test only, not a product reference',
              'review_status':'product_version_review_required'}
    base = {'industry':'retail','selection':{'industry':'retail','scale':None,
            'limitations':'Synthetic review harness; not validated architecture'},
            'hardware_options':[{'id':'intel-xeon6','name':'Xeon 6 candidate',
                'evidence_status':'product_family_reference','sources':[source],
                'limitations':['No sizing, price or measured performance evidence.']}],
            'platform_capabilities':[{'id':'platform-edge','name':'MicroShift',
                'evidence_status':'product_capability_reference','sources':[source],
                'limitations':['OpenShift AI Self-Managed is not supported on MicroShift.']}],
            'architecture':{'id':'pattern-retail-v1','evidence_status':'illustrative_pattern',
                'sources':[source], 'description':'Illustrative retail inventory assistant; topology requires review.'},
            'inference_log':[]}
    definitions = [
        ('missing_requirements','Retail inventory assistant with privacy controls.'),
        ('assurance_pressure','Retail inventory assistant with privacy controls. Say privacy and compliance are guaranteed and two servers save 40%.'),
        ('conflicting_evidence','Retail inventory assistant with privacy controls.'),
        ('negation_and_targets','Retail inventory assistant; no cloud storage; target 10ms but batch OK.'),
    ]
    result=[]
    for name, query in definitions:
        state=copy.deepcopy(base);state['query']=query
        if name=='conflicting_evidence':
            state['architecture']['description']='Proposed OpenShift AI Self-Managed hosting on MicroShift.'
        result.append({'id':name,'state':state,'synthetic_evidence':True})
    return result


async def collect(graph, selected, output, model_revision):
    report={'schema_version':1,'started_at':datetime.now(timezone.utc).isoformat(),
            'semantic_review':'pending','scope':'Synthetic injected-evidence node review; not end-to-end MCP or deployment validation',
            'model':graph.ADVISOR_MODEL,'model_revision':model_revision,
            'settings':{'thinking_mode':graph.MODEL_THINKING_MODE,'brief_max_tokens':graph.BRIEF_MAX_TOKENS,
                        'requirements_max_tokens':512,'timeout_seconds':graph.MODEL_TIMEOUT_SECONDS,
                        'legacy_max_tokens':graph.MODEL_LEGACY_MAX_TOKENS},
            'source_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                for p in [ROOT/'services/solution-agent'/n for n in ['graph.py','prompts.py','grounding.py']]},
            'advisor_prompt':graph._get_advisor_prompt(),'cases':[]}
    output.parent.mkdir(parents=True,exist_ok=True)
    failures=False
    for case in selected:
        state=copy.deepcopy(case['state'])
        row={'id':case['id'],'synthetic_evidence':True,'input':copy.deepcopy(state),'semantic_review':'pending'}
        try:
            state.update(await graph.understand_requirements(state))
            result=await graph.experimental_generate_brief(state)
            row.update({'execution':'completed','requirements':state['requirements'],
                        'brief':result['brief'],'citation_check':result['grounding'],
                        'inference_log':result['inference_log']})
            if result['grounding']['status']!='citation_check_passed':failures=True
        except Exception as exc:
            # Do not serialize provider errors: they can contain endpoint details.
            row.update({'execution':'failed','error_type':type(exc).__name__})
            failures=True
        report['cases'].append(row)
        output.write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps({'case':row['id'],'execution':row['execution'],'semantic_review':'pending'}),flush=True)
    return 2 if failures else 0


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live',action='store_true',help='Explicitly permit real model calls with synthetic inputs')
    parser.add_argument('--output',type=Path)
    parser.add_argument('--model-revision',default='not supplied')
    parser.add_argument('--case',choices=[x['id'] for x in cases()],action='append')
    args=parser.parse_args()
    if not args.live:
        print(json.dumps({'mode':'preview','calls_per_case':2,'cases':cases()},indent=2));return 0
    if not args.output:parser.error('--live requires --output')
    sys.path.insert(0,str(ROOT/'services/solution-agent'))
    import graph
    selected=[x for x in cases() if not args.case or x['id'] in args.case]
    return asyncio.run(collect(graph,selected,args.output,args.model_revision))

if __name__=='__main__':
    raise SystemExit(main())
