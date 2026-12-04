# Use discovery for your role

All roles use the same [local application](../README.md#run-locally). There is no role selector or production persona prompt. SA, SSA and SAA titles vary by organization; use the activity that matches your work.

| Activity | What to bring | What to take away |
|---|---|---|
| Solution architecture | Business task, users, existing systems and data boundaries | Illustrative catalog workflow, unresolved decisions and integration questions |
| Specialist architecture | Constraints, product versions, model and hardware context | Target values to confirm and specific compatibility questions to investigate |
| Technical selling | Desired outcome, stakeholders, budget and success measures | A discovery brief for the next customer discussion, not a savings or performance promise |

Submit a fictional request, compare the AI-extracted values against it, inspect **Questions still to answer** and **Confirm what we understood**, then download the Markdown brief. It includes the original request and evidence limits. Red Hat + Intel is the reference catalog; adding another vendor requires deliberate contract/code/content changes, not a runtime company switch.

The application performs one extraction call. It uses read-only MCP tools and deterministic discovery rules. It does not ingest customer documents, retrieve business records or approve architectures. Source links identify catalog references; their presence does not prove a claim or validate a topology.

## Experimental prompt examples

The [architect](../examples/prompts/architect.yaml), [specialist](../examples/prompts/specialist.yaml) and [technical seller](../examples/prompts/technical-seller.yaml) Helm overlays are retained for the experimental generator. They set a drafting prompt, not a production role. `PROMPT_PATH` and `BRIEF_MAX_TOKENS` do not change the production discovery summary or extraction allowance.

To study free-form drafting, use the explicitly opt-in [recommendation harness](recommendation-review.md). Its unsupported outputs are research evidence, not recommendations to use with customers. No prompt-comparison exercise or Helm installation is needed for the normal local journey.
