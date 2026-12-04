# Adapt the advisor to a customer conversation

Use Red Hat x Intel Solution Architect Advisor to prepare discovery for a fictional manufacturer. This exercise changes a teaching pattern, not product support or the model. It uses the same local workflow as the [README](../README.md).

## 1. Start with a business request

Select **Manufacturing** in the app and submit:

> We want a read-only assistant that helps maintenance planners find relevant equipment instructions. We have 20 planners. Answers should take under 10 seconds. We already use OpenShift. Planners must approve any maintenance action. We have not selected a model or server configuration.

These are fictional requirements and targets, not measured capabilities. Inspect the extracted values against the original request; model output can vary or miss information. The advisor should keep the architecture decision pending and ask for missing details such as budget and product versions.

## 2. Adapt the illustrative workflow

Edit the existing `manufacturing` record in [architectures.json](../services/solution-tools/data/architectures.json). Replace only these descriptive values for this exercise:

```json
{
  "name": "Maintenance knowledge discovery assistant",
  "description": "Maintenance planners explore a read-only assistant over approved equipment instructions.",
  "flow": "Approved equipment instructions → read-only retrieval tool → draft explanation → maintenance planner review"
}
```

This is a partial edit, not a replacement for the complete record. Preserve its ID, sources, evidence status, limitations, topology and other required fields. The workflow describes an application the customer might build; this QuickStart does not retrieve equipment instructions or implement that application.

For real source material, follow the [catalog-authoring guide](customization.md): summarize only approved content, retain the source URL and scope, and separate product facts from your illustrative design. Putting a PDF in the repo does not ingest it. Do not commit customer documents, private links or customer-specific requests to this public example.

## 3. Keep attribution and versioning intact

Retain `illustrative_pattern` and `product_version_review_required`. Keep unknown hosting as `unresolved`; a product overview does not establish a supported topology or processor capacity.

For a real catalog change, choose a new catalog version and update all three JSON data files, `CATALOG_VERSION` in the catalog server, the explicit version assertion in the grounding tests, and the catalog policy. The [authoring guide](customization.md#4-version-and-validate-the-candidate) contains the complete schema and version check.

Do not change extraction prompts to make the example appear more certain. Discovery questions live in [evidence_gate.py](../services/solution-agent/evidence_gate.py), not in the catalog. Editing question wording is a code change requiring relevant tests; adding new requirement fields also affects extraction and response/UI contracts.

## 4. Verify the changed experience

Run the authoring guide's schema check and the application tests from the repository root:

```bash
make test PYTHON=.venv/bin/python
```

Stop and restart the local launcher so it reloads the catalog. Submit the same request again, then compare:

| What to inspect | Expected behavior |
| --- | --- |
| Illustrative workflow | Your maintenance title and flow appear instead of the original manufacturing description |
| MCP records | Manufacturing record ID is retained; new catalog version is returned |
| Extracted requirements | Confirm the 20 planners and response-time target against your request; extraction is not guaranteed |
| Discovery questions | Missing information remains a question; supplied information still needs confirmation |
| Evidence status | `needs_review` for this unchanged unresolved topology; no approval or measured performance |
| Downloaded brief | Open the downloaded Markdown and check the request, updated workflow, attribution/record context and unresolved decisions |

If a changed field does not appear, inspect the returned MCP record before changing the UI. Not every catalog field is displayed in the main summary. The download content has automated coverage, but confirm actual file delivery in your own browser.

## 5. Use the brief with your team

An SA uses the questions to scope the architecture. A specialist adds product-version and workload evidence. A technical seller uses the business objective and open questions to agree on the next customer discussion. None should present the target response time as a benchmark or the Intel family reference as a hardware recommendation.

Keep customer-specific exports outside Git or in the ignored `exports/` directory. To undo this exercise, restore only your edited catalog/version files from your known-good revision, rerun the checks, and restart. Do not reset unrelated work.
