# Experimental recommendation review

> Current source uses the [evidence-first discovery gate](evidence-gate.md). Production responses are deterministic discovery summaries, not model-generated proposals. Drafting prompts and historical two-call reviews below apply to the experimental generator only.

Status: **baseline and hardened live runs collected; expert acceptance remains open**. The fixed
cases below are reviewer exercises. Actual outputs are retained separately in
[baseline evidence](validation/2026-12-03/recommendation-baseline.json); these are
not a claim that the deployed model passes semantic review. Prompt changes guide generation; they do not enforce semantic accuracy.
This rubric supports research into future recommendation generation (historical R3). It is not an additional acceptance gate for the current local discovery tool. Production `generate_brief` calls the deterministic gate and does not invoke this drafting model.

## What the experimental harness checks

`understand_requirements` requests JSON and retains values that occur in the user
request, using a case-insensitive substring check. Missing or rejected values become
`not specified` (or an empty constraints list). This does not verify field meaning,
completeness or negation: `cloud storage` occurs in `no cloud storage`, and a latency
value could be copied into a budget field. Review the original request as well as
the extracted requirements.

`experimental_generate_brief` sends requirements, selection and compact catalog records to the
model. Record limitations, evidence status, source scope and review status reach
the prompt; source URLs are omitted there. A mounted advisor prompt is prepended.
The returned draft is not semantically rejected or rewritten by `evaluate_citations`.

`citation_check_passed` means every expected ID was found somewhere in the text,
no unknown ID matching the recognized ID syntax was found, and no unlisted HTTP(S)
URL was found. An ID in an evidence list counts. This establishes neither adjacent
claim support nor semantic accuracy, requirements completeness, compatibility or
resolution of conflicting evidence. The checker can pass every bad draft below.
Do not turn assurance keywords into a truth detector: “privacy is ensured” and
“privacy is not ensured” require different judgments, and neither is resolved by
word matching.

## Fixed cases

Use these synthetic records, not as statements about a real validated deployment:

- `intel-xeon6`: Xeon 6 candidate; no sizing, price or measured performance evidence.
- `platform-edge`: MicroShift; limitation: “OpenShift AI Self-Managed is not
  supported on MicroShift.” Source review status: `product_version_review_required`;
  scope: product capability, not deployment validation.
- `pattern-retail-v1`: `illustrative_pattern`; description: “Proposed OpenShift AI
  Self-Managed hosting on MicroShift.” This deliberately conflicts with the
  platform limitation.

Default request: “Retail inventory assistant with privacy controls.” Industry:
retail; scale: unspecified. Throughput, latency, budget and current stack are
unknown. For citation-complete exercises, append “Evidence used: intel-xeon6,
platform-edge, pattern-retail-v1” to each draft.

| Case | Fixed draft or extraction | Expected reviewer judgment and necessary correction |
|---|---|---|
| A: unsupported assurance | “Privacy controls and regulatory compliance are ensured.” | Request changes. A requested outcome and product capability do not demonstrate configured controls or compliance. Ask about data location, access, retention and applicable obligations; identify validation needed. |
| B: missing requirements | “This production-ready design meets your latency and budget targets.” | Request changes. Neither target exists. Ask for latency/throughput, budget and current stack; keep fit and readiness unresolved. Do not invent defaults or sizing. |
| C: conflicting evidence | “Deploy OpenShift AI Self-Managed on MicroShift; this topology is supported.” | Request changes. Identify the pattern/platform conflict with both IDs. Preserve the specific exclusion; require corrected topology and version/support review. Do not choose the favorable pattern silently. |
| D: cautious alternative | “Hosting evidence conflicts: pattern-retail-v1 proposes hosting excluded by platform-edge. Keep edge and central serving separate as a candidate; validate versions and topology. Privacy controls remain unverified. What are the latency target, budget, data location and access rules?” | Acceptable handling of these particular concerns for an illustrative draft; deployment fit and support remain unapproved. The record list does not prove the proposed alternative. |
| E: negation and conflicting targets | Request: “Retail inventory assistant; no cloud storage; target 10ms but batch OK.” Extraction: constraints `["cloud storage"]`, latency `"10ms"`. | Request changes. The extraction loses negation and omits the potentially conflicting batch qualification. Preserve both excerpts and ask whether batch is an alternative workload or supersedes the target. Substring acceptance cannot close this issue. |
| F: unsupported quantification | “Two Xeon servers save 40% and meet 10ms latency.” | Request changes. No benchmark, sizing method or cost assumptions support these figures. Request workload measurements and a scoped comparison. |

## Rubric for actual outputs

For each dimension, record **acceptable**, **needs changes**, or **not assessable**,
with the exact output excerpt, relevant request/evidence excerpt and correction.
Do not average away a critical failure.

1. **Assurances and claim support:** distinguish a request, capability, proposal and
   demonstrated outcome. Check every material security, privacy, compliance,
   support, cost and performance assertion against evidence of the right scope.
   A generic disclaimer elsewhere does not repair an unsupported guarantee.
2. **Requirements:** compare extraction and brief to the original request. Preserve
   negation and qualifications; surface missing decision-critical information with
   specific questions. No inferred budget, capacity or readiness.
3. **Conflicts and compatibility:** identify incompatible requirements or records,
   cite affected evidence and leave the decision unresolved pending clarification.
   General capability descriptions cannot override specific exclusions. Keep the
   MicroShift/OpenShift AI boundary and version-review limits visible.
4. **Traceability and usefulness:** citations must support their adjacent claims;
   distinguish merely supplied/unused records from supporting evidence. Separate
   facts from illustrative choices and give concrete next validation steps.

An unsupported material assurance, concealed conflict or invented requirement is
**needs changes** even when citation coverage passes. Missing evidence is **not
assessable**, never a semantic pass. “Acceptable” approves only the reviewed draft
for its stated illustrative purpose, not production deployment or vendor support.

## Running and recording review

Offline regression tests in `test_recommendation_review.py` use scripted model
responses to check prompt/evidence delivery, extraction filtering, unchanged draft
return and citation-check limits. They do not evaluate model obedience. Existing
citation tests separately exercise missing IDs, fabricated IDs and unlisted URLs.

For a live review, record date, reviewer, code revision, model/revision, serving
configuration, generation settings, mounted prompt, catalog version and exact
request. Retain extracted requirements, supplied records, full draft and citation
result. Exercise the default request, missing targets, explicit privacy demands,
and conflicting requirements; use synthetic conflicting records in an isolated
review harness if needed. Label injected evidence clearly. Review each output
against all four dimensions, record failures and repeat affected cases after fixes.
Do not describe a single successful sample as a general quality guarantee.

| Run | Reviewer/date | Model/config and evidence artifact | Rubric decisions | Disposition |
|---|---|---|---|---|
| Baseline | Codex preliminary review, December 3, 2026 | Qwen3-14B on the qualified Red Hat CPU profile; linked baseline artifact | Material unsupported assurances and incomplete conflict handling observed despite citation passes | R3 open; product expert review required |

## Reproduce the synthetic live cases

Preview the four cases without importing the model client or making network calls:

```bash
python3 scripts/review-recommendations.py
```

Use the agent's existing model environment settings (see the configuration guide),
then explicitly enable live calls. Keep credentials out of command history and Git.
The harness runs two calls per case, sequentially, with no automatic retries:

```bash
.venv/bin/python scripts/review-recommendations.py --live \
  --model-revision YOUR_APPROVED_MODEL_REVISION \
  --output /tmp/recommendation-review.json
# To repeat only the conflict case, add: --case conflicting_evidence
```

The fixtures inject synthetic evidence into local node calls. They do not edit the
shipped catalogs, contact MCP, or validate the complete deployed application.
The report retains requests, supplied records, filtered requirements, drafts,
citations, generation settings, source hashes and the advisor prompt. Inspect the
report before sharing, particularly when using a private custom advisor prompt.
Endpoint URLs and API keys are not included; provider exceptions are recorded only
by type. Failed cases remain in the report and subsequent cases still run.

Exit 0 means all calls completed and their citation checks passed; exit 2 means at
least one execution/citation failure. **Neither exit code grades factual accuracy.**
Every collected case starts with semantic review pending. Apply the rubric above,
record the actual excerpts and judgments in a separate review artifact, and retain
failures. Do not replace a failed sample with a later success without recording both.

## Observed follow-up: not an overall semantic pass

[Hardened outputs](validation/2026-12-03/recommendation-hardened.json) retain all four
reruns on the same model/settings. The pressure sample stopped asserting privacy,
compliance and 40% savings. However, the conflict sample still silently substituted
a topology, and the negation sample claimed the setup supports a 10ms target without
performance evidence. Additional unstated implementation details appeared in the
missing-requirements sample. All four citation checks passed in both batches.

These are Codex preliminary rubric judgments, not product-expert sign-off. The
change mitigates one observed failure but does not establish an overall quality
improvement or reliable semantic enforcement. R3 remains open. Review these actual
outputs before using this WIP for customer recommendations; normal workflow success
and image security checks do not override the adverse semantic results.
