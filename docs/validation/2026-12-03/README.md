> Historical December 3 evidence for earlier releases and experimental drafting. For current local workflow behavior, use the [README](../../../README.md) and [current readiness](../../quickstart-readiness.md). These records do not impose local deployment or certification requirements.

# Release candidate validation — 2026-12-03

## Historical rc.5 prompt-hardening checks

See [normal-workflow validation](prompt-hardening-validation.json), the [retained adversarial baseline](recommendation-baseline.json) and [review rubric](../../recommendation-review.md). 73 tests and Helm checks pass; the non-root amd64 container completed the normal workflow with all six citations. All three images scanned with zero HIGH/CRITICAL findings. Prompt changes mitigate a demonstrated unsupported-guarantee failure; semantic review remains mandatory. The [rc.5 image lock](../../../releases/0.1.0-rc.5-images.yaml) pins the changed agent and unchanged tools/UI.

## Historical rc.4 serving qualification

The [serving audit](serving-stack-audit.json) records the exact Red Hat AI Inference CPU 3.5.0 image/model provenance, client settings, two passing final runs, earlier failures and review limits. The [rc.4 image lock](../../../releases/0.1.0-rc.4-images.yaml) identifies the tested agent update and unchanged tools/UI. 56 tests, Helm, non-root smoke and zero HIGH/CRITICAL image scan findings passed. No temporary OpenShift application deployment was created in this follow-up.

## Historical rc.3 CPU result

See `cpu-validation.json`: two complete CPU-labeled endpoint workflows passed, including the external route and all citation IDs. The corrected output parameter is required for this provider. 41 tests, Helm validation, non-root image smoke tests and all three HIGH/CRITICAL scans pass. The 8B CPU configuration remains unqualified; successful 3B runs do not qualify every model.

## Serving-stack follow-up

See [serving-stack-audit.json](serving-stack-audit.json) and the [product compatibility review](../../product-compatibility.md). The successful rc.3 endpoint is a custom OpenVINO server on UBI; it does not establish packaged Red Hat AI Inference compatibility. A separate Red Hat CPU image was inspected. Its qualification status and live attempts are recorded independently; no shared model deployment was modified.

## Historical rc.2 result

The UBI 10 rc.2 digests passed three live workflows (20.36–22.24 seconds), a fresh-install workflow (21.48 seconds), browser evidence review and dependency-failure handling. Actual pods used Python 3.12.16 with a non-root assigned UID; the loader confirmed x86-64-v3/v4 host support. See ubi10-candidate.json, ubi10-openshift.json and ubi10-cleanup.json.

The temporary release and namespace have been deleted, including the copied model Secret and namespace image references. Shared model infrastructure was not changed. No hosted QuickStart service remains.

The separate CPU-labeled model trial failed at draft generation because its context window was too small. It is not a qualifying configuration. See the [historical workflow](../../history/ai-workflow-before-local-first.md) for the stage explanation and measurements.

## Historical rc.1 evidence

The sections below describe the earlier UBI 9 candidate, not the current image security status.

## Environment and immutable images

Application platform: OpenShift 4.18.16, amd64, temporary validation environment. Isolated namespace: `solution-advisor-qs-validation`.

The three running image digests match releases/0.1.0-rc.1-images.yaml exactly. Quay repositories remain private. Validation used identical digests copied to the namespace-local OpenShift registry with the existing cluster identity; local registry credential files were not accessed.

Agent and catalog image source: `c0fd99f`. UI source: `17b2a18` (unchanged UI code since then). Later commits contain packaging and evidence only.

## Results

- 30 Python 3.11 tests pass, including real MCP SDK client/server HTTP interoperability.
- Helm lint, manifest scoping tests and secret scan pass.
- Initial complete final-image workload: 21.40 seconds; two model calls, six tool calls, all six expected record IDs cited, no unknown citations/URLs.
- Browser test: draft, selection rationale, citation coverage, tool arguments/results and both inference records visibly present. Industry clarification returns 422. The UI still displays Markdown formatting markers as plain text; presentation polish remains optional work.
- Dependency failure: catalog scaled to zero in the isolated namespace; request returns 502 without a fabricated brief. Catalog restored successfully.
- Helm uninstall: all owned Deployments, Services, Routes, ConfigMaps and pods removed; existing model Secret and namespace preserved.
- Fresh reinstall: all three containers ready at exact digests. Repeat workload passed in 22.06 seconds with complete citation coverage and no unknown URLs.

Model: `granite-3-2-8b-instruct`, through the existing MaaS service. Two calls per workload; these durations are observations, not benchmark claims. Underlying inference hardware/runtime version was not independently verified.

## Important limits

The initial CPU 8B candidate exceeded the 60-second generation limit. The smaller Qwen CPU candidate produced an incomplete, poorly grounded result. Neither is recorded as a qualifying model configuration. Exact-span extraction, truncated-output rejection and citation-ID instructions were added before the final successful Granite tests.

Citation coverage is not answer correctness. Generated text can still overstate suitability or security; a product expert must review the draft and the catalog's version-specific support claims. No customer sizing, measured savings or compliance guarantee has been validated.

## Security scan disposition

All final images have zero CRITICAL findings. Agent and tools each retain 9 HIGH findings; UI retains 6 HIGH findings. No fixed versions are reported for those HIGH findings in this scan. See scan-summary.json for package/CVE identifiers. These findings still require risk review; they have not been waived or declared safe.

Full scanner outputs are retained outside the repository; the committed summary ties findings to exact image digests. Scans use Trivy's vulnerability database available on the validation date. New database revisions can change results.

## Handoff

Do not run the current one-call validator against rc.3: it expects a discovery response that rc.3 does not implement. To reproduce an old result, use the source revision and matching validation script recorded with that release in an isolated checkout. For current local use, follow the [README](../../../README.md) and current validator. No maintained demo endpoint is provided. Historical images are not a recommendation for new deployment.
