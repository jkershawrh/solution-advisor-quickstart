# Optional OpenShift recipient readiness

For local use, follow the [README](../README.md); no namespace, image registry or
`oc` preflight is needed. This guide applies only when choosing the optional
[OpenShift deployment](openshift-install.md).

Run the read-only preflight using Python 3 and an installed `oc` already configured
for the intended cluster and identity. It does not log in, export authentication,
print kubeconfig, create a namespace, install the chart, or issue model requests.

```sh
python3 scripts/preflight.py --namespace recipient-demo --model-secret advisor-model
# Include each pre-existing registry Secret referenced by imagePullSecrets:
python3 scripts/preflight.py --namespace recipient-demo --model-secret advisor-model \
  --pull-secret registry-one --pull-secret registry-two
```

Use the same namespace as Helm, the `model.existingSecret` value as `--model-secret`,
and each `imagePullSecrets[].name` as a repeated `--pull-secret`. Add `--no-route`
only when installing with `route.enabled=false`; Route checks are enabled by default.
Configuration comes from these CLI arguments, not an environment file.

The check is based on `chart/templates/application.yaml`. Its permission profile
covers Helm install, upgrade, rollback/uninstall and readiness observation using
Helm's default Secret release-storage driver:

| Resource | Explicit `oc auth can-i` verbs | Purpose |
| --- | --- | --- |
| deployments.apps, services, configmaps | get, create, patch, delete | Chart objects and their lifecycle |
| routes.route.openshift.io | get, create, patch, delete | Optional chart Route |
| secrets | get, list, create, update, delete | Helm release records |
| pods | get, list | Helm readiness observation |
| replicasets.apps | get, list | Deployment readiness observation |

Permission checks ask whether mutations would be authorized; they never perform
those mutations. The only commands executed are `oc auth can-i` and `oc get`.
Namespace existence and named model/pull Secret existence use
`oc get ... --ignore-not-found -o name`. Secret data, keys, types, annotations,
and values are never selected, decoded, inspected, or printed. Note that `oc get`
uses the normal Kubernetes Secret GET API: name-only output is not a guarantee
that the API response transported only metadata. No Secret listing is performed.
Raw stdout/stderr from `oc` is never forwarded, including on errors.

Exit status **0** means every configured check passed; **1** means at least one
check was denied, absent, or could not be completed; **2** indicates invalid CLI
arguments. `DENIED` means an explicit authorization refusal; `ABSENT` means a
successful lookup found nothing; `ERROR` includes access failures, missing `oc`,
timeouts and unexpected responses. Each command has bounded timeouts. Checks
continue after failures so the report can show multiple issues. Namespace GET
may itself be forbidden even when namespace-local permissions are available;
that produces an error, not a claim that the namespace is absent.

A pass is limited evidence of namespace readiness. It **does not prove registry
or model reachability, valid credentials, or an independent successful install**.
It does not validate the model Secret's configured key (`model.secretKey`), pull
Secret contents, image availability, quotas, admission/SCC policies, scheduling,
network policy, TLS, endpoint compatibility, or workload health. Permissions may
change and admission may still reject objects. No actual model request, auth
export, or installation is part of this check. Use the repository installation
instructions separately after resolving reported prerequisites.

Run the isolated mocked tests without a cluster:

```sh
python3 -m pytest -q -p no:cacheprovider services/solution-agent/tests/test_recipient_preflight.py
```

## Independent install evidence to return

Use your own authorized registry and model endpoint; no contributor cluster address
or account is required. Follow the optional OpenShift build/install instructions and retain the
source commit, exact three image digests and selected model/runtime configuration.
After installation, run `scripts/validate-live.py`, complete the learner's request/requirements
comparison, and inspect the discovery summary and evidence in the UI. Exercise missing industry
and dependency failure only in your isolated test release. Run the documented Helm
uninstall and verify that owned resources are gone while existing Secrets and shared
model services remain intact.

Return a sanitized record with: reviewer/date, source revision, build or pull result,
image digests, OpenShift/runtime versions, namespace-scoped identity scope, workload
and citation results, manual extraction/discovery/UI observations, failed steps and cleanup
result. Omit credentials, infrastructure addresses and customer data. This record is
evidence for the optional historical R5/R7 deployment checks; it is not required
for local discovery use. A preflight pass alone is not an independent installation.
