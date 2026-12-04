# Guided QuickStart: from business request to reviewable brief

Prepare an illustrative Red Hat + Intel inventory-assistant proposal for a fictional retail operations sponsor. Success means the sponsor can identify the intended workflow, the human decision, the evidence limits and the next discovery questions. A successful model call is only a prerequisite. No store system is connected and no stock order is placed.

## 1. Establish the business before and after

**Before:** In this fictional scenario, store staff ask planners inventory questions. Planners consult approved records and explain their recommendation before approving stock orders. The sponsor wants to explore assistance with those explanations; there is no measured time, cost or accuracy baseline.

**Proposed after:** Staff ask an inventory assistant for an explanation based on approved records; a planner reviews it and retains approval authority. This is the proposed customer workflow, not functionality implemented by this QuickStart. The exercise produces an architecture brief using checked-in catalogs, not answers from customer inventory data.

Use this exact request for both runs:

> A regional retailer wants an inventory assistant using approved inventory records. Store staff need explanations, privacy controls and human approval before ordering stock.

Select **Retail** and leave scale unspecified. Do not add a budget, response-time target or store count. Discuss what the sponsor would need to measure before making any claim of improvement: for example, time to review an explanation and reviewer acceptance, with a baseline and agreed evaluation method still to be defined.

## 2. Capture the baseline brief

Prerequisites: a working deployment, authorized model endpoint, Helm and `oc`, and access to a learning release. Follow the [README](../README.md) setup and API proof instructions. Run commands from the repository root. The examples below assume release `advisor`, namespace `$PROJECT` and the application's base URL `$APP_URL`; substitute your actual release name in deployment commands if different. Changing its prompt affects all users of that release.

Generate once in the browser and inspect **Why this pattern?**, the extracted requirements, tool arguments and full results. Two model calls perform extraction and drafting. Read-only MCP tools return checked-in Intel hardware, OpenShift capabilities and an illustrative industry pattern. The application does not provision the proposed architecture.

For a reproducible saved baseline, use the same request through the API:

```bash
cat > /tmp/advisor-exercise-request.json <<'JSON'
{"query":"A regional retailer wants an inventory assistant using approved inventory records. Store staff need explanations, privacy controls and human approval before ordering stock.","industry":"retail","scale":null}
JSON
curl --fail --max-time 300 "$APP_URL/api/v1/advise"   -H 'Content-Type: application/json'   --data-binary @/tmp/advisor-exercise-request.json   -o /tmp/advisor-before.json
```

Retain the baseline prompt so it can be restored without exporting model credentials:

```bash
oc get configmap advisor-prompt -n "$PROJECT"   -o jsonpath='{.data.system_prompt}' > /tmp/advisor-original-prompt.txt
```

Confirm explicit industry selection, no invented scale and the illustrative-pattern limitations. Requirements extraction is instructed to retain exact user excerpts; the code removes values not found in the request using a case-insensitive span check. Missing values should remain `not specified` (or an empty constraints list), not assumed business facts.

## 3. Change one control: the audience prompt

Choose a role using [audience guidance](audience-guidance.md). For the operations-sponsor conversation, start with the technical seller overlay:

```bash
helm upgrade advisor ./chart -n "$PROJECT" --reuse-values   -f examples/prompts/technical-seller.yaml
oc rollout restart deployment/advisor-agent -n "$PROJECT"
oc rollout status deployment/advisor-agent -n "$PROJECT"
curl --fail --max-time 300 "$APP_URL/api/v1/advise"   -H 'Content-Type: application/json'   --data-binary @/tmp/advisor-exercise-request.json   -o /tmp/advisor-after.json
```

Alternatively use `examples/prompts/architect.yaml` or `examples/prompts/specialist.yaml`. Keep the request, industry, scale and model unchanged. Record which overlay you used and the baseline prompt. Model output can vary even with the same inputs; one pair of runs is a learning comparison, not causal proof of improvement.

The mounted prompt is prepended to the fixed drafting instructions. Keep **Proposal, Flow, Unknowns, Evidence used** and an entire brief of **at most 180 words**. Do not request competing section names. Extraction retains its 512-token output limit; drafting retains the configured `model.maxOutputTokens` (default 768). These overlays only set `prompt`. They change drafting emphasis, not catalog selection, tools or token limits.

## 4. Compare business usefulness and evidence

Read both briefs side by side. Mark each criterion present, missing or unsupported, and quote the relevant sentence. The target is a more useful discussion, not a longer answer.

| Criterion | Before: record what the baseline actually says | After: desired reviewable behavior |
| --- | --- | --- |
| Business objective | Does it explain why staff need assistance? | Leads with inventory explanations and intended users |
| Human decision | Is approval authority clear? | Planner reviews before any stock order; no autonomous ordering claim |
| Red Hat + Intel proposal | Are components merely listed or explained? | Links supplied candidate components to responsibilities and cites their IDs |
| Missing data | Does it guess budget, scale or latency? | Names absent requirements and asks for a success measure and decision owner |
| Tradeoff | Is an advantage asserted without evidence? | Frames review effort versus automation scope as a question to validate |
| Evidence limits | Does a citation look like a guarantee? | Preserves catalog limitations and identifies validation needed |

For example, reject “This will cut planning costs by 30%.” Prefer “Agree a planning-time baseline and reviewer acceptance measure before evaluating value.” This is an editorial example, not an observed model result. If the revised brief loses citations, omits unknowns or overstates fit, record that regression rather than declaring the customization successful.

Review supplied source links in tool results manually. Drafts should cite record IDs beside claims, list **every supplied ID** in Evidence used and generate no URLs. `citation_check_passed` checks ID coverage and unknown recognized IDs/URLs; it does not establish factual correctness or whether a citation supports its adjacent claim. Full records retain source links; compact drafting evidence omits source URLs. Product-family references are candidates, not validated sizing or support recommendations.

## 5. Check participation and brief length

Run this check against both saved responses:

```bash
.venv/bin/python - <<'CHECK'
import json
from pathlib import Path
for name in ('before', 'after'):
    r = json.loads(Path(f'/tmp/advisor-{name}.json').read_text())
    assert r['brief'].strip()
    assert len(r['brief'].split()) <= 180, 'Review and shorten the brief'
    assert r['selection']['industry'] == 'retail'
    assert r['selection']['scale'] is None
    assert r['catalog_version']
    logs = r['inference_log']
    assert len([x for x in logs if x.get('model')]) == 2
    assert {x['tool'] for x in logs if x.get('tool')} == {
        'intel_hardware_lookup', 'openshift_capabilities', 'reference_architectures'}
    assert all(x.get('result') for x in logs if x.get('tool'))
    assert not any(x.get('error') for x in logs)
    assert r['grounding']['status'] == 'citation_check_passed'
    print(f'{name}: PASS participation, whitespace word count and citation coverage; not answer correctness')
CHECK
```

Word count is a learner check: the app instructs the model to stay within 180 words but does not enforce that count. Truncated completions fail rather than count as successful briefs. Manually verify section structure, missing data, tradeoffs and claim support even if this script passes. If it fails, inspect the response and grounding diagnostics; do not relax evidence requirements or raise token limits to make the exercise pass.

Clear industry selection in the UI and submit “An application for multiple teams.” Expect a request to select an industry, not a guessed healthcare pattern. For dependency failures, use the automated test suite or a separate test release, not disruption of a shared endpoint.

## 6. Present the outcome and restore the prompt

Give the sponsor both briefs and your comparison. Explain the business workflow, what changed with the role prompt, what remains unknown and who should validate the next decision. Record data access, privacy, integration, scale, budget and performance questions. A stated privacy need is not an implemented control. Preserve the distinction between edge responsibilities and central serving: OpenShift AI Self-Managed is not supported on MicroShift.

Restore the original prompt when finished:

```bash
helm upgrade advisor ./chart -n "$PROJECT" --reuse-values   --set-file prompt=/tmp/advisor-original-prompt.txt
oc rollout restart deployment/advisor-agent -n "$PROJECT"
oc rollout status deployment/advisor-agent -n "$PROJECT"
```

For full environment cleanup, follow the README Delete instructions. Retain only non-sensitive exercise evidence. The demonstrated outcome is bounded catalog access and a traceable draft for discovery; workload validation and a measured business evaluation remain future work.
