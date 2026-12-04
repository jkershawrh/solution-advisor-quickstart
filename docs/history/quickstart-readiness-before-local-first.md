> Historical snapshot preserved December 4, 2026. This describes earlier milestones, not current app behavior or release requirements. Start with the [current README](../../README.md).

# rh-ai-quickstart release-candidate readiness

Reviewed December 3, 2026. Target: [rh-ai-quickstart](https://github.com/rh-ai-quickstart). The [organization fork](https://github.com/rh-ai-quickstart/solution-advisor-quickstart) is submitted in contribution issue #85 with `work-in-progress` status. Acceptance and certification have not occurred.

The candidate is ready to present for **Level 1 community review**. Acceptance remains a maintainer decision. Use the [reviewer checklist](../reviewer-checklist.md) for outstanding requirements and the [upstream alignment review](../quickstart-alignment.md) for the business-first assessment. Level 2 redhat.com publication is a separate, later process.

## Current rc.5 follow-up

73 tests and Helm checks pass. The hardened non-root amd64 agent completed the normal MCP workflow and all six citation checks in 64.6 seconds. All three candidate images scanned with zero HIGH/CRITICAL findings. See [normal-workflow evidence](../validation/2026-12-03/prompt-hardening-validation.json). A recipient preflight and opt-in synthetic quality-review harness now make the remaining reviews reproducible. Live adversarial failures are retained; R3 remains an expert-review gate.

## Historical rc.4 follow-up

56 tests, Helm validation, non-root image smoke checks and zero HIGH/CRITICAL findings on all three candidate images passed. The final source and built amd64 agent each completed the two-call workload against Red Hat AI Inference CPU 3.5.0/Qwen3-14B with all six citation IDs (57.87 s and 51.77 s). These are individual observations, not capacity benchmarks. See the [serving audit](../validation/2026-12-03/serving-stack-audit.json) and [CPU overlay](../../releases/rhai-cpu-example.yaml). Fresh OpenShift deployment, independent installation and expert recommendation review remain separate gates.

Approved-content onboarding, three role prompts, a before/after learner exercise and a recommendation-review rubric are now included. The app still uses curated JSON catalogs, not document ingestion.

## Historical engineering evidence: rc.3

- Apache-2.0 license and NOTICE, authorized by the repository owner.
- Standalone retail architecture-planning use case, diagram, Helm deployment and guided learner journey.
- Standard MCP SDK transport; explicit industry selection; missing requirements remain unknown; model failures and detected truncation fail closed; citation coverage is visible.
- **41 Python 3.12 tests**, Helm lint and [CI for runtime commit e0d708d](https://github.com/jkershawrh/solution-advisor-quickstart/actions/runs/47207560432) passed. Documentation changes are checked separately by subsequent CI runs.
- Digest-pinned UBI 10 rc.3 images: **zero HIGH/CRITICAL scan findings** at validation time, plus non-root three-image smoke checks. These are time-bound scan results, not certified images.
- Two `qwen25-3b-cpu` workflows passed on the exact rc.3 digests: **17.48 seconds inside the pod, 18.05 seconds through the external route**, with all six supplied citation IDs. Output allowance 768, deadline 180 seconds, legacy token parameter enabled. See [sanitized CPU evidence](../validation/2026-12-03/cpu-validation.json).
- Model endpoint/name, output allowance and deadline are configurable. Larger models and Mac-hosted compatible APIs have not been qualified by these runs.
- Temporary release and namespace deleted, copied Secret removed, shared model services unchanged.
- Secret/disclosure review found no identified credentials or NDA-sensitive material within the reviewed scope; see [disclosure review](../disclosure-review.md).

## Evidence boundaries

The successful 3B endpoint runs supersede the earlier smaller-model incomplete-output result. The separate 8B CPU endpoint remains unqualified. Model labels do not independently establish physical hardware, runtime version or supported Red Hat AI configuration. Citation coverage does not prove answer correctness: the generated privacy assurance still needs expert review/correction.

Fresh-install, browser and catalog-outage tests are **historical rc.2 evidence**, not new rc.3 executions of those checks. rc.3 adds the CPU workflow, configuration and timeout changes; see [validation history](../validation/2026-12-03/README.md). The release reviewer should decide whether to repeat the complete journey on the selected handoff stack.

Historical immutable references: [rc.3 images](../../releases/0.1.0-rc.3-images.yaml). Historical rc.1 images retain known vulnerabilities and must not be used for new deployments. Private image access or a user-controlled build is required; the source repository is public. This QuickStart is distributed through GitHub and does not depend on a maintained hosted demo.

Current immutable references: [rc.5 images](../../releases/0.1.0-rc.5-images.yaml). The agent is updated; tools/UI are unchanged from rc.3. Private registry access or an independent build remains necessary.
