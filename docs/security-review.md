# Security review — 2026-12-03

> Historical image scan and review results, not a current scan of the local Python environment. Later rc.6 image findings are in [its dated evidence](validation/2026-12-04/rc6-images.json). Local operation uses Python source; image certification is not a prerequisite.

## Historical candidate: UBI 10 rc.3

The complete agent, tools and UI migration candidates scan with **zero HIGH and zero CRITICAL findings** using the Trivy database available at that scan. The runtime is digest-pinned UBI 10, Python 3.12.16 and vendor nginx. No ignore list, severity override, package-metadata removal or CVE waiver was used. Both OS and installed Python packages were scanned.

All 41 tests pass under Python 3.12. The three-image smoke test passes at UID 10001:0, including UI proxying, real MCP discovery/calls, invalid input and fail-closed model handling. The exact rc.3 digests passed the CPU workflow through both in-pod and external-route paths; see [cpu-validation.json](validation/2026-12-03/cpu-validation.json). Fresh-install, browser and catalog-outage checks belong to the historical rc.2 evidence, not a repeated rc.3 full-journey test. These are not certified images. Historical UBI 9 counts below are retained for traceability and do not describe the new candidates.

Use `scripts/scan-images.sh` with IMAGE_PREFIX, IMAGE_TAG and an absolute SCAN_DIR. It retains all severities and fails on HIGH/CRITICAL or missing OS scan results. Use `scripts/smoke-images.py --prefix PREFIX --tag TAG` after installing development requirements. No model credentials are required for this smoke test.

## Historical UBI 9 disposition

The historical rc.1 release remains blocked on its residual HIGH findings; this is not the current rc.3 scan status. No CVE is suppressed or waived. The original rc.1 images retain their recorded scan results; a UI hardening candidate removes unused Python and its dependent package manager from the final runtime while retaining nginx 1.24. Updates run before removal; subsequent updates require rebuilding the image.

Candidate UI scan: **0 CRITICAL, 3 HIGH, 428 MEDIUM, 401 LOW**, compared with rc.1's 6 HIGH. The removed findings were CVE-2026-82049 (python3 and python3-libs) and CVE-2026-57585 (python3-pip-wheel). A non-default UID 10001:0 served the page with HTTP 200 locally. This intermediate UBI 9 UI candidate was superseded by rc.2 and was not promoted. Its local test is retained as historical evidence.

## Historical UBI 9 findings

| CVE | Packages | Review / next action |
|---|---|---|
| CVE-2026-137992, CVE-2026-76641 | expat, all images | XML parsing findings; no fixed version reported. Library remains installed. Obtain vendor package remediation or reviewed applicability evidence. |
| CVE-2026-124851 | libzstd, all images | Compression-library finding; no fixed version reported. Do not remove required RPM dependencies or claim unreachability without dependency analysis. |
| CVE-2026-11940 | python3.11 and libs, agent/tools | Vendor describes crafted archive extraction. No first-party tarfile extraction found, but this is not proof covering every dependency. |
| CVE-2026-19445 | python3.11 and libs, agent/tools | Vendor describes server-side SNI context switching. Application serves plain HTTP behind the OpenShift route, with no first-party SNI callback. Keep the finding visible pending formal disposition. |
| CVE-2026-19553 | python3.11 and libs, agent/tools | Vendor describes TLS hostname verification bypass when server_hostname is absent. Outbound model traffic uses TLS; client/dependency behavior must be established before declaring non-applicability. |

A disposable container running `microdnf update --assumeno` against the current Python image reported **Nothing to do**. Rebuilding against the same configured UBI repositories is not a demonstrated fix. Replacing the interpreter or base major release requires new compatibility and workload tests; do not substitute an unqualified runtime to obtain a smaller scan count.

## Vendor references reviewed

- https://access.redhat.com/security/cve/cve-2026-11940
- https://access.redhat.com/security/cve/cve-2026-19445
- https://access.redhat.com/security/cve/cve-2026-19553
- https://access.redhat.com/security/cve/cve-2026-124851

Release acceptance requires scanning all exact image digests with a fresh database, resolving HIGH/CRITICAL findings or obtaining explicit security-owner disposition, and repeating the smoke/workload tests after runtime changes. Passing unit tests is not security approval.
