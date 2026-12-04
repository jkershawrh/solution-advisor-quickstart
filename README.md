# Red Hat x Intel Solution Architect Advisor

Turn customer requirements into an evidence-backed discovery brief for Red Hat and
Intel solutions. Built for solution architects, specialists and technical sellers,
the advisor runs locally with your chosen model endpoint.

Retail is the guided example—not the product identity. The included catalog also
provides manufacturing, financial services, healthcare and telecommunications examples.

## Contents

- [Who this is for](#who-this-is-for)
- [What it does](#what-this-quickstart-does)
- [Run locally](#run-locally)
- [Try your first request](#try-your-first-request)
- [Understand the results](#understand-the-results)
- [Configure your model](#configure-your-model)
- [Customize your content](#customize-your-content)
- [Use Claude Code or Codex](#use-claude-code-or-codex)
- [Troubleshooting](#troubleshooting)
- [Validate](#validate-your-local-workflow)
- [Optional deployment](#optional-deployment-and-handoff)

## Who this is for

| Audience | Use the output to |
|---|---|
| Solution architect | Frame the workflow, data boundaries, integration questions and unresolved topology |
| Specialist architect | Identify product-version, model, hardware and workload questions to investigate |
| Technical seller | Prepare discovery with the customer: desired outcome, users, budget and success measures |

SA, SSA and SAA titles vary by organization; choose the activity rather than a title.
These are ways to use the same application, **not selectable runtime personas**.
Red Hat + Intel is the reference content. The workflow can inform other engagements,
but additional vendors are not a built-in catalog switch.

## What this QuickStart does

The advisor helps teams prepare discovery conversations about Red Hat and Intel
solutions across the included industries. For the guided example, a retailer wants
staff to understand inventory recommendations before a planner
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

## Try your first request

With the launcher running, open `http://127.0.0.1:8080`, choose **Retail**, and submit:

> A regional retailer needs a retail inventory assistant using approved records.
> Store staff need explanations and a planner approves stock orders. There must be
> no cloud storage. The response target is 10ms but batch OK. We have not agreed a budget.

The extraction depends on your model, so exact wording may vary. Check the original
request against **Confirm what we understood**, especially “no cloud storage” and
“10ms but batch OK.” The application must not describe that target as a measured result.

Choose **Download discovery brief** for a local Markdown handoff. It includes the
original request, illustrative workflow, questions, catalog/policy versions and
unresolved decisions. Conversation history is in the current browser page only;
refreshing loses it. Download anything you want to keep. The model server may have
its own logging policy; local application operation does not control that policy.

You can also call the API while the launcher runs:

```bash
curl --fail-with-body http://127.0.0.1:8080/api/v1/advise \
  -H 'Content-Type: application/json' \
  -d '{"query":"A retailer needs a retail inventory assistant with privacy controls.","industry":"retail"}'
```

### Other included industries

| Industry selection | API value | Example discovery request |
|---|---|---|
| Retail | `retail` | Help store teams understand inventory recommendations |
| Manufacturing | `manufacturing` | Help maintenance planners review approved maintenance records |
| Financial services | `financial_services` | Help analysts summarize transaction investigation evidence |
| Healthcare | `healthcare` | Help authorized staff review clinical document summaries |
| Telecommunications | `telco` | Help NOC teams explain incidents from read-only observations |

These select illustrative patterns; they do not connect to industry systems or
perform those business tasks. Use fictional inputs. Select an industry explicitly
when the request is ambiguous. **Scale context** is optional small/medium/large
context, not a node count or capacity calculation.

## Understand the results

| UI section | What it means |
|---|---|
| Illustrative catalog workflow | Name and flow copied from the selected teaching pattern; not a generated or validated design |
| Questions still to answer | Fields the extractor did not supply |
| Confirm what we understood | Extracted customer text to confirm, not verified requirements or achieved capabilities |
| Decision boundary | Known hosting conflicts, unresolved topology and follow-up questions |
| Evidence checks | Structured checks, record IDs, unverified requirements and empty measurements |
| Why this pattern? | Explicit industry selection or an unambiguous keyword match; not AI suitability scoring |
| Citation coverage | Expected record IDs are present; this does not prove factual correctness |
| Tool Calls | Actual read-only MCP arguments and returned catalog records |
| Inference Log | The chosen model and measured extraction-call latency; not a benchmark or proof of hardware |

**What AI does:** one call extracts requirements into JSON. Exact-text filtering
removes inferred values not found in the request, but cannot prove meaning or intent.
**What code does:** selects catalog tools, matches explicit hosting exclusions and
renders discovery questions. No second model judges or writes the production summary.

The gate checks component/host pairs. OpenShift AI Self-Managed **hosted on**
MicroShift matches an exclusion; a separate edge application on MicroShift does not.
No matching exclusion means only that none of these rules matched—not that a design
is supported. Current patterns leave hosting unresolved and return `needs_review`;
a matching exclusion returns `blocked`. Neither status is an architecture approval.

There is no PDF upload, vector database, automatic web search, customer-document
RAG, inventory connection, autonomous infrastructure deployment, sizing calculator,
measured savings estimate or production recommendation engine. Retrieval shown in
a catalog workflow describes the proposed business workload, not this app's behavior.

## Configure your model

| Setting | Purpose |
|---|---|
| `LITELLM_API_BASE` | Model API base URL; `/v1` is appended when absent |
| `ADVISOR_MODEL` | Exact served model ID, not necessarily the download/repository name |
| `LITELLM_API_KEY` | Optional for a local server permitting unauthenticated calls; otherwise its authorized key |
| `MODEL_TIMEOUT_SECONDS` | Per-call deadline, 1–600 seconds; default 60 |
| `MODEL_LEGACY_MAX_TOKENS` | Default false; enable only for servers requiring the older `max_tokens` parameter |
| `MODEL_THINKING_MODE` | `default` sends no extension; `disabled`/`enabled` require a compatible chat template |
| `BRIEF_MAX_TOKENS` | Experimental drafting only; does not increase production extraction's 512-token allowance |
| `PROMPT_PATH` | Experimental drafting prompt only; does not change the deterministic production summary |

The local launcher sets MCP and agent addresses itself. Change local application
ports with its flags, not `MCP_SERVER_URL`. Use `--env-file /path/to/file` for an
alternate configuration and restart the launcher after changing settings.

A model endpoint must accept chat-completions messages and return complete text
containing the requested JSON. A reasoning-only or truncated answer can fail even
when the server returns HTTP 200. Choose a model that follows structured extraction
instructions. Larger hardware is allowed; the app does not select your model or set
its context window. There is no published local model RAM minimum or provider-wide
compatibility guarantee. Native Python avoids requiring amd64 containers on a Mac.

## Customize your content

For a local edit, start with one small, public or permission-cleared source summary:

1. Edit the relevant JSON under `services/solution-tools/data/` (table below).
2. Preserve stable IDs, sources, scope, limitations and schema-required fields.
3. Update `catalog_version` in all three JSON files and `CATALOG_VERSION` in
   `services/solution-tools/server.py`; update the explicit version test too.
4. Run `make test`. Stop and restart `scripts/run-local.py`: catalogs load at startup.
5. Submit a fictional request that selects the edited record; inspect **Tool Calls**
   and the catalog version. No container build is needed for local source changes.

| File | Content |
|---|---|
| `intel_catalog.json` | Intel Xeon 6 family references, not processor sizing |
| `openshift_catalog.json` | Red Hat capabilities and explicit excluded component/host pairs |
| `architectures.json` | One illustrative pattern per industry, workflow and structured topology |

Your documents are inputs to **manual catalog curation**, not files you upload to
this application. Source links are references; the tools do not fetch them.
Changing JSON alone cannot add a new industry, processor family or capability enum;
those require the MCP contracts, selection code, UI and tests to change together.
Changing a review-status string does not enable recommendation generation.

For a complete record example and schema checks, see [catalog customization](docs/customization.md).
For ordinary local experiments, its container/Helm release section is optional.
Keep `.env`, credentials, restricted documents and customer data out of Git.
Use ignored `reports/`, `exports/` or `artifacts/` directories for local outputs.
Reports can contain the original request and tool results; review and sanitize any
evidence before deliberately adding it under `docs/validation/`. Container contexts
also exclude common local credentials and generated artifacts.

## Use Claude Code or Codex

You can open this repository in either coding assistant to inspect code, edit
catalogs, run tests and start the local launcher. For example:

> Review the catalog contracts, update the retail teaching pattern using this
> approved public source summary, preserve source limits and hosting exclusions,
> run the tests, and explain the change. Do not add performance or support claims.

There is no packaged Claude/Codex skill or direct Claude API adapter in this repo.
A coding-assistant subscription is not an OpenAI-compatible model endpoint for the
running app. Configure a compatible local server independently. The role prompt
examples under `examples/prompts/` apply to experimental drafting only.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Python command missing | Install Python 3.12 and create the virtual environment with that interpreter |
| Missing Python module | Install `requirements-dev.txt` into the same `.venv` used by the launcher |
| Port unavailable | Choose three distinct available ports with the launcher flags; do not stop unrelated services |
| Local service exits at startup | Check `.env` syntax, valid timeout/thinking-mode values and dependency installation; the launcher suppresses child logs |
| HTTP 422 | Select one supported industry and provide a nonempty request |
| HTTP 502 or extraction failure | Confirm the model server is running, API base/model ID/key are correct, and its response contains complete JSON |
| Slow request | Check model-server load and hardware; increase the deadline within 600 seconds if appropriate |
| Truncated or reasoning-only answer | Check the server's context/output settings and supported thinking-mode configuration; increasing `BRIEF_MAX_TOKENS` won't change extraction |
| Catalog changes not visible | Restart the launcher and check the returned catalog version |
| Updated UI looks old | Reload the page; browser caching can retain the previous HTML |
| Download not available in an embedded browser | Try a normal browser at the same local URL; Markdown generation is tested, but embedded-browser saved-file confirmation remains unverified |
| Output still says needs review | Expected for these illustrative patterns; it is not a model or server error |

To stop, press Ctrl+C. To resume later, run the launcher again from the repo root.
Your model server is managed separately. Keep source changes with Git; the app has
no database, migration or uninstall step. You can remove `.venv` and recreate it
without deleting catalogs or source.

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

- [Customer customization example](docs/customer-example.md): adapt a fictional manufacturing discovery conversation.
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

See the [documentation map](docs/README.md) for current guides versus optional and historical material.

## Repository structure

- `services/`: agent, MCP catalogs and browser UI.
- `scripts/run-local.py`, `scripts/local_ui.py`: local startup, proxy and cleanup.
- `chart/`, `releases/`: optional OpenShift deployment and historical image locks.
- `docs/`: learner journey, customization, review and validation evidence.

## License

Apache-2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
