# Security review — 2026-12-03

## Disposition

Release remains blocked on residual HIGH findings. No CVE is suppressed or waived. The original rc.1 images retain their recorded scan results; a UI hardening candidate removes unused Python and its dependent package manager from the final runtime while retaining nginx 1.24. Updates run before removal; subsequent updates require rebuilding the image.

Candidate UI scan: **0 CRITICAL, 3 HIGH, 428 MEDIUM, 401 LOW**, compared with rc.1's 6 HIGH. The removed findings were CVE-2026-82049 (python3 and python3-libs) and CVE-2026-57585 (python3-pip-wheel). A non-default UID 10001:0 served the page with HTTP 200 locally. Cluster validation of this candidate is pending refreshed authentication. The original cluster test is not evidence for this changed image.

## Remaining findings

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
