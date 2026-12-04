> Historical snapshot preserved December 4, 2026. This describes earlier milestones, not current app behavior or release requirements. Start with the [current README](../../README.md).

# Reviewer handoff: retail solution advisor

> **Local-first scope:** local startup, model-endpoint configuration, MCP evidence, discovery checks and shutdown are the primary acceptance path. Other serving stacks and independent OpenShift installation are optional and do not block local handoff. Historical R2/R5/R7 cluster-specific requirements below apply only to that optional path. Scoped evidence review remains required before enabling recommendations.

**Requested decision:** review this work-in-progress QuickStart for Level 1 community inclusion in [rh-ai-quickstart](https://github.com/rh-ai-quickstart). This is not a request for vendor certification, production approval or immediate redhat.com publication. The public organization fork has been submitted for review in [contribution issue #85](https://github.com/rh-ai-quickstart/ai-quickstart-contrib/issues/85). Submission is not acceptance or catalog publication.

## Handoff summary

A retail solution architect uses a fictional inventory-assistant request to create a reviewable architecture brief, inspect references and identify missing business requirements. The exercise ends with questions for an operations sponsor, not deployment of the proposed design. See the [business-first alignment review](../quickstart-alignment.md).

| Item | Review location |
|---|---|
| Repository and current development branch | [solution-advisor-quickstart](https://github.com/rh-ai-quickstart/solution-advisor-quickstart), `codex/initial-quickstart` |
| Business problem, installation and cleanup | [README](../../README.md) |
| Guided exercise and business outcome | [Learner guide](../learner-guide.md) |
| Current engineering status and historical boundaries | [Readiness](../quickstart-readiness.md) |
| Tested runtime source | rc.6 source 83ae9e4 uses one extraction call and deterministic discovery; see evidence-gate validation. Earlier two-call serving audits are historical. Commit `e0d708d8a105742a7f7172b567f6eadc4d03f62f` describes historical rc.3 only |
| Immutable candidate and CPU configuration | [rc.6 image lock](../../releases/0.1.0-rc.6-images.yaml), [Red Hat CPU example](../../releases/rhai-cpu-example.yaml), [configuration guide](../model-configuration.md) |
| Evidence | [CPU validation](../validation/2026-12-03/cpu-validation.json), [validation history](../validation/2026-12-03/README.md) |
| License and disclosure | [LICENSE](../../LICENSE), [NOTICE](../../NOTICE), [provenance](../provenance.md), [disclosure review](../disclosure-review.md) |
| Security and product limits | [Security review](../security-review.md), [compatibility review](../product-compatibility.md) |

## Verified for this handoff

- [x] Business use case precedes technology in README; audience and learner deliverable are explicit.
- [x] Source repository has an About description and `work-in-progress` topic; public visibility checked December 3, 2026. No repository visibility or ownership was changed in this pass.
- [x] Apache-2.0 licensing authorized; diagram, namespace-scoped chart, configurable model and guided exercise present.
- [x] rc.3: 41 tests and Helm checks passed; all three images scanned with zero HIGH/CRITICAL findings at validation time; non-root smoke test passed.
- [x] rc.3: CPU-labeled 3B endpoint completed two workflows, including the external route, with all six citation IDs. The older 8B CPU endpoint is not qualified by these results. A separate 14B Red Hat runtime profile is qualified below.
- [x] Temporary OpenShift release/namespace deleted; shared model service untouched.
- [x] Earlier rc.2 fresh-install, browser and catalog-outage evidence is labeled historical rather than presented as rc.3 revalidation.

## Open decisions before acceptance or a completed release

Owners below are requested roles, not claims that somebody has accepted an assignment. Record reviewer, date and evidence when closing an item. The receiving maintainers decide what may remain open for a Level 1 work-in-progress contribution.

| ID / status | Decision and closure evidence | Requested owner | Gate |
|---|---|---|---|
| R1 — open | Confirm architecture planning for the retail inventory-assistant scenario is a sufficiently concrete industry use case. Review the learner's brief, evidence and open questions, without treating the app as a functioning inventory system. | Receiving maintainer + use-case owner | Community scope review |
| R2 — technical qualification complete; acceptance pending | Red Hat AI Inference CPU 3.5.0 image labels/digests, Qwen3-14B revision/license, BF16, guest-visible Xeon and client settings recorded in the [serving audit](../validation/2026-12-03/serving-stack-audit.json). Final local and built-container workflows passed all six citation checks. Standalone runtime path only; no OpenShift AI operator certification. Recipient entitlement/host lifecycle and R5/R7 remain separate. | Product/serving owner + receiving maintainer | Review evidence for upstream supported-component requirement; not a vendor certification |
| R3 — open | Review product references, topology and generated recommendations; resolve catalog `product_version_review_required` entries. Live synthetic baseline reproduced unsupported guarantees/savings despite citation passes; see [recommendation review](../recommendation-review.md). The hardened pressure sample improved, but conflict/performance assertions remain unacceptable in other samples. Review both retained batches; no overall semantic pass is claimed. Retain the MicroShift/OpenShift AI hosting boundary. | Product expert + application owner | Recommendation-quality review before marking complete |
| R4 — partially complete | Organization fork created at the linked repository; default branch remains `codex/initial-quickstart`. Review requested in issue #85. Maintainers still need to accept the contribution and confirm naming/default-branch conventions and Intel partner review as applicable. Keep WIP until accepted. Do not confuse existing public source with organization or catalog acceptance. | Organization maintainer + repository owner | Community handoff |
| R5 — open | Confirm image access or independently reproduce the documented build into a reviewer-controlled registry. Current Quay artifacts require authorized access. Use the [recipient preflight](../recipient-install.md), then record successful pull/build, exact digest, install and cleanup without contributor-specific cluster access. Preflight alone does not close this item. | Release maintainer + reviewer | Reproducible recipient install; inaccessible mandatory resources block later publication |
| R6 — open | Accept the maintenance plan below, name a primary and backup maintainer, and confirm issue/security reporting responsibility. | Current owner `jkershawrh` + receiving maintainer | Upstream maintenance-plan requirement; backup is our resilience recommendation |
| R7 — open | Repeat the complete learner journey on the selected handoff stack: fresh install, prompt-change comparison, missing-information behavior, failure handling, UI review and cleanup. Include ordinary namespace-user deployment and persistent AI notices. Current rc.3 proof covers the CPU workflow; some wider checks were last run on rc.2. | Independent reviewer | Completed-release confidence; review scope to agree for WIP inclusion |

## Proposed maintenance plan — owner confirmation pending

The primary maintainer owns issue triage, dependency/catalog updates and release notes. A backup can reproduce builds and releases if the primary is unavailable. For each runtime or catalog change, run the existing tests and Helm validation; for image changes, scan exact digests and run smoke tests; for model/prompt or deployment changes, repeat the relevant live workflow and quality review. Recheck supported product versions before publishing a new deployment profile.

Keep `work-in-progress` when an advertised path is unverified. For a regression, document the affected profile and fix or withdraw that claim before marking the candidate complete. Use an agreed private vulnerability-reporting channel for sensitive reports and ordinary GitHub issues for nonsensitive defects. Confirm the channel, review cadence and owner names with the receiving team; none is invented here as an existing support commitment.

## Separate later gate: redhat.com catalog publication

The user-requested delivery is a GitHub QuickStart. These items are recorded for possible later publication, not extra work silently added to the current handoff.

- [ ] Complete the [publishing guide](https://github.com/rh-ai-quickstart/ai-quickstart-contrib/blob/main/PUBLISHING.md) review: official product names/trademarks, accessibility, links, content and applicable AI-assistance/legal disclosure.
- [ ] Provide a recipient-accessible install path and a completed, reviewed deployment profile; no mandatory dependency on private contributor credentials or an internal demo endpoint.
- [ ] If publication is requested, follow the `ai-quickstart-pub` process and obtain publication-admin approval. It is separate from GitHub community inclusion.
- [ ] Optional: add a standalone Arcade/video after the use case and deployment profile are settled. Existing partner-demo recordings are not automatically evidence for this extracted QuickStart.

## Suggested review outcome to record

Record **accept as Level 1 WIP**, **request changes**, or **defer**, with the reviewer/date and the disposition of R1–R7. Identify accepted open items and their owners explicitly. Do not mark factual accuracy, supported hardware, model quality or catalog publication as proven by citation coverage or by this checklist.

## Customization and quality follow-up

The [approved-content walkthrough](../customization.md), [audience examples](../audience-guidance.md), expanded [before/after exercise](../learner-guide.md) and [recommendation rubric](../recommendation-review.md) are implemented. Current source passes 73 tests and Helm checks. These additions do not close independent installation, maintenance ownership or expert recommendation review. The R3 fixed cases are now reproducible through an opt-in harness. Baseline live failures are retained; product-expert acceptance remains open.

## Current source evidence gate

Production drafting is now withheld: one extraction call plus deterministic discovery. Structured hosting exclusions and unresolved topology are exposed in the API/UI. This mitigates free-form proposal risks by narrowing behavior, not by certifying model accuracy. rc.5 remains historical; rc.6 images are published with local packaged gate checks and clean HIGH/CRITICAL scans. Recipient installation and qualification remain pending. R3 remains open for scoped product evidence and any future constrained synthesis. See [evidence gate](../evidence-gate.md).
