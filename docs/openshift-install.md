# Optional OpenShift deployment

This is an optional deployment path, not the primary local release gate. Historical runtime qualifications are retained as evidence, not requirements for using the local application. Commands below assume the repository root.

## Requirements

See the [product compatibility review](product-compatibility.md) and [security review](security-review.md) before choosing a deployment stack.

### Hardware requirements

The current amd64 candidate uses UBI 10: qualify an x86-64-v3-capable target and its supported container host before deployment. See the compatibility review.

Application requests: **250m CPU / 448 MiB memory** across three pods. Limits: **1.2 CPU / 896 MiB memory**. No GPU or persistent volume is requested by this application. These are manifest allocations, not measured capacity guarantees.

Model serving is **external** and excluded from these totals. Use an authorized open-weight model served through Red Hat OpenShift AI or Red Hat AI Inference Server. Model size, hardware requirements and supported runtime must be qualified independently. The chart does not install an operator or deploy a model.

See [model and hardware configuration](model-configuration.md) to use a larger model, a local Mac model server, or different output/time budgets.

### Software requirements

- Python 3.12 for development; Helm 3 (local rendering tested with the installed Helm CLI).
- An authenticated `oc` CLI and an existing OpenShift namespace with Route support.
- An OpenAI-compatible chat endpoint, authorized model name, and existing API-key Secret.
- Podman for the documented image build; a registry accessible by the cluster.

**Tested application platform: OpenShift 4.18.16 (amd64).** The rc.3 CPU-labeled endpoint `qwen25-3b-cpu` passed two workflows, including the external route, with the [documented model settings](../releases/cpu-model-example.yaml). Earlier rc.2 validation used `granite-3-2-8b-instruct`. The 8B CPU configuration remains unqualified. The 3B endpoint was subsequently identified as custom OpenVINO on UBI, not packaged Red Hat AI Inference. See the [serving audit](product-compatibility.md) for separate Red Hat runtime qualification; these observations do not certify an OpenShift AI stack. See [workflow evidence and timing](ai-workflow.md).

### Required user permissions

Namespace-scoped permissions to install, inspect, upgrade and remove Deployments, Services, ConfigMaps and Routes, plus Helm release-record Secrets. The model Secret must already exist. Helm readiness also needs pod/ReplicaSet observation. See the [explicit preflight permission list](recipient-install.md). No cluster-admin role or cluster-scoped resources are requested. Configure registry pull access separately if using private images.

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

Use the [read-only recipient preflight](recipient-install.md) to check the required namespace permissions and existing Secret names. Passing it does not establish image access, model reachability or a successful install.

Have your administrator provision a namespace-local Secret with an `api-key` field for the model endpoint. Do not place the key in Helm values or commit it. Helm references this Secret and leaves it intact during uninstall.

### Installation

The published UBI 10 rc.6 images are pinned in `releases/0.1.0-rc.6-images.yaml`. They contain discovery v1, not the local launcher, v2 questions/export or later UI fixes. Build current source if those features are needed in a container. The updated agent supports the [Red Hat AI CPU profile](../releases/rhai-cpu-example.yaml); rc.3 predates that option. The image-lock file supplies `images.*` only; the CPU overlay supplies client settings only. They are separate inputs. To use the historical rc.6 artifacts, replace the three image `--set-string` options below with `-f releases/0.1.0-rc.6-images.yaml`. If intentionally using the recorded CPU settings too, add `-f releases/rhai-cpu-example.yaml` and omit conflicting model-token/deadline/legacy overrides. Keep your endpoint, model name and existing Secret explicit. The CPU overlay alone does not select any images. rc.6 passed local non-root container checks and scans; its source passed the one-call live CPU/MCP workflow. Earlier OpenShift deployment evidence applies to earlier releases; independent rc.6 OpenShift installation remains pending. This does not certify the external serving runtime or other model choices. Historical rc.1 images have unresolved vulnerabilities and should not be used for new deployments. Quay repositories are private: configure an authorized pull Secret through `imagePullSecrets`, or build into your own registry using `scripts/build-images.sh`.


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

Set endpoint, model name and Secret name to your approved configuration. Endpoint may include `/v1`. Use registry digests for repeatable deployments. Set the deadline for your model; the values below are compact defaults. `model.maxOutputTokens` affects experimental drafting only, not the production 512-token extraction allowance. Older compatible servers may require `MODEL_LEGACY_MAX_TOKENS=true` so they honor the requested output allowance; see the [configuration guide](model-configuration.md).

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

For the historical rc.3 CPU example (not a required model), the tested endpoint exposed `qwen25-3b-cpu` with `MODEL_TIMEOUT_SECONDS=180` and `MODEL_LEGACY_MAX_TOKENS=true`. The model identifier is provider-specific. Larger models and Mac-hosted compatible APIs are configurable alternatives that require their own validation.

### Validating the deployment

```bash
oc get pods -n "$PROJECT" -l app.kubernetes.io/instance=advisor
export APP_URL="https://$(oc get route advisor -n "$PROJECT" -o jsonpath='{.spec.host}')"
curl --fail --max-time 300 "$APP_URL/api/v1/advise" \
  -H 'Content-Type: application/json' \
  -d '{"query":"A fictional retailer needs an inventory assistant using approved records with privacy controls.","industry":"retail"}' \
  -o /tmp/advisor-proof.json
```

Open `$APP_URL`, inspect **Why this pattern?**, tool arguments/results, source references and the requirement-extraction inference record and deterministic evidence check. Follow the [guided journey](learner-guide.md) for completion checks. Readiness alone does not prove model access.

### Delete

```bash
helm uninstall advisor --namespace "$PROJECT"
oc get deployment,service,route,configmap -n "$PROJECT" \
  -l app.kubernetes.io/instance=advisor
```

No application resources with that label should remain. The existing namespace, model endpoint and Secret remain owned by you. Do not delete shared resources.

