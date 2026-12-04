# What the AI does

The production path returns an evidence-backed **discovery summary**, not a model-written architecture proposal. Start with the [local setup](../README.md#run-locally).

```mermaid
flowchart LR
    R[Customer request and industry] --> V[Validate industry selection]
    V --> L[One model call: extract requirements]
    L --> C[Read-only MCP catalog lookups]
    C --> G[Deterministic hosting exclusions and discovery questions]
    G --> U[UI and local Markdown download]
```

## What runs

1. Select one supported industry explicitly, or match exactly one industry keyword group in the original request. Ambiguous requests return HTTP 422 before inference.
2. Send the request and extraction instructions to the configured chat-completions model. The response must contain a JSON requirements object. Code keeps values occurring in the original text; missing values remain unknown. Substring matching does not establish intent, completeness or correct negation.
3. Call three MCP tool types: Intel family lookup, OpenShift capability lookup and industry-pattern lookup. Several capability calls may be needed. Tool choice uses fixed rules, not autonomous model tool planning.
4. Compare explicit component/host pairs against catalog exclusions. Unknown hosting remains unresolved. Tailor questions to missing fields and supplied values requiring confirmation. No model receives the catalog records on this production path.
5. Return the deterministic summary, original request, requirements, illustrative catalog workflow, record IDs, checks and actual tool/inference logs. The UI keeps technical details expandable and offers a Markdown download.

The application does not upload documents, search the web, query live hardware, retrieve inventory, generate recommendations, or deploy infrastructure. Catalog workflow descriptions illustrate a possible downstream business application, not a capability running here.

## Timing and configuration

One extraction call reserves 512 output tokens. The per-call deadline defaults to 60 seconds and is configurable from 1–600 via `MODEL_TIMEOUT_SECONDS`. There are no automatic model retries. Truncated, filtered, empty or malformed extraction results fail rather than produce a fabricated summary. `BRIEF_MAX_TOKENS` affects only experimental drafting.

The UI waits for the whole response; it does not stream progress or model tokens. Inference latency includes endpoint/queue/network time, not just CPU computation. `total_ms` sums recorded stages; the validator separately measures wall-clock time. The deterministic gate currently records zero milliseconds rather than a measured duration. Missing token usage is unknown, not zero. Local versus remote serving and hardware cannot be inferred from a model label.

Choose a model capable of complete structured extraction and set the endpoint/model ID yourself. We do not qualify every serving product. See [model configuration](model-configuration.md).

## Validation boundaries

- [One-call source workflow](validation/2026-12-04/evidence-gate-live.json): 12.02 seconds against an existing CPU endpoint, before the local launcher and v2 UI. One observation, not a benchmark.
- [Local launcher](validation/2026-12-04/local-runner.json): real local application/MCP processes with a synthetic model fixture; transport and cleanup, not model quality.
- [Browser review](validation/2026-12-04/browser-review.json): desktop/mobile rendering with synthetic model responses. Saved download confirmation remains unverified.
- [Historical two-call workflow](history/ai-workflow-before-local-first.md): retained old timings and context fixes; not the current production behavior.

`experimental_generate_brief` and the opt-in recommendation review harness still exist for research. They use a separate drafting call and can produce unsupported claims. They are not invoked by `/api/v1/advise`.
