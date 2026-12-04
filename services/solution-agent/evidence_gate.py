"""Conservative catalog checks, not a semantic or product certification engine."""
import copy


def assess_evidence(state):
    architecture = state.get('architecture') or {}
    records = [r for r in state.get('hardware_options', []) + state.get('platform_capabilities', []) + [architecture] if isinstance(r, dict) and r]
    conflicts = []
    topology = architecture.get('topology')
    valid = isinstance(topology, list) and bool(topology) and all(
        isinstance(n, dict) and isinstance(n.get('component'), str) and isinstance(n.get('host'), str)
        and n['component'] and n['host'] for n in topology)
    unresolved = not valid or any(n['host'] == 'unresolved' for n in topology)
    if valid:
        for record in records:
            exclusions = record.get('excluded_hosts', [])
            if not isinstance(exclusions, list):
                continue
            for exclusion in exclusions:
                if not isinstance(exclusion, dict):
                    continue
                for node in topology:
                    if (node['component'], node['host']) == (exclusion.get('component'), exclusion.get('host')):
                        conflicts.append({'component':node['component'], 'host':node['host'],
                            'record_ids':[architecture.get('id'), record.get('id')]})
    reasons = []
    if conflicts:
        reasons.append('excluded_host')
    if unresolved:
        reasons.append('topology_unresolved')
    if any(not r.get('sources') for r in records) or not records:
        reasons.append('missing_source_evidence')
    if any(source.get('review_status') != 'reviewed' for r in records for source in r.get('sources', []) if isinstance(source, dict)):
        reasons.append('source_review_required')
    reasons.append('architecture_qualification_required')
    # No status here grants semantic approval. Even a resolved topology needs
    # version, workload, provenance and product-expert qualification.
    return {'policy_version':'evidence-discovery-v1',
            'status':'blocked' if conflicts else 'needs_review',
            'response_kind':'discovery_summary', 'reason_codes':reasons,
            'conflicts':conflicts, 'topology_unresolved':unresolved,
            'record_ids':[r['id'] for r in records if isinstance(r.get('id'), str)],
            'customer_requirements':copy.deepcopy(state.get('requirements') or {}),
            'requirements_status':'Customer text extracted by AI; confirm against original request. Not measured capabilities.',
            'measurements':[],
            'limitations':['Only exact structured host exclusions are checked; absence of a conflict is not proof of support.',
                           'Product versions, topology and workload fit require review. No sizing, savings or compliance approval.']}


def discovery_summary(report):
    lines=['Discovery summary — architecture decision pending',
           'No architecture recommendation has been generated. Customer requirements remain unverified; no performance or savings measurements are available.']
    if report['conflicts']:
        lines.append('Recorded hosting conflicts:')
        for c in report['conflicts']:
            lines.append(f"- {c['component']} on {c['host']} conflicts with a catalog exclusion ({', '.join(str(x) for x in c['record_ids'])}). Correct the topology and verify product support.")
    elif report['topology_unresolved']:
        lines.append('The catalog does not yet specify a complete deployment topology. Confirm where each component will run.')
    else:
        lines.append('No exact catalog hosting exclusion matched. This is not a support or suitability approval.')
    lines.extend(['Next discovery questions:',
                  '- What response time, throughput and budget must be validated?',
                  '- Is interactive response required, or is batch processing acceptable?',
                  '- Where may data be stored, who may access it, and which controls must be verified?',
                  '- Which product versions, model and hardware will be qualified?',
                  'Catalog records inspected (not evidence of an approved design): '+', '.join(report['record_ids'])])
    return '\n'.join(lines)
