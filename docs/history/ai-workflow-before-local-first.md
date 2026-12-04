> Historical snapshot preserved December 4, 2026. This describes earlier milestones, not current app behavior or release requirements. Start with the [current README](../../README.md).

# What the AI does, and why a request takes time

This QuickStart uses an AI model to turn a workload description into an **illustrative architecture draft**. It does not discover the customer's hardware, size a production deployment, or provision the suggested design.

```mermaid
flowchart LR
    A[Workload description] --> B[LLM call 1: extract requirements]
    B --> C[MCP: read product and pattern catalogs]
    C --> D[LLM call 2: draft the brief]
    D --> E[Check citation IDs and display evidence]
```

## Two model calls, one workflow

1. **Understand the request.** The model returns structured requirements. Code retains only values copied from the request; missing details stay unknown. This call allows up to 512 output tokens.
2. **Retrieve catalog records.** Ordinary application logic selects an industry pattern and capability areas, then calls three read-only MCP tool types. There can be several capability lookups. These are JSON catalog reads—not additional LLM calls, web searches, vector retrieval, or hardware probes.
3. **Write the draft.** The same configured model receives the request, requirements and catalog evidence and generates the brief. This call allows up to 768 output tokens by default; the prompt asks for at most 180 words. Configure `model.maxOutputTokens` in Helm (128–32,768) or `BRIEF_MAX_TOKENS` for local execution. A token ceiling is not the actual output length.
4. **Check and display.** Code checks citation IDs and exposes the returned records. Citation coverage does not prove factual correctness, product compatibility, or customer suitability; an architect must review the recommendation.

The workflow is sequential. The final call waits for the catalog results. The UI currently waits for the complete response rather than streaming the draft, so the user experiences the whole workflow as one wait.

## Understanding latency

Whole-request time includes both inference calls, catalog transport and application/network overhead. Per-call timings include endpoint/network/queue time as well as model execution. They are not pure CPU compute measurements. `total_ms` is the sum of recorded stage timings; wall-clock duration is measured separately by the validation script.

CPU generation can be slower for a long answer, especially with a large model or a busy endpoint. Input length, output length, model/quantization, thread allocation and endpoint load also matter. Hardware cannot be inferred from a model's display name alone.

Both model calls default to a 60-second wall-clock deadline, configurable through `model.timeoutSeconds` or `MODEL_TIMEOUT_SECONDS`; automatic client retries are disabled. A failed or truncated model response produces a failure, not a fabricated recommendation. Increasing a timeout permits a longer wait; it does not make inference faster.

## Practical options after measuring

- Make the output shorter and remove unnecessary catalog repetition to reduce generation work.
- Evaluate a smaller model for requirement extraction while keeping a stronger model for drafting. The current implementation uses one configured model for both calls; split-model support would be a separate change.
- Stream progress and the draft to improve perceived responsiveness. This does not reduce the measured inference duration.
- Qualify every model choice against the same cases, missing-information checks, citation checks and expert review. A faster answer that invents requirements is not a valid improvement.

See the validation report for observed stage timings and the exact configured model. These are demonstration observations, not a CPU/GPU benchmark or a universal latency promise.

## Measured validation observations

Three sequential requests using `granite-3-2-8b-instruct` took **20.36–22.24 seconds** end to end:

| Stage | Observed duration |
|---|---:|
| Requirement extraction | 2.23–2.33 s |
| Six catalog calls combined | 0.21–0.23 s |
| Draft generation | 17.70–19.65 s |

A fresh install completed the same workflow in 21.48 seconds. These timings include the remote endpoint path; its hardware was not independently verified, so these are **not CPU performance measurements**.

A separate `granite-3-2-8b-instruct-cpu` trial failed at drafting: the endpoint's 4,096-token context window could not accommodate the evidence prompt plus the requested 2,048 output tokens. The controlled HTTP 502 arrived after 14.96 seconds. That is a failure duration, not a successful workload latency. That historical 8B configuration remains unqualified. The rc.3 smaller-model validation below uses the compact prompt and an explicit legacy token parameter.

## CPU context fix

The drafting prompt now removes repeated source URLs and JSON formatting while retaining record IDs, product descriptions, restrictions, evidence status and source-review scope. Full original records stay in the response for source inspection and citation checks. The final draft uses a smaller output allowance instead of reserving half a 4,096-token window for generation.

`input_tokens` and `output_tokens` in the inference log come from the provider; absent usage remains unknown. Output allowance is reserved capacity, not the number actually generated. A larger query, added catalog content or a custom prompt still needs qualification against the endpoint's context limit. Reducing the output allowance too far may truncate a response; truncated output is rejected rather than accepted as a successful draft.

## CPU endpoint validation after the fix

With `qwen25-3b-cpu`, 768 draft tokens, a 180-second deadline and `model.legacyMaxTokens: true`, the workflow passed in 17.48 seconds inside the pod and 18.05 seconds through the external route. Both responses cited all six supplied records. The first run used 279 input / 90 output tokens for extraction and 1,024 input / 338 output tokens for drafting. These are provider-reported counts, not independent hardware measurements.

The endpoint had ignored the client's newer `max_completion_tokens` parameter, returning only 128 draft tokens with a misleading `stop` reason. Explicit `max_tokens` fixed that behavior. This compatibility setting is opt-in, since other providers use the modern field. See the configuration guide and `releases/cpu-model-example.yaml`.

This passes workflow and citation checks, not expert review: the generated wording about ensuring privacy controls is stronger than the evidence warrants. Production suitability, support and security claims still need review.
