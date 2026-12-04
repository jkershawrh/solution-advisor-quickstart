# Catalog evidence and selection policy

Catalog version: `2026-12-04.1`. Discovery policy: `evidence-discovery-v2`. Industry selection policy: `industry-pattern-v1`.

## Sources and selection

Records have stable IDs, evidence status and public source references. Source review status remains `product_version_review_required`; it does not grant architecture approval. Patterns are QuickStart-authored `illustrative_pattern` records. Tools read local JSON, not websites or infrastructure.

1. Explicit industry selection takes precedence. Otherwise exactly one keyword group must match the original request; ambiguity returns HTTP 422 before inference.
2. The model extracts requirements but does not select industry, tools, product variants or topology.
3. Capability lookup always includes AI/ML and adds areas based on keywords in the original request. These are discovery aids, not suitability scoring.
4. Hardware lookup returns an Intel Xeon 6 family candidate, not a measured serving processor or ranked SKU.
5. Optional scale is context only; it does not calculate sizing.

## Evidence gate

Architecture `topology` lists `{component, host}` pairs. Platform `excluded_hosts` lists prohibited pairs. An exact match returns `blocked` with both record IDs. Missing or `unresolved` hosts remain unknown. Using MicroShift at the edge is distinct from hosting OpenShift AI Self-Managed on MicroShift.

Every production response remains `needs_review` or `blocked`, never approved. Changing a source status to `reviewed` does not enable recommendations. The report has unverified customer requirements, empty measurements, tailored questions and explicitly illustrative pattern context. Catalog content is displayed and exported as context; it is not sent to the production extraction model. Experimental drafting has a different boundary.

The citation checker counts expected record IDs and flags recognized unknown IDs/URLs. It does not verify claim-source agreement or block the response on its own. Read selection, evidence status and citation coverage separately.

## Local changes

Edit the JSON and required fields, preserve source scope and exclusions, update all three data-file versions plus `CATALOG_VERSION` in `server.py` and the version assertion in tests, then run `make test` and restart the local launcher. No image build is required. See [customization](customization.md) for contracts and validation commands.

New industries, families or capability areas need contract, selection, UI and test changes. Permission to use source material and factual accuracy remain the content author's responsibility; the app does not enforce source expiry or document rights.
