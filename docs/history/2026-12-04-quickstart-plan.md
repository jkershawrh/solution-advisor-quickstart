> Archived snapshot, December 4, 2026. Use the [current README](../../README.md) and [handoff](../reviewer-checklist.md) for current instructions.

# Local QuickStart scope and journey

## Outcome

Help an architect or technical seller turn a business request into an evidence-backed discovery conversation. Deliver a local Markdown brief with the original request, illustrative catalog workflow, questions about missing information and unresolved decisions. No architecture approval or performance promise is produced.

## Current journey

1. Configure your chosen compatible model endpoint in `.env`.
2. Run `scripts/run-local.py`; no cluster or containers required.
3. Submit a fictional request and select an industry when needed.
4. Confirm extracted requirements, inspect actual MCP results and distinguish targets from measurements.
5. Read tailored discovery questions and the known hosting limitations.
6. Download the discovery brief. Stop the launcher; your model server remains yours to manage.
7. For local catalog edits, run tests and restart the launcher, then compare returned records.

Implementation and validation status are in [readiness](../quickstart-readiness.md). Historical plans are [retained separately](../history/quickstart-plan-before-local-first.md); their mandatory cluster and two-call drafting steps are superseded.

## Optional future work

Additional model-service adapters, a packaged Claude/Codex skill, richer source curation, constrained recommendation synthesis, independent OpenShift deployment and updated images are separate extensions. They are not prerequisites for this local discovery release. User feedback should guide the next change.
