# Choose your own model and serving hardware

The QuickStart is a client of an OpenAI-compatible chat API. Choose the server and model independently of the advisor application. The compact defaults help the tested CPU workload; they do not restrict deployment to CPUs or small models.

| Helm value | Local agent environment | Default | Purpose |
|---|---|---|---|
| `model.endpoint` | `LITELLM_API_BASE` | Required | Reachable model API base URL, optionally ending in `/v1` |
| `model.name` | `ADVISOR_MODEL` | Required | Exact model identifier exposed by that server |
| `model.maxOutputTokens` | `BRIEF_MAX_TOKENS` | 768 | Draft output allowance, 128–32,768 tokens |
| `model.legacyMaxTokens` | `MODEL_LEGACY_MAX_TOKENS` | false | Also send `max_tokens` for older compatible servers that ignore `max_completion_tokens` |
| `model.thinkingMode` | `MODEL_THINKING_MODE` | default | `default` sends no override; `disabled`/`enabled` set `chat_template_kwargs.enable_thinking` only for compatible model servers |
| `model.timeoutSeconds` | `MODEL_TIMEOUT_SECONDS` | 60 | Wall-clock deadline per model call, 1–600 seconds |
| `model.existingSecret` | `LITELLM_API_KEY` | Required Secret for Helm | Credentials remain server-side; never put a key in Helm values or Git |

Enable `legacyMaxTokens` only when the provider requires the older parameter. Verify actual returned token counts and complete answers; some servers report `stop` even when a server-side cap cuts an answer short.

The production requirements call reserves 512 output tokens and uses the chosen model and deadline. Drafting is experimental only; `BRIEF_MAX_TOKENS` does not affect production extraction. The Helm chart automatically aligns the OpenShift route and nginx wait limits with the model deadline. The application makes no automatic retry after a failed model call.

## Larger model example

```yaml
# model-values.yaml — illustrative values, not a qualified hardware profile
model:
  endpoint: https://YOUR_MODEL_SERVER/v1
  name: YOUR_SERVED_MODEL_ID
  existingSecret: YOUR_EXISTING_SECRET
  maxOutputTokens: 4096
  timeoutSeconds: 180
```

Apply these values with the [optional OpenShift guide](openshift-install.md) Helm command or update your existing release:

```bash
helm upgrade advisor ./chart -n "$PROJECT" --reuse-values -f model-values.yaml --wait
```

Changing the output allowance does not make the concise default prompt request a long answer. Customize the advisor prompt/content separately if the task needs more depth, and rerun quality checks.

## Mac or other local serving

A Mac can host a suitable model server exposing the same API contract. Local Python development of the agent can use an endpoint on that Mac. The distributed application images are currently `linux/amd64` UBI 10 images; native Apple Silicon container images have not been qualified by this QuickStart.

For an agent on OpenShift, `localhost` refers to its pod, not your Mac. Use an authenticated endpoint reachable from the cluster, or run the agent and model together locally. Do not expose an unauthenticated model server to the public internet. A local server without authentication may use a non-secret placeholder only when the local server's API requires it; cluster deployment should use an authenticated service.

More memory or faster hardware can permit a larger model or improve latency, but **the model/server configuration determines the context window**. Input tokens plus reserved output must fit that window. Increasing this application's limit does not change the model server. Long prompts, custom catalog records or a different model need fresh qualification.

## Validate your choice

Run the same fictional workload, inspect extracted requirements, the discovery summary and citation coverage, and review factual suitability. Token usage is reported when supplied by the endpoint; missing usage is not zero. For a deliberately longer deadline, pass an adequate whole-request limit to the validator:

```bash
.venv/bin/python scripts/validate-live.py --url "$APP_URL" --timeout 600 --output /tmp/advisor-proof.json
```

A CPU/GPU label is not proof of physical hardware. Record the serving configuration separately before making hardware-performance claims.

## Qwen thinking mode

For a compatible Qwen3 template on vLLM, `model.thinkingMode: disabled` requests direct answers for the extraction and drafting calls. It does not disable citation checks or change server-wide settings. Keep `default` for other providers unless their API explicitly supports this extension. A model can spend its completion allowance on reasoning before emitting the required JSON; increasing the draft limit does not increase the separate 512-token extraction allowance. Revalidate extraction whenever changing models or this setting; test experimental drafting separately if using it.

The option requires an agent image built from the source that introduces it; rc.3 images predate it. Do not apply a new Helm setting to an old agent image and assume it is effective.

Use [rhai-cpu-example.yaml](../releases/rhai-cpu-example.yaml) for the tested Qwen3 settings, supplying your own endpoint, served model name, Secret and current agent image. See [compatibility evidence](product-compatibility.md); the application chart does not provision the external model.
