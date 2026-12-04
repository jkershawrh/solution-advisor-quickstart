#!/usr/bin/env python3
"""Validate live participation and report citation coverage separately."""
import argparse
import json
from pathlib import Path
import time
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument('--url', required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--timeout', type=int, default=300, help='Whole HTTP request timeout in seconds')
args = parser.parse_args()
payload = {'query': 'A fictional regional retailer needs an inventory assistant using approved records with privacy controls. Store staff need explanations. A planner approves any stock order. Produce an illustrative architecture, not sizing.', 'industry': 'retail'}
request = urllib.request.Request(args.url.rstrip('/') + '/api/v1/advise', data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'})
started = time.monotonic()
with urllib.request.urlopen(request, timeout=args.timeout) as response:
    result = json.load(response)
logs = result['inference_log']
assert result['brief'].strip()
assert len([x for x in logs if x.get('model')]) == 1
assert result['evidence_check']['response_kind'] == 'discovery_summary'
assert result['evidence_check']['status'] in ('blocked', 'needs_review')
assert {x['tool'] for x in logs if x.get('tool')} == {'intel_hardware_lookup', 'openshift_capabilities', 'reference_architectures'}
assert all(x.get('result') for x in logs if x.get('tool'))
assert not any(x.get('error') for x in logs)
assert result['selection']['industry'] == 'retail'
assert result['selection']['scale'] is None
assert result['requirements']['latency_requirements'] == 'not specified'
assert result['requirements']['budget_range'] == 'not specified'
report = {'workflow_checks': 'passed', 'elapsed_seconds': round(time.monotonic()-started, 2), 'citation_check': result['grounding'], 'response': result}
args.output.parent.mkdir(parents=True, exist_ok=True)
args.output.write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({k:v for k,v in report.items() if k != 'response'}, indent=2))
# Workflow success never substitutes for citation coverage or expert review.
raise SystemExit(0 if result['grounding']['status'] == 'citation_check_passed' else 2)
