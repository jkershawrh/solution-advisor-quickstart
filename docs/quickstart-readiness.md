# rh-ai-quickstart release-candidate readiness

Target: https://github.com/rh-ai-quickstart. Development source remains private under jkershawrh. No organizational transfer, public publication or vendor certification has occurred.

## Completed engineering checks

- Authorized Apache-2.0 license and NOTICE.
- Standalone business-led retail QuickStart, architecture diagram, Helm chart and learner journey; no hosted-service or ordering-system dependency.
- Standard MCP SDK interoperability, explicit selection, exact-span requirements, truncated-output rejection and citation coverage checks.
- Thirty Python 3.12 tests, Helm lint, secret scanning and CI pass.
- Digest-pinned UBI 10 rc.2 images: zero HIGH/CRITICAL findings without suppression; repeatable scan and container smoke scripts.
- Exact rc.2 digests validated on OpenShift 4.18.16/amd64 with assigned non-root UID and observed x86-64-v3/v4 support.
- Three live workflows, fresh-install repeat, browser evidence inspection and fail-closed catalog outage check pass.
- Temporary deployment and namespace deleted after testing; copied model Secret removed; shared model infrastructure unchanged.
- Documentation disclosure review and full Git-history secret scan complete; no credentials or NDA-sensitive material identified in the reviewed content.
- AI workflow and per-stage latency documented, including the failed CPU context-window trial.

## Remaining admission decisions

- Product expert review of the generated recommendations and selected product versions. Citation coverage is not factual correctness or customer suitability. Catalog references remain `product_version_review_required`.
- External model-serving runtime/version and hardware were not independently inspected. Successful endpoint use is not OpenShift AI runtime certification or a CPU/GPU performance claim.
- The tested CPU-labeled endpoint is not qualified: its 4,096-token context window rejected the drafting request. Retain the tested `granite-3-2-8b-instruct` configuration or qualify a replacement separately.
- Organizational acceptance/transfer/public visibility, backup maintainer and support ownership.

Engineering evidence is in `validation/2026-12-03`; current image values are `releases/0.1.0-rc.2-images.yaml`. Historical rc.1 images retain known findings and are not recommended for new deployments. The QuickStart is ready for maintainer/product review, not certified or production-approved.
