# Red Hat x Intel Solution Architect Advisor: guided example

Retail is the walkthrough for the advisor, not its only industry or product identity.

## 1. Frame the business problem

Use a fictional retailer whose store staff need answers from approved inventory
records. A planner retains authority over stock orders. The objective is a clearer
architecture discussion, not an automated deployment or promised business outcome.

## 2. Run discovery

Submit the retail example with industry selected. Inspect the AI-extracted
requirements against your original text. Missing information remains unknown.
The model can misread negation: confirm that “no cloud storage” retains its meaning.

## 3. Inspect the evidence

Open tool results and sources. The application reads Intel product-family references,
OpenShift capabilities and an illustrative industry pattern through MCP. These
records are candidates for review, not hardware sizing or vendor-approved designs.

## 4. Understand the decision boundary

The response is a deterministic **discovery summary**. `evidence_check` reports
known structured hosting conflicts and missing topology. The shipped patterns have
an unresolved model host, so no architecture recommendation is issued.
OpenShift AI Self-Managed hosted on MicroShift is excluded; a separate edge
application using MicroShift is not itself a conflict. No matching exclusion does
not establish support. Product versions and workload fit still need qualification.

## 5. Change the request

Add “target 10ms but batch OK.” Compare the extracted requirements with the request.
The target remains unverified, measurements remain empty, and the summary asks
whether interactive latency or batch processing is needed. Do not report a target
as achieved performance. Inspect citations separately: they measure record-ID
coverage, not factual correctness or deployment approval.

## 6. Save a useful handoff

Review **Questions still to answer** and **Confirm what we understood**. Provided
targets appear as confirmations, not achieved measurements. The illustrative catalog
workflow is attributed content, not an approved architecture. Open **Decision boundary**
for the detailed limits, then choose **Download discovery brief**. The Markdown file
contains the original request, catalog workflow, questions, policy/catalog versions
and unresolved decisions. It downloads locally and is not uploaded to another service.

## 7. Validate and hand off

Run `scripts/validate-live.py` as documented in the README. Current source expects
one model call for extraction, all three MCP tool types, and a discovery summary.
No drafting inference is performed. Historical rc.5 two-call evidence does not
validate this new path. Compare source records and customer requirements, collect
missing decisions, and have the product owner qualify the topology and versions.

Role-specific drafting prompts and the experimental recommendation harness remain
available for isolated research; they do not change the production summary. See
[evidence gate](evidence-gate.md) and [customization](customization.md).

## 8. Clean up

For local use, press Ctrl+C in the launcher terminal. It stops its UI, agent and
MCP processes, leaving your model server intact. For optional OpenShift installs,
follow the separate deployment cleanup instructions; do not delete shared resources.
