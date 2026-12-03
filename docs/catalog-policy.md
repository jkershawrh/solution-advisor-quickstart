# Catalog evidence and selection policy

Catalog version: `2026-12-03.1`.

## What a source means

Every record has an ID, evidence status and source references. References point to product documentation or overview pages. Their review status is `product_version_review_required`: inclusion is not a claim that the linked documentation validates a complete pattern. Product support and version-specific compatibility still require review.

The QuickStart authors own the industry patterns. They are explicitly `illustrative_pattern`, not Intel/Red Hat validated reference architectures. This revision removes precise SKU specifications, AMX assumptions, node counts, operator resource sizing, savings percentages and compliance guarantees from the imported catalogs. No live infrastructure is queried by these tools.

## Selection

1. Explicit API/UI industry selection takes precedence.
2. Otherwise, exactly one industry keyword group must match the original user request. Model-extracted text is not used to invent an industry.
3. Missing or ambiguous matches return a clarification response before inference.
4. Optional scale is passed only if the user supplies it. It never implies a computed node count.
5. AI/ML is always relevant to this advisory use case. Additional capability areas follow explicit keyword rules in the original request. These rules are discovery aids, not an architecture optimizer.
6. Hardware lookup returns an Intel Xeon family candidate, not a ranked SKU or proof of serving hardware.

Responses expose selection basis, policy version, catalog version, tool arguments and the actual returned records. The generated brief is instructed to cite record IDs and sources, state unknowns, and avoid unsupported claims. This is provenance visibility, not a guarantee that an LLM follows every instruction. The automated evaluator checks exact record-ID coverage and rejects unknown URL references as review_required; expert claim validation remains a release gate.

## Updates

Change the catalog version whenever records change. Add source scope and review status. Add a regression case before changing selection rules. Product experts must qualify retained claims against specific documentation versions before publication.
