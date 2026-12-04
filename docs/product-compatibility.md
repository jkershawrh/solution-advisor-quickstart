# Product compatibility review — 2026-12-03

> Historical serving/container qualification observations from December 3, 2026. These do not describe the current local one-call discovery path and are not local prerequisites. Current setup is in the [README](../README.md); no claim is made that these product support matrices remain current.

This repository is a deploy-it-yourself GitHub QuickStart. It does not depend on a maintained hosted demo. Images are build artifacts; users can build them into their own registry.

## What the evidence establishes

| Component | Evidence | Boundary |
|---|---|---|
| Application on OpenShift | End-to-end, failure and reinstall tests on 4.18.16/amd64 | UBI 10 application validated; not a supported-version recommendation for a new install |
| External model | rc.3: two complete workflows using qwen25-3b-cpu; historical rc.2: granite-3-2-8b-instruct | Follow-up inspection found a custom OpenVINO server on UBI for the 3B CPU endpoint; this is not the packaged Red Hat AI Inference runtime |
| MCP | SDK initialization, discovery and tool calls tested | Read-only local catalogs, not live hardware discovery |
| UBI runtime | UBI 10 migration candidate, Python 3.12 and vendor nginx | Zero HIGH/CRITICAL in candidate scans; see security review |
| Intel Xeon 6 | CPU serving pods expose Xeon 6767P and AVX2/AVX-512/AMX | Guest-visible identification is not capacity qualification or a support certification |

## Historical deployment choices reviewed

Select a currently supported OpenShift release and a matching OpenShift AI release from the [Red Hat supported configurations matrix](https://access.redhat.com/kb/rhoai-supported-configs). Reviewed December 3, 2026: the current 3.4/3.5 matrix starts at OpenShift 4.19.9. Our 4.18.16 application test therefore does **not** establish compatibility with those releases. Older OpenShift AI 2.x releases have a separate linked matrix; do not infer their support status from an older successful test.

The same official matrix explicitly excludes **MicroShift as an OpenShift AI Self-Managed host**. An edge site may be discussed separately from a supported central model-serving environment; the QuickStart has not validated that topology. Do not recommend installing OpenShift AI on MicroShift.

OpenShift networking, storage, security and Virtualization catalog entries are discovery candidates. Exact operator versions, storage drivers, guest support and security requirements must be reviewed for the customer's selected stack. The chart deploys none of these optional operators. A catalog citation is not an interoperability test.

To establish a supported Red Hat AI deployment profile, record the selected OpenShift AI/operator/runtime versions, model identifier, serving image digest and supported hardware, then repeat the workload against that endpoint. Retain sanitized evidence. The follow-up below qualifies the standalone model/API path; a vendor matrix alone does not replace a deployment test.

## Catalog review status

The supported-configurations matrix and Python security advisories were accessible through web retrieval during this review. This supersedes the earlier assumption that all vendor retrieval is unavailable. It does not validate every catalog overview URL or every proposed architecture. Catalog entries remain `product_version_review_required` until their selected version and topology are qualified.

## UBI 10 migration qualification

The rc.3 candidate retains the digest-pinned UBI 10 and Python 3.12 base qualified during rc.2 validation. Follow the [RHEL 10 architecture requirements](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/considerations_in_adopting_rhel_10/index), including x86-64-v3 for the amd64 build, and verify the target host against the Red Hat container compatibility matrix. The changed runtime was tested on OpenShift 4.18.16: Python 3.12.16 started under an assigned non-root UID, the loader reported x86-64-v3/v4 support, and repeated live workflows plus fresh installation passed. This is observed application compatibility on that environment, not a vendor support certification for arbitrary hosts.

## Serving-stack qualification follow-up

The previously passing 3B endpoint runs a custom OpenVINO server on UBI 9 Python 3.11. Observed packages are OpenVINO 2026.2.1, optimum-intel 2.0.0, Transformers 5.0.0 and PyTorch 2.12.1. No installed vLLM package was found. Red Hat UBI provenance does not extend Red Hat AI product support to this assembled server. Keep the rc.3 result as application/API compatibility evidence only.

Choose one of these paths explicitly:

| Path | Version selection | Qualification boundary |
|---|---|---|
| Standalone Red Hat AI Inference CPU container | The [3.5 CPU guide](https://docs.redhat.com/en/documentation/red_hat_ai_inference/3.5/html/getting_started/about-cpu-inference_getting-started) documents `registry.redhat.io/rhaii/vllm-cpu-rhel9:3.5.0`. Resolve and retain its immutable digest using authorized registry access. | The [deployment matrix](https://docs.redhat.com/en/documentation/red_hat_ai/3/html/supported_product_and_hardware_configurations/rhaiis-supported-deployment-environments_supported-configurations) lists OpenShift 4.14+ and RHEL 9.2+. Check host lifecycle, entitlement and hardware independently. This path does not establish OpenShift AI integration. |
| OpenShift AI managed serving | Select an operator, serving runtime and OpenShift version together from the current matrix above. | Existing application tests on 4.18 do not qualify OpenShift AI 3.4/3.5. The [2.x matrix](https://access.redhat.com/kb/rhoai-supported-configs-2.x) and [lifecycle policy](https://access.redhat.com/support/policy/updates/rhoai) must be checked for an older installation. |
| Other compatible API, including a Mac-hosted model | Configure endpoint, model, output allowance and timeout. | API compatibility only; no claim that the Red Hat CPU container is supported on Apple Silicon or that arbitrary models are interchangeable. |

The [CPU hardware matrix](https://docs.redhat.com/en/documentation/red_hat_ai/3/html/supported_product_and_hardware_configurations/rhaiis-supported-ai-accelerators_supported-configurations) lists Intel Xeon and AMD EPYC, with AVX2 as the baseline and AVX-512/AMX where available. Its general memory guidance is not model sizing. A 14B CPU example requiring 64 cores and 96 GiB per replica must not become the QuickStart's minimum or default recommendation.

A read-only inspection found a separate running CPU candidate, subsequently tested below, on OpenShift 4.18.36 with vLLM `0.24.0+rhaiv.9`, BF16 Qwen3 architecture, a 4,096-token context and the Red Hat AI Inference image. See [serving audit](validation/2026-12-03/serving-stack-audit.json) for digests and unresolved checks. The [product/version matrix](https://docs.redhat.com/en/documentation/red_hat_ai/3/html/supported_product_and_hardware_configurations/rhaiis-product-and-version-compatibility_supported-configurations) associates vLLM 0.24.0 with release 3.5.0; that version mapping is now corroborated by the packaged image labels. The follow-up read `/root/buildinfo/labels.json` inside the running image and verified product version 3.5.0, release 1786546422, vendor Red Hat. Model staging references Qwen/Qwen3-14B; the publisher confirmed revision `40c069824f4251a91eefaf281ebe4c544efd3e18` and Apache-2.0 licensing. No shared serving deployment was changed.

The qualification below establishes the selected image release, model provenance and completed client workflow. Each recipient must still verify entitlement, supported host lifecycle and deployment topology and repeat the workload in their environment. Separately review the generated recommendations under R3. Neither product packaging nor citation coverage establishes factual accuracy.

Historical attempt before disabling thinking: the candidate workflow retry reached vLLM (HTTP 200), but requirement extraction was rejected as truncated or filtered under the existing 512-token extraction allowance. The application returned HTTP 502 and produced no brief. That attempt failed qualification. The subsequent explicit thinking-mode profile below supersedes it; this is not a throughput benchmark.

### Historical two-call client configuration

The source tested in that historical run used `thinkingMode: disabled` for Qwen3, leaving extraction at 512 tokens and drafting at 768, with a 180-second per-call deadline. This sends `chat_template_kwargs.enable_thinking=false` per request; the shared server is unchanged. The final local-agent workflow passed all six citation checks in 57.87 seconds. See the [CPU settings overlay](../releases/rhai-cpu-example.yaml) and serving audit for exact configuration and additional run results. This is standalone model/API integration qualification, not an OpenShift AI operator-managed deployment test or vendor certification. The 64-core/96-GiB model deployment is an observed configuration, not a customer sizing recommendation. Customer entitlements, supported host lifecycle and independent installation remain recipient checks.

The built linux/amd64 agent repeated the final workflow under UID 10001:0 in 51.77 seconds, with complete citations. R2 technical client qualification is complete for this narrow profile; receiving maintainers still review the evidence. Entitlement, host lifecycle, independent installation and product-expert recommendation review are not inferred from these runs.
