# Release candidate validation — 2026-12-03

## Environment and immutable images

Application platform: OpenShift 4.18.16, amd64, infra01. Isolated namespace: `solution-advisor-qs-validation`.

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

Full scanner outputs are retained locally under `/private/tmp/qs-release`; the committed summary ties findings to exact image digests. Scans use Trivy's vulnerability database available on the validation date. New database revisions can change results.

## Handoff

The candidate was left in the isolated validation namespace after cleanup/reinstall testing. Follow-up cleanup is pending refreshed cluster authentication; it is not a hosted QuickStart service. It uses the existing model Secret and private registry access. This is a controlled-lab deployment, not a production service; authentication and ingress policy must be chosen before broader exposure.

Run `scripts/validate-live.py` for repeatable workload evidence. It exits 2 when citation review is required, even if transport/workflow checks pass. Use `helm uninstall advisor -n solution-advisor-qs-validation` to remove only the application; do not delete shared model infrastructure.
