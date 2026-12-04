# Choose a role for the discovery conversation

> Current source uses the [evidence-first discovery gate](evidence-gate.md). Production responses are deterministic discovery summaries, not model-generated proposals. Drafting prompts and historical two-call reviews below apply to the experimental generator only.

Use the [learner exercise](learner-guide.md) to turn a business request into an illustrative Red Hat + Intel brief for human review. Role names below describe the work, not organizational titles. SSA and SAA are not expanded here; confirm local title meanings with the facilitator.

| Role and Helm overlay | Decision supported | What to look for in the brief | Follow-up outside the demo |
| --- | --- | --- | --- |
| [Architect](../examples/prompts/architect.yaml) | Which candidate workflow deserves design review? | Business objective, component responsibilities, human approval, missing integration details, topology tradeoff | Establish data boundaries and assess topology against customer requirements |
| [Specialist](../examples/prompts/specialist.yaml) | What must be qualified before recommending a configuration? | Runtime/model/processor and product-version unknowns; latency versus resource-use validation | Check current support documentation and benchmark the actual workload |
| [Technical seller](../examples/prompts/technical-seller.yaml) | What discovery is needed before a customer decision? | Intended users, value hypothesis, decision owner, success measure, review-effort tradeoff | Agree a measurable evaluation and collect budget and stakeholder requirements |

All three overlays change only the top-level Helm `prompt` value. They retain the fixed drafting sections (Proposal, Flow, Unknowns, Evidence used), the entire-brief limit of 180 words, and existing model settings. Keep the question, industry, scale, endpoint and model constant when comparing roles. Start with one role, then use the learner guide's upgrade/restart procedure to try another.

## What the customization actually changes

In [graph.py](../services/solution-agent/graph.py), `_get_advisor_prompt()` reads the mounted prompt and `experimental_generate_brief()` prepends it to the fixed `BRIEF_PROMPT` in [prompts.py](../services/solution-agent/prompts.py). It does not replace the requirements extractor or the catalog-selection policy. Extraction has a 512-token output budget; drafting uses `BRIEF_MAX_TOKENS`, supplied by Helm `model.maxOutputTokens` (default 768). The examples do not change either budget. The 180-word instruction is not an automatic word-count validator, and tokens are not words. Truncated completions are treated as failures.

The experimental workflow makes two model calls. The production app makes one extraction call and uses read-only MCP tools for checked-in Intel hardware, OpenShift capabilities and illustrative industry patterns. It does not ingest customer documents or retrieve inventory records. Retrieval mentioned in a catalog pattern describes a proposed business workflow, not a demonstrated application capability. No proposed infrastructure is provisioned.

## Evidence is a review aid

Drafting receives compact catalog records retaining substantive limitations; source links remain in full tool results for inspection. Ask for supplied record IDs beside claims and every supplied ID in Evidence used, not generated URLs. A product overview is not evidence that a particular topology, version, sizing or support combination is valid.

[grounding.py](../services/solution-agent/grounding.py) checks expected-ID coverage, unknown IDs matching its recognized ID patterns, and URLs absent from supplied sources. IDs can appear anywhere in the text; passing does not establish claim-to-source alignment, factual correctness, suitability, support, word count or section structure. Inspect claims and source scope manually even when the status is `citation_check_passed`.

Keep missing data explicit. Ask for scale, latency, throughput, budget, current stack, data access and privacy requirements where absent. Discuss tradeoffs as validation questions, not established product advantages. Never promise savings, performance, compliance or security guarantees. OpenShift AI Self-Managed is not supported on MicroShift; edge and central serving must stay separate. Consult [product compatibility](product-compatibility.md) before any customer recommendation.
