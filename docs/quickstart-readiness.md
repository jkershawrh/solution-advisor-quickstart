# rh-ai-quickstart release-candidate readiness

Target: https://github.com/rh-ai-quickstart. Development source remains private under jkershawrh; no organizational transfer or publication has occurred.

## Completed

- Apache-2.0 license and NOTICE, authorized by repository owner on 2026-12-03.
- Business-led retail use case, architecture diagram, standalone Helm chart and guided journey.
- Configurable existing endpoint/Secret; no Launchpad runtime dependency.
- Standard MCP SDK initialization, discovery, calls and error handling, tested over HTTP.
- Catalog provenance, explicit selection, exact-span requirements and truncated-output rejection.
- Citation coverage checks, including fabricated IDs/URLs; displayed separately from factual correctness.
- Thirty automated tests, Helm lint, secret scan and GitHub CI.
- Three linux/amd64 images published by digest; minimal Python runtime removes the compiler toolchain.
- Live workflow and browser evidence validation on OpenShift 4.18.16 using granite-3-2-8b-instruct through the existing MaaS gateway.
- Live dependency-failure, scoped uninstall and fresh reinstall tests, followed by another successful live request.

## Remaining acceptance gates

- UBI 10 migration candidates clear the HIGH/CRITICAL scan gate. Fresh OpenShift and live-model validation is still required for these changed runtimes; rc.1 remains historical and has unresolved vulnerabilities.
- Product expert review of catalog links, selected product versions and compatibility. Automated vendor-site retrieval failed; references remain marked product_version_review_required.
- The external MaaS endpoint's underlying runtime/version and hardware were not inspected. No OpenShift AI runtime-version or CPU/GPU performance certification is implied.
- Answer correctness and architecture suitability require expert evaluation; citation coverage does not prove either. Some earlier model runs timed out or failed citation checks and are not qualification passes.
- Organizational membership/transfer, public visibility and publication acceptance; maintainer backup and support arrangements.

See validation/2026-12-03 and releases/0.1.0-rc.1-images.yaml for the candidate evidence. Do not describe this candidate as certified or production-ready.

## Follow-up review

See [security review](security-review.md) for the UI candidate reducing HIGH findings from six to three, and [product compatibility](product-compatibility.md) for the verified OpenShift AI/MicroShift exclusion. Original rc.1 scan counts remain historical evidence. New UI cluster validation and removal of the temporary validation namespace are pending refreshed infra01 authentication. No hosted service is part of this QuickStart.

## UBI 10 remediation

The next candidate resolves the reported HIGH findings through vendor runtime updates, without suppressions. Thirty Python 3.12 tests and the full three-container transport/failure smoke test pass. See security-review.md. The current cluster login is expired, so new-runtime cluster validation and temporary namespace cleanup remain pending.
