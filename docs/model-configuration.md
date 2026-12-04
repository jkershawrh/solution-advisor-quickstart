# Configure your local model endpoint

The application is a client of an OpenAI-compatible chat-completions API. Choose
and start your model server independently; the local launcher does not download,
install or manage models. No additional serving-product qualification is required
for this local QuickStart. Test your chosen endpoint with the fictional example.

## Production settings

Set these in `.env` or export them before starting `scripts/run-local.py`.
Exported values take precedence. Restart the launcher after changes.

| Variable | Default / behavior |
|---|---|
| `LITELLM_API_BASE` | Required API base; `/v1` is appended if absent |
| `ADVISOR_MODEL` | Required exact served model ID |
| `LITELLM_API_KEY` | Optional if the server permits unauthenticated local requests; otherwise use its authorized key |
| `MODEL_TIMEOUT_SECONDS` | 60; per-call wall-clock deadline, 1–600 seconds |
| `MODEL_LEGACY_MAX_TOKENS` | false; enable only for servers requiring the older token parameter |
| `MODEL_THINKING_MODE` | `default` sends no extension; `enabled`/`disabled` send `chat_template_kwargs.enable_thinking` to compatible servers |

```dotenv
LITELLM_API_BASE=http://127.0.0.1:8000/v1
ADVISOR_MODEL=your-local-model-id
LITELLM_API_KEY=
MODEL_TIMEOUT_SECONDS=180
MODEL_THINKING_MODE=default
```

The production workflow makes **one extraction call**, with a 512-token output
allowance and no automatic retries. The model must return complete JSON requirements.
Reasoning-only, empty, truncated, filtered or malformed output fails rather than
being replaced with fabricated data. A server may report `stop` on incomplete output;
validity is also checked by the application.

The model/server controls its context window. Input plus reserved output must fit.
Increasing the application timeout permits waiting longer; it does not increase
context or accelerate inference. Neither `BRIEF_MAX_TOKENS` nor the optional advisor
prompt changes the extraction allowance. Larger models/hardware are configurable,
not automatically better at preserving intent. Confirm negation and qualifications
against the original request.

## Local machines and API boundaries

Native Python can use a model on the same Mac or another reachable machine. The
published container images are linux/amd64; they are not a prerequisite for local
Python use. The application's localhost launcher is not a public server. Keep
credentials in ignored local configuration, never browser JavaScript or Git.

Claude Code and Codex are coding assistants, not interchangeable API base URLs.
There is no direct Claude API adapter or packaged assistant skill in this repo.
A compatible gateway would need its own user-managed configuration.

Use `scripts/validate-live.py` against the running app, not directly against the
model server. With a longer model deadline, give the whole-request check enough time:

```bash
.venv/bin/python scripts/validate-live.py --url http://127.0.0.1:8080 \
  --timeout 650 --output /tmp/advisor-proof.json
```

This checks workflow participation and discovery output, not model accuracy,
hardware performance or product certification. Token usage is included when the
provider supplies it; missing usage is not zero.

## Experimental drafting settings

`BRIEF_MAX_TOKENS` defaults to 768 (accepted range 128–32,768), and `PROMPT_PATH`
can provide an advisor prompt to `experimental_generate_brief`. Neither changes
the production deterministic summary. The old 180-word instruction is not an
application-wide word-count rule. Use the [research harness](recommendation-review.md)
only if intentionally studying that separate two-call path.

## Optional OpenShift mapping

For the [optional chart](openshift-install.md), `model.endpoint`, `model.name`,
`model.timeoutSeconds`, `model.legacyMaxTokens` and `model.thinkingMode` map to the
corresponding environment settings. `model.existingSecret` supplies credentials;
`model.maxOutputTokens` is experimental drafting only. The chart does not deploy
a model. Inside a pod, localhost refers to that pod, not your laptop.

The [historical Red Hat CPU overlay](../releases/rhai-cpu-example.yaml) records a
specific compatible Qwen3 setting, including disabled thinking. Keep `default`
for other templates unless the server documents this extension. Previous runtime
observations are in [compatibility history](product-compatibility.md), not a new
requirement to run that stack locally.
