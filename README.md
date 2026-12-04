# Plan a retail inventory assistant with AI

Turn a business request into clearer discovery questions and inspect the evidence
needed for an architecture discussion. Run locally with your chosen model endpoint;
Red Hat + Intel product references provide the example content.

## What this QuickStart does

A retailer wants staff to understand inventory recommendations before a planner
approves stock orders. This application helps the solution architect identify
requirements, inspect catalog references and surface unanswered decisions.
It does not connect to inventory, place orders or approve an architecture.

The current workflow uses **one AI call** to extract requirements, reads three
read-only MCP catalog tool types, then applies deterministic evidence checks.
The result is a discovery summary, not an AI-generated architecture proposal.
The UI distinguishes missing information from extracted values to confirm and
exports a local Markdown discovery brief. The selected workflow is shown as an
illustrative catalog example. Customer targets are not measurements. Unknown topology stays unresolved, and
known prohibited hosting combinations are reported with their record IDs.

```mermaid
flowchart LR
    U[Local browser] --> A[Local agent]
    A --> M[Your model endpoint: extract requirements]
    A --> C[MCP: hardware, platform, industry pattern]
    C --> G[Deterministic evidence checks]
    M --> G
    G --> D[Discovery summary and open questions]
```

## Run locally

You need Python 3.12 and a running OpenAI-compatible chat-completions endpoint.
Choose and start your own local model server; this QuickStart does not install or
download models. Model hardware requirements belong to that server, not the app.
No OpenShift, Podman, registry account, Helm or GPU is required for the local app.

```bash
git clone https://github.com/rh-ai-quickstart/solution-advisor-quickstart.git
cd solution-advisor-quickstart
python3.12 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
cp .env.example .env
```

Edit `.env`:

```dotenv
LITELLM_API_BASE=http://127.0.0.1:8000/v1
ADVISOR_MODEL=your-local-model-id
LITELLM_API_KEY=
MODEL_TIMEOUT_SECONDS=180
MODEL_THINKING_MODE=default
```

Use the exact model ID exposed by your server. Leave the key empty only when your
server allows it. `.env` is ignored by Git. Exported environment variables override
file values; the file supports literal `KEY=value` lines, not shell commands or
variable expansion. Credentials stay on the agent, not in browser JavaScript.

```bash
.venv/bin/python scripts/run-local.py
```

Open **http://127.0.0.1:8080**. The launcher starts the UI, agent and MCP catalog
on loopback only. Submit the retail example and follow the
[guided journey](docs/learner-guide.md). Ctrl+C stops those application processes;
your model server, files and any unrelated processes remain untouched.

If a port is busy, choose three available ports:

```bash
.venv/bin/python scripts/run-local.py --port 18080 --agent-port 18082 --tools-port 18095
```

A running UI does not prove model access. An unavailable or incompatible model
produces an error rather than fabricated results. The extraction call needs a
complete JSON answer; increase the deadline or use compatible model settings if
it fails. See [model configuration](docs/model-configuration.md). No model or
serving-product certification is implied. Claude Code and Codex can help edit the
project; they are not drop-in model URLs for this application.

## Validate your local workflow

```bash
make test
.venv/bin/python scripts/validate-live.py \
  --url http://127.0.0.1:8080 --output /tmp/advisor-local-proof.json
```

The live check verifies one inference call, real MCP participation and a discovery
summary. It is not a model-quality benchmark. Check extracted requirements against
your original request, especially negation. The automated local integration test
uses a synthetic model response to test transport and cleanup; it does not certify
any inference service or model.

Primary completion criteria: local startup, a successful request to your selected
endpoint, evidence visibility, honest unknowns, configurable settings and clean
shutdown. Other model services and independent OpenShift installation are optional
follow-on work, not blockers for the local QuickStart.

## Customize and understand the limits

- [Approved catalog customization](docs/customization.md): curate evidence; no automatic document ingestion.
- [Evidence gate](docs/evidence-gate.md): known exclusions, unresolved topology and remaining recommendation work.
- [Audience guidance](docs/audience-guidance.md): architect and technical-seller use cases.
- [Recommendation review](docs/recommendation-review.md): retained adverse model samples and research harness.

The shipped architecture patterns still need scoped product review. Local operation
does not resolve that limitation. Free-form recommendation generation remains
experimental and outside the production path.

## Optional deployment and handoff

[OpenShift instructions](docs/openshift-install.md), [recipient preflight](docs/recipient-install.md)
and [product compatibility history](docs/product-compatibility.md) remain available.
Published amd64 [rc.6 images](releases/0.1.0-rc.6-images.yaml) predate the Python
local launcher; use this repository source for the local path.

**Work in progress:** [review issue #85](https://github.com/rh-ai-quickstart/ai-quickstart-contrib/issues/85).
This is a self-run GitHub QuickStart, not a maintained hosted service or a certified
model stack. See the [reviewer checklist](docs/reviewer-checklist.md).

## Repository structure

- `services/`: agent, MCP catalogs and browser UI.
- `scripts/run-local.py`, `scripts/local_ui.py`: local startup, proxy and cleanup.
- `chart/`, `releases/`: optional OpenShift deployment and historical image locks.
- `docs/`: learner journey, customization, review and validation evidence.

## License

Apache-2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
