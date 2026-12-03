# Guided QuickStart: retail architecture discovery

The audience is a retail solution architect working with an operations sponsor. The goal is to prepare a reviewable brief for an inventory-assistant proposal: what the team needs, which references support the proposed components, and which questions still prevent a design decision.

At the end, you should be able to explain the proposed business workflow, identify missing requirements, and show how a changed request or prompt changes the draft. A technically successful model call alone does not meet that goal. No store system is connected and no stock order is placed.

## 1. Frame the business request

Use this fictional request: “A regional retailer wants an inventory assistant using approved inventory records. Store staff need explanations, privacy controls and human approval before ordering stock.” Select Retail. Leave scale unspecified.

## 2. Inspect the flow

Identify the browser, fixed workflow, external model endpoint and read-only catalogs in the README diagram. Explain that two LLM calls perform extraction and drafting; tool calls return checked-in data. The application does not provision the proposed infrastructure.

## 3. Follow the evidence

Generate the draft. Open Why this pattern? and confirm explicit industry selection, no invented scale, and illustrative-pattern limitations. Inspect each tool's arguments and result. Distinguish catalog references from facts about your running cluster. Verify sources manually before treating any generated product claim as supported.

## 4. Change one control

Create `prompt-values.yaml` with a `prompt` value asking for a three-section brief: Business objective, Evidence, Open questions. Keep the grounding instructions. Apply with:

```bash
helm upgrade advisor ./chart -n "$PROJECT" --reuse-values -f prompt-values.yaml
oc rollout restart deployment/advisor-agent -n "$PROJECT"
oc rollout status deployment/advisor-agent -n "$PROJECT"
```

Repeat exactly the same request. Compare organization and evidence use, not just response length. The prompt changes generation; it does not alter catalog selection or grant new tools.

## 5. Prove successful participation

Save the API response as described in the README, then run:

```bash
.venv/bin/python - <<'CHECK'
import json
from pathlib import Path
r=json.loads(Path('/tmp/advisor-proof.json').read_text())
assert r['brief'].strip()
assert r['selection']['industry']=='retail'
assert r['selection']['scale'] is None
assert r['catalog_version']
logs=r['inference_log']
assert len([x for x in logs if x.get('model')])==2
assert {x['tool'] for x in logs if x.get('tool')} == {'intel_hardware_lookup','openshift_capabilities','reference_architectures'}
assert all(x.get('result') for x in logs if x.get('tool'))
assert not any(x.get('error') for x in logs)
assert r['grounding']['status']=='citation_check_passed'
print('PASS: workflow participation and visible source evidence; not answer correctness')
CHECK
```

Clear the industry selection and submit “An application for multiple teams.” Expect a request to select an industry, not a guessed healthcare pattern. To exercise dependency failure, run the automated test suite; a controlled cluster failure exercise should use a separate test release, not a shared model endpoint.

## 6. Review the business outcome and clean up

Present the draft to the fictional operations sponsor and answer:

- Does it describe the inventory-assistant goal and the planner's approval role?
- Which requirements came from the request, and which remain unknown?
- Can you trace the proposed components to supplied references?
- What must a product expert verify before this becomes a customer design?
- Did changing the prompt make the brief more useful for that discussion without inventing facts?

Record unresolved scale, data access, privacy and integration questions. Reject unsupported assurances such as saying the design ensures privacy; a cited product reference is not proof that a control has been implemented. Any future claim of saved planning time needs a measured before/after evaluation; this exercise does not establish ROI.

Summarize what was demonstrated: explicit requirements, bounded catalog access, traceable drafting and editable prompts. State unresolved customer requirements. Follow README Delete instructions and retain only non-sensitive evidence. The next step is workload-specific validation, not automatic deployment of the draft architecture.
