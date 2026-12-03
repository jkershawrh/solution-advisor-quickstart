# Draft retail AI architectures from workload requirements

Turn a fictional retail workload into an evidence-linked architecture draft using catalog tools and an AI model on Red Hat OpenShift.

**Work in progress:** prepared for `rh-ai-quickstart`; not submitted, transferred, or certified. The UBI 10 candidate passes local tests, security scans and fresh OpenShift/live-model validation. The older UBI 9 candidate was live-tested on OpenShift 4.18.16. [UBI 10 candidate image references](releases/0.1.0-rc.3-images.yaml) are available in private Quay repositories. [Acceptance gaps](docs/quickstart-readiness.md) include product expert review and organizational acceptance.

This is a GitHub-distributed QuickStart, not a hosted service. Deploy it in your own environment. Temporary validation deployments are not a service dependency.

See the [product compatibility review](docs/product-compatibility.md) and [security review](docs/security-review.md) before choosing a deployment stack.

## Table of contents

- [Detailed description](#detailed-description)
- [Requirements](#requirements)
- [Deploy](#deploy)
- [Guided journey](docs/learner-guide.md)
- [References](#references)
- [Tags](#tags)

## Detailed description

A retail team needs to turn an inventory-assistant idea into a useful infrastructure discussion. Requirements often arrive as a short paragraph, with missing scale, security, and integration details. This application produces an illustrative draft and exposes the catalog records behind it so a solution architect can inspect assumptions before proposing a customer design.

The learner submits a fictional request, inspects extracted requirements and the selected industry pattern, then changes the prompt and compares the draft. The application uses read-only catalog tools and does not deploy the recommended architecture. Intel Xeon is a candidate CPU family in the catalog; actual inference hardware depends on the configured model endpoint and is not claimed by this application.

Read [how the AI workflow works and where time is spent](docs/ai-workflow.md). The [disclosure review](docs/disclosure-review.md) records the documentation and secret audit.

### Architecture diagrams

![Workload request flows through the UI and fixed agent workflow to three read-only catalog tools and an external model endpoint, returning a draft and evidence](docs/images/architecture.svg)

Two model calls extract requirements and draft the brief. Three tool types supply hardware-family references, relevant platform capabilities, and an illustrative industry pattern. Platform lookup may call the tool multiple times for different capability areas. The workflow selects tools explicitly; this is not autonomous tool planning.

## Requirements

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

**Tested application platform: OpenShift 4.18.16 (amd64).** Live model: `granite-3-2-8b-instruct` through an existing MaaS endpoint. The endpoint's serving runtime/version and physical hardware were not independently inspected; no model hardware or OpenShift AI version certification is claimed.

### Required user permissions

Namespace-scoped permission to create Deployments, Services, ConfigMaps, Routes and read/use the model Secret. No cluster-admin role or cluster-scoped resources are requested. Configure registry pull access separately if using private images.

## Deploy

### Prerequisites

Clone the current development repository:

```bash
git clone https://github.com/jkershawrh/solution-advisor-quickstart.git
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

Have your administrator provision a namespace-local Secret with an `api-key` field for the model endpoint. Do not place the key in Helm values or commit it. Helm references this Secret and leaves it intact during uninstall.

### Installation

The UBI 10 candidate images are pinned in `releases/0.1.0-rc.3-images.yaml`. Add that values file to Helm instead of image overrides only when qualifying this candidate on a compatible host. Local scans and OpenShift/live-model workflow tests pass for the documented configuration; this does not certify the external serving runtime or other model choices. Historical rc.1 images have unresolved vulnerabilities and should not be used for new deployments. Quay repositories are private: configure an authorized pull Secret through `imagePullSecrets`, or build into your own registry using `scripts/build-images.sh`.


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

Set endpoint, model name and Secret name to your approved configuration. Endpoint may include `/v1`. Production releases should replace image tags with registry digests.

```bash
export MODEL_ENDPOINT=https://YOUR_ENDPOINT/v1
export MODEL_NAME=YOUR_AUTHORIZED_MODEL
export MODEL_SECRET=YOUR_EXISTING_SECRET
helm upgrade --install advisor ./chart --namespace "$PROJECT" \
  --set-string model.endpoint="$MODEL_ENDPOINT" \
  --set-string model.name="$MODEL_NAME" \
  --set-string model.existingSecret="$MODEL_SECRET" \
  --set-string images.agent="$IMAGE_PREFIX-agent:$IMAGE_TAG" \
  --set-string images.tools="$IMAGE_PREFIX-tools:$IMAGE_TAG" \
  --set-string images.ui="$IMAGE_PREFIX-ui:$IMAGE_TAG" \
  --wait --timeout 5m
```

### Validating the deployment

```bash
oc get pods -n "$PROJECT" -l app.kubernetes.io/instance=advisor
export APP_URL="https://$(oc get route advisor -n "$PROJECT" -o jsonpath='{.spec.host}')"
curl --fail --max-time 300 "$APP_URL/api/v1/advise" \
  -H 'Content-Type: application/json' \
  -d '{"query":"A fictional retailer needs an inventory assistant using approved records with privacy controls.","industry":"retail"}' \
  -o /tmp/advisor-proof.json
```

Open `$APP_URL`, inspect **Why this pattern?**, tool arguments/results, source references and the two inference records. Follow the [guided journey](docs/learner-guide.md) for completion checks. Readiness alone does not prove model access.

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
- `docs/quickstart-readiness.md`: remaining admission/release gates.
- `.github/workflows/test.yaml`: Python 3.12 tests and Helm lint.

## References

- [AI QuickStart contribution requirements](https://github.com/rh-ai-quickstart/ai-quickstart-contrib/blob/main/CONTRIBUTING.md)
- [AI QuickStart template](https://github.com/rh-ai-quickstart/ai-quickstart-template)
- [OpenShift AI documentation](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed)
- [Intel Xeon 6 family](https://www.intel.com/content/www/us/en/products/details/processors/xeon/6.html)

Product overview links establish reference context, not validation of a particular design. See catalog policy for the evidence boundaries.

## Maintenance

Development owner: `jkershawrh`. Apache-2.0 licensing is authorized and immutable images are scanned. Before organizational publication, assign a backup maintainer, review residual findings and qualify product versions. See [provenance](docs/provenance.md).

## Tags

- **Industry:** Retail
- **Product:** Red Hat OpenShift AI
- **Use case:** Architecture advisory, productivity
- **Partner:** Intel
- **Status:** work-in-progress
