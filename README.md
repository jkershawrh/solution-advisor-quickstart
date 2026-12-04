# Plan a retail inventory assistant with AI

Turn a retail AI idea into an architecture brief, evidence, and open questions with this quickstart on Red Hat OpenShift.

## Table of contents

- [Detailed description](#detailed-description)
- [Requirements](#requirements)
- [Deploy](#deploy)
- [Guided journey](docs/learner-guide.md)
- [Customize approved evidence](docs/customization.md)
- [Audience examples](docs/audience-guidance.md)
- [Recommendation review](docs/recommendation-review.md)
- [Recipient preflight](docs/recipient-install.md)
- [Reviewer handoff](docs/reviewer-checklist.md)
- [References](#references)
- [Tags](#tags)

## Detailed description

A retail operations team wants store staff to understand inventory recommendations before a planner approves stock orders. Before investing in that assistant, the team and its solution architect need to agree on the information it will use, privacy requirements, and unanswered questions. A short project brief often leaves those decisions scattered or unstated.

This quickstart helps the architect turn that fictional request into a reviewable starting point: an illustrative architecture brief, supporting product references, and gaps to discuss with the business sponsor. The learner checks what the AI understood, inspects the evidence behind its proposal, and changes the brief's emphasis to see how the answer responds. The deliverable is a clearer architecture discussion; reductions in planning effort or cost have not been measured.

The application assists with planning the inventory assistant; it does not connect to store inventory, place orders, size a deployment, or approve a design. Red Hat OpenShift hosts the application, and an external model drafts the answer using supplied references. Intel Xeon appears as a candidate processor family, subject to workload and product qualification. The Red Hat + Intel catalogs are the reference content, while requirements extraction, evidence retrieval and drafting form the reusable workflow. Document customization does not constitute automatic ingestion or a validated replacement partner solution. Start with the [guided journey](docs/learner-guide.md); retain expert review of any generated recommendation.

### Architecture diagrams

![Workload request flows through the UI and fixed agent workflow to three read-only catalog tools and an external model endpoint, returning a draft and evidence](docs/images/architecture.svg)

**Work in progress:** available for community review; submitted as an [organization fork](https://github.com/rh-ai-quickstart/solution-advisor-quickstart) in [review issue #85](https://github.com/rh-ai-quickstart/ai-quickstart-contrib/issues/85); not yet accepted into its catalog or certified. See the [reviewer checklist](docs/reviewer-checklist.md) for evidence and remaining decisions. This is a self-deployed GitHub QuickStart, with no maintained demo endpoint.

Two model calls extract requirements and draft the brief. Three tool types supply hardware-family references, relevant platform capabilities, and an illustrative industry pattern. Platform lookup may call the tool multiple times for different capability areas. The workflow selects tools explicitly; this is not autonomous tool planning.

## Requirements

See the [product compatibility review](docs/product-compatibility.md) and [security review](docs/security-review.md) before choosing a deployment stack.

### Hardware requirements

The current amd64 candidate uses UBI 10: qualify an x86-64-v3-capable target and its supported container host before deployment. See the compatibility review.

Application requests: **250m CPU / 448 MiB memory** across three pods. Limits: **1.2 CPU / 896 MiB memory**. No GPU or persistent volume is requested by this application. These are manifest allocations, not measured capacity guarantees.

Model serving is **external** and excluded from these totals. Use an authorized open-weight model served through Red Hat OpenShift AI or Red Hat AI Inference Server. Model size, hardware requirements and supported runtime must be qualified independently. The chart does not install an operator or deploy a model.

See [model and hardware configuration](docs/model-configuration.md) to use a larger model, a local Mac model server, or different output/time budgets.

### Software requirements

- Python 3.12 for development; Helm 3 (local rendering tested with the installed Helm CLI).
- An authenticated `oc` CLI and an existing OpenShift namespace with Route support.
- An OpenAI-compatible chat endpoint, authorized model name, and existing API-key Secret.
- Podman for the documented image build; a registry accessible by the cluster.

**Tested application platform: OpenShift 4.18.16 (amd64).** The rc.3 CPU-labeled endpoint `qwen25-3b-cpu` passed two workflows, including the external route, with the [documented model settings](releases/cpu-model-example.yaml). Earlier rc.2 validation used `granite-3-2-8b-instruct`. The 8B CPU configuration remains unqualified. The 3B endpoint was subsequently identified as custom OpenVINO on UBI, not packaged Red Hat AI Inference. See the [serving audit](docs/product-compatibility.md) for separate Red Hat runtime qualification; these observations do not certify an OpenShift AI stack. See [workflow evidence and timing](docs/ai-workflow.md).

### Required user permissions

Namespace-scoped permissions to install, inspect, upgrade and remove Deployments, Services, ConfigMaps and Routes, plus Helm release-record Secrets. The model Secret must already exist. Helm readiness also needs pod/ReplicaSet observation. See the [explicit preflight permission list](docs/recipient-install.md). No cluster-admin role or cluster-scoped resources are requested. Configure registry pull access separately if using private images.

## Deploy

### Prerequisites

Clone the current development repository:

```bash
git clone https://github.com/rh-ai-quickstart/solution-advisor-quickstart.git
cd solution-advisor-quickstart
python3.12 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
make test
make chart-check
```

Set `PROJECT` to your existing namespace. Confirm permissions:

```bash
export PROJECT=solution-advisor
oc project "$PROJECT"
oc auth can-i create deployments.apps -n "$PROJECT"
oc auth can-i create routes.route.openshift.io -n "$PROJECT"
```

Use the [read-only recipient preflight](docs/recipient-install.md) to check the required namespace permissions and existing Secret names. Passing it does not establish image access, model reachability or a successful install.

Have your administrator provision a namespace-local Secret with an `api-key` field for the model endpoint. Do not place the key in Helm values or commit it. Helm references this Secret and leaves it intact during uninstall.

### Installation

The current UBI 10 candidate images are pinned in `releases/0.1.0-rc.6-images.yaml`. The updated agent supports the [Red Hat AI CPU profile](releases/rhai-cpu-example.yaml); rc.3 predates that option. Add that values file to Helm instead of image overrides only when qualifying this candidate on a compatible host. rc.6 passed local non-root container checks and scans; its source passed the one-call live CPU/MCP workflow. Earlier OpenShift deployment evidence applies to earlier releases; independent rc.6 OpenShift installation remains pending. This does not certify the external serving runtime or other model choices. Historical rc.1 images have unresolved vulnerabilities and should not be used for new deployments. Quay repositories are private: configure an authorized pull Secret through `imagePullSecrets`, or build into your own registry using `scripts/build-images.sh`.


Build and push the three images to a registry you control. For an x86 OpenShift target:

```bash
export IMAGE_PREFIX=quay.io/YOUR_ORGANIZATION/solution-advisor
export IMAGE_TAG="$(git rev-parse --short HEAD)"
for component in agent tools ui; do
  podman build --platform linux/amd64 \
    -t "$IMAGE_PREFIX-$component:$IMAGE_TAG" \
    -f "services/solution-$component/Containerfile" "services/solution-$component"
  podman push "$IMAGE_PREFIX-$component:$IMAGE_TAG"
done
```

Set endpoint, model name and Secret name to your approved configuration. Endpoint may include `/v1`. Use registry digests for repeatable deployments. Set the output allowance and deadline for your model; the values below are compact defaults. Older compatible servers may require `MODEL_LEGACY_MAX_TOKENS=true` so they honor the requested output allowance; see the [configuration guide](docs/model-configuration.md).

```bash
export MODEL_ENDPOINT=https://YOUR_ENDPOINT/v1
export MODEL_NAME=YOUR_AUTHORIZED_MODEL
export MODEL_SECRET=YOUR_EXISTING_SECRET
export MODEL_MAX_OUTPUT_TOKENS=768
export MODEL_TIMEOUT_SECONDS=60
export MODEL_LEGACY_MAX_TOKENS=false
helm upgrade --install advisor ./chart --namespace "$PROJECT" \
  --set-string model.endpoint="$MODEL_ENDPOINT" \
  --set-string model.name="$MODEL_NAME" \
  --set-string model.existingSecret="$MODEL_SECRET" \
  --set model.maxOutputTokens="$MODEL_MAX_OUTPUT_TOKENS" \
  --set model.timeoutSeconds="$MODEL_TIMEOUT_SECONDS" \
  --set model.legacyMaxTokens="$MODEL_LEGACY_MAX_TOKENS" \
  --set-string images.agent="$IMAGE_PREFIX-agent:$IMAGE_TAG" \
  --set-string images.tools="$IMAGE_PREFIX-tools:$IMAGE_TAG" \
  --set-string images.ui="$IMAGE_PREFIX-ui:$IMAGE_TAG" \
  --wait --timeout 5m
```

For the tested CPU example, use an endpoint exposing `qwen25-3b-cpu`, `MODEL_TIMEOUT_SECONDS=180`, and `MODEL_LEGACY_MAX_TOKENS=true`. The model identifier is provider-specific. Larger models and Mac-hosted compatible APIs are configurable alternatives that require their own validation.

### Validating the deployment

```bash
oc get pods -n "$PROJECT" -l app.kubernetes.io/instance=advisor
export APP_URL="https://$(oc get route advisor -n "$PROJECT" -o jsonpath='{.spec.host}')"
curl --fail --max-time 300 "$APP_URL/api/v1/advise" \
  -H 'Content-Type: application/json' \
  -d '{"query":"A fictional retailer needs an inventory assistant using approved records with privacy controls.","industry":"retail"}' \
  -o /tmp/advisor-proof.json
```

Open `$APP_URL`, inspect **Why this pattern?**, tool arguments/results, source references and the requirement-extraction inference record and deterministic evidence check. Follow the [guided journey](docs/learner-guide.md) for completion checks. Readiness alone does not prove model access.

### Delete

```bash
helm uninstall advisor --namespace "$PROJECT"
oc get deployment,service,route,configmap -n "$PROJECT" \
  -l app.kubernetes.io/instance=advisor
```

No application resources with that label should remain. The existing namespace, model endpoint and Secret remain owned by you. Do not delete shared resources.

## Repository structure

- `services/`: agent, tools and browser UI.
- `chart/`: namespace-scoped application deployment.
- `docs/learner-guide.md`: inspect, customize, prove and clean up.
- `docs/catalog-policy.md`: provenance and selection rules.
- `docs/quickstart-readiness.md`: current engineering evidence.
- `docs/reviewer-checklist.md`: handoff decisions, owners and acceptance evidence.
- `docs/quickstart-alignment.md`: upstream requirements and business-first review.
- `.github/workflows/test.yaml`: Python 3.12 tests and Helm lint.

## References

- [AI QuickStart contribution requirements](https://github.com/rh-ai-quickstart/ai-quickstart-contrib/blob/main/CONTRIBUTING.md)
- [AI QuickStart template](https://github.com/rh-ai-quickstart/ai-quickstart-template)
- [OpenShift AI documentation](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed)
- [Intel Xeon 6 family](https://www.intel.com/content/www/us/en/products/details/processors/xeon/6.html)

Product overview links establish reference context, not validation of a particular design. See catalog policy for the evidence boundaries.

## Maintenance

Development owner: `jkershawrh`. The [reviewer checklist](docs/reviewer-checklist.md) proposes the ongoing maintenance plan and records the owner confirmations still needed. Apache-2.0 licensing is authorized; see [provenance](docs/provenance.md) and the [disclosure review](docs/disclosure-review.md). GitHub community handoff and later redhat.com publication are separate decisions.

## Tags

- **Industry:** Retail
- **Product:** Red Hat OpenShift AI
- **Use case:** Architecture advisory, productivity
- **Partner:** Intel
- **Status:** work-in-progress

## Evidence-first discovery update

Current source uses one AI call to extract customer requirements, then reads MCP catalogs and applies explicit component/host exclusions. It returns a deterministic discovery summary rather than an unqualified architecture recommendation. All shipped patterns still need topology and product-version review. See [evidence gate](docs/evidence-gate.md). Use the rc.6 image lock for this discovery behavior; rc.5 predates it.
