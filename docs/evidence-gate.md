# Evidence-first discovery

The business outcome is clearer discovery, without invented architecture assurances.
Current source uses **one model call** to extract requirements, retrieves catalog
records through MCP, then produces a deterministic discovery summary. It does not
currently generate architecture proposals, even when no known exclusion matches.
This conservative first increment replaces the production drafting call; historical
rc.5 images and two-call validation results do not describe this new behavior.

## What is checked

Architecture `topology` contains `{component, host}` pairs. Platform `excluded_hosts`
contains prohibited pairs. Exact matches produce `blocked` and both record IDs.
OpenShift AI Self-Managed hosted on MicroShift matches the checked-in exclusion;
a separate edge application on MicroShift does not. Missing topology or an
`unresolved` host remains unknown. Absence of a matching exclusion is not approval.
Catalog version: `2026-12-04.1`. Validate edits against the MCP output schemas.

`evidence_check` separates `customer_requirements`, empty `measurements`, known
`conflicts`, and `topology_unresolved`. Every response remains `needs_review` or
`blocked`, with `response_kind: discovery_summary`. Extracted requirements are
unverified customer text, not capabilities; compare them to the original request,
particularly negation and qualifications. No latency, savings, compliance or
hardware sizing claims are produced by the summary.

## Demonstrate the story

1. Submit a fictional retail request with a 10ms target and batch as an option.
2. Inspect extracted requirements and catalog tool results.
3. Show that 10ms is not a measured capability or a promise.
4. Show the topology decision and discovery questions that remain unresolved.
5. In isolated tests, change the hosting pair to MicroShift: the exclusion names
   the two conflicting records rather than proposing a different topology.

The UI renders source records separately for inspection, not as approved claims.
Dependency failures remain errors; the fallback does not conceal an unavailable
model or catalog. No additional judge-model call is used.

## Optional future recommendation work

Scoped product review, provenance/expiry checks, a complete qualified topology and
constrained, claim-level synthesis are still needed before enabling recommendations.
Do not change a review-status string to bypass this gate; there is no approval
switch. This is future recommendation work (historical R3), not a requirement for using the local discovery tool. The historical prompt-review harness
explicitly calls `experimental_generate_brief`, outside the production path, to
retain reproducible adverse samples. Its citation passes are not gate passes.

The [rc.6 image lock](../releases/0.1.0-rc.6-images.yaml) packages the earlier v1 gate, not current local v2 questions/export.
[Packaged checks](validation/2026-12-04/rc6-images.json) passed using real MCP and
synthetic requirements, with no model inference. Separate source-level live CPU
evidence is retained. Independent rc.6 OpenShift installation remains pending and is optional for local users.

## Local discovery handoff (policy v2)

The report retains the original customer request and adds structured `questions`: missing fields prompt discovery; supplied values require confirmation. `pattern_context` quotes the selected catalog name and workflow as `illustrative_catalog_content`, not validated design. The browser presents these separately from technical diagnostics and exports a local Markdown brief. This adds no model call or approval status. Published rc.6 images retain v1; use current source for this local improvement.
