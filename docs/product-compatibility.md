# Product compatibility review — 2026-12-03

This repository is a deploy-it-yourself GitHub QuickStart. It does not depend on a maintained hosted demo. Images are build artifacts; users can build them into their own registry.

## What the evidence establishes

| Component | Evidence | Boundary |
|---|---|---|
| Application on OpenShift | End-to-end, failure and reinstall tests on 4.18.16/amd64 | UBI 10 application validated; not a supported-version recommendation for a new install |
| External model | rc.3: two complete workflows using qwen25-3b-cpu; historical rc.2: granite-3-2-8b-instruct | Runtime version and hardware not inspected; no OpenShift AI certification |
| MCP | SDK initialization, discovery and tool calls tested | Read-only local catalogs, not live hardware discovery |
| UBI runtime | UBI 10 migration candidate, Python 3.12 and vendor nginx | Zero HIGH/CRITICAL in candidate scans; see security review |
| Intel Xeon 6 | Family candidate only | Model/runtime/processor compatibility and capacity remain to be qualified |

## Required deployment choices

Select a currently supported OpenShift release and a matching OpenShift AI release from the [Red Hat supported configurations matrix](https://access.redhat.com/kb/rhoai-supported-configs). Reviewed December 3, 2026: the current 3.4/3.5 matrix starts at OpenShift 4.19.9. Our 4.18.16 application test therefore does **not** establish compatibility with those releases. Older OpenShift AI 2.x releases have a separate linked matrix; do not infer their support status from an older successful test.

The same official matrix explicitly excludes **MicroShift as an OpenShift AI Self-Managed host**. An edge site may be discussed separately from a supported central model-serving environment; the QuickStart has not validated that topology. Do not recommend installing OpenShift AI on MicroShift.

OpenShift networking, storage, security and Virtualization catalog entries are discovery candidates. Exact operator versions, storage drivers, guest support and security requirements must be reviewed for the customer's selected stack. The chart deploys none of these optional operators. A catalog citation is not an interoperability test.

To establish a supported Red Hat AI deployment profile, record the selected OpenShift AI/operator/runtime versions, model identifier, serving image digest and supported hardware, then repeat the workload against that endpoint. Retain sanitized evidence. This qualification remains open; the reviewed vendor matrix does not replace a deployment test.

## Catalog review status

The supported-configurations matrix and Python security advisories were accessible through web retrieval during this review. This supersedes the earlier assumption that all vendor retrieval is unavailable. It does not validate every catalog overview URL or every proposed architecture. Catalog entries remain `product_version_review_required` until their selected version and topology are qualified.

## UBI 10 migration qualification

The rc.3 candidate retains the digest-pinned UBI 10 and Python 3.12 base qualified during rc.2 validation. Follow the [RHEL 10 architecture requirements](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/considerations_in_adopting_rhel_10/index), including x86-64-v3 for the amd64 build, and verify the target host against the Red Hat container compatibility matrix. The changed runtime was tested on OpenShift 4.18.16: Python 3.12.16 started under an assigned non-root UID, the loader reported x86-64-v3/v4 support, and repeated live workflows plus fresh installation passed. This is observed application compatibility on that environment, not a vendor support certification for arbitrary hosts.
