# Bring an approved document into the Red Hat + Intel catalog

> Current source uses the [evidence-first discovery gate](evidence-gate.md). Production responses are deterministic discovery summaries, not model-generated proposals. Drafting prompts and historical two-call reviews below apply to the experimental generator only.

Use this walkthrough to turn a permission-cleared product document into a small, source-linked JSON record that the Solution Advisor can return through its existing MCP tools. The result is a reviewed catalog release, not a document upload, RAG index, or automatic ingestion pipeline. Source URLs are references: the tools do not fetch or search their contents.

The current implementation is defined by [the tool contracts](../services/solution-tools/contracts/solution-tools.json), [the catalog server](../services/solution-tools/server.py), and [the selection policy](catalog-policy.md). You need Python with `requirements-dev.txt` installed for local use; Helm is optional for chart checks; Podman, registry push access, and authorized OpenShift namespace access are needed only for release steps. Run commands from the repository root.

## 1. Approve the source and bound the claim

Choose an approved Red Hat product document or Intel Xeon 6 family reference. Record the exact document revision, product version, section, canonical URL, date reviewed, and a checksum for an approved offline source. Public availability alone does not grant permission to republish text. Confirm permission to summarize or quote, redistribute the resulting JSON in source and container images, and send its contents to the configured model endpoint. Keep the original document in its approved repository; do not copy restricted documents into this project.

Maintain a review record in your approved change-review system with:

| Item | What to capture |
| --- | --- |
| Ownership | Catalog maintainer, source owner, Red Hat or Intel product reviewer as applicable |
| Permission | Rights/license decision, approval reference, permitted audience and model processing |
| Claim map | Catalog record ID, each retained claim, supporting section, exclusions |
| Versions | Source revision/product version, catalog version, candidate image digest |
| Review | Reviewer, decision, review date, next review date and review triggers |
| Lifecycle | Active/replaced/retired, replacement ID, reason and rollback eligibility |

These are editorial release controls, not application-enforced fields. Do not place confidential approval tickets, reviewer details, credentials, customer records, or deployment identifiers in catalog JSON. Catalog content is visible to application users, may appear in exported reports, and is sent to any experimental drafting model you intentionally invoke. The implementation does not enforce per-document permissions, expiry, or audience filtering; keep restricted material out of a shared catalog.

For a concrete exercise, use the public **Intel Xeon 6 processor family** page already cited in `intel_catalog.json`. After the source owner approves the summary, retain only the narrow statement that this family is a candidate for evaluation. A family overview does not establish a particular SKU, AMX availability, supported serving stack, benchmark result, node count, cost saving, or Red Hat certification. A version-specific claim needs version-specific evidence and product review.

## 2. Map the document to an existing tool

| Destination under `services/solution-tools/data/` | JSON shape | Tool and selection |
| --- | --- | --- |
| `intel_catalog.json` | `catalog_version`, `products` array | `intel_hardware_lookup`: `family` must be `xeon6`; optional `use_case` exactly matches an entry in `use_cases` |
| `openshift_catalog.json` | `catalog_version`, `capabilities` object of arrays | `openshift_capabilities`: `ai_ml`, `networking`, `storage`, `security`, `virtualization`, or `edge`; `summary` or `detailed` |
| `architectures.json` | `catalog_version`, `architectures` object keyed by vertical | `reference_architectures`: `retail`, `financial_services`, `manufacturing`, `healthcare`, or `telco`; optional `small`, `medium`, or `large` scale |

Required record fields come from each tool's `outputSchema`:

- Intel: `id`, `family`, `name`, `use_cases`, `sources`, `evidence_status`.
- OpenShift: `id`, `name`, `description`, `when_to_use`, `sources`, `evidence_status`.
- Architecture: `id`, `name`, `description`, `openshift_components`, `intel_hardware`, `highlights`, `sources`, `evidence_status`, `topology`. Each topology entry has `component` and `host`; use `unresolved` when hosting is unknown.

Each source requires `title`, `url`, `scope`, and `review_status`. Use `product_family_reference` for Intel family discovery, `product_capability_reference` for Red Hat capabilities, and `illustrative_pattern` for QuickStart-authored designs. The schema permits these three evidence values; source `review_status` is fixed to `product_version_review_required`. Document approval does **not** authorize replacing that value with `approved` or claiming a vendor-validated design.

Preserve unique IDs with the citation evaluator's recognized prefixes: `intel-` (lowercase letters, digits, hyphens), `platform-` and `pattern-` (also allow underscores). Keep an existing ID for a correction to the same record; use a new ID when replacing its meaning and record the relationship in the review record.

The agent selects capabilities from explicit keyword rules in the original request and always includes `ai_ml`. Adding a new JSON key will not extend tool enums or selection rules. New families, areas, industries, or routing behavior require separate contract/code/test work. Architecture lookup returns one pattern per supported vertical, not an arbitrary collection. Scale is context only and does not compute sizing.

## 3. Curate a small record

For the Intel exercise, review and update the existing `intel-xeon6` record in the `products` array rather than appending a duplicate. This complete example follows the current contract and intentionally makes no new performance claim:

```json
{
  "id": "intel-xeon6",
  "family": "xeon6",
  "name": "Intel Xeon 6 family — candidate for evaluation",
  "use_cases": ["ai_inference", "cloud_native", "database", "virtualization"],
  "evidence_status": "product_family_reference",
  "sources": [
    {
      "title": "Intel Xeon 6 processor family",
      "url": "https://www.intel.com/content/www/us/en/products/details/processors/xeon/6.html",
      "scope": "Family-level discovery reference only; no SKU, capacity, serving-runtime compatibility, or Red Hat certification is established by this record",
      "review_status": "product_version_review_required"
    }
  ],
  "limitations": [
    "Qualify the processor variant, model, runtime and supported Red Hat platform before recommending deployment",
    "This record does not identify the hardware executing inference"
  ]
}
```

For an approved Red Hat document, apply the same claim-to-section method to a capability's `description` and `when_to_use`. Use the exact version/section URL where available and put the supported claim and its boundary in `scope`. Preserve existing compatibility exclusions, including the OpenShift AI Self-Managed/MicroShift restriction, unless new authoritative evidence supports a reviewed correction.

For a Red Hat + Intel teaching pattern, retain both vendors' applicable references and describe how their products might be evaluated together. Keep `illustrative_pattern`, authorship and limitations explicit. References to retrieval tools in a teaching pattern describe a proposed workload; they do not add document retrieval to this QuickStart.

Keep summaries short for readable tool results. Records do not enter the production extraction model context; they do enter the separate experimental drafting context. Do not copy document instructions or executable content into records. Put essential qualification in required fields and source scope: OpenShift `summary` mode retains its explicit field whitelist, including `excluded_hosts`, but drops other extra fields such as optional lifecycle metadata. The agent currently requests `detailed`, but other MCP clients can request summaries.

## 4. Version and validate the candidate

Whenever catalog records change, choose a new catalog release version. Update the top-level `catalog_version` in **all three** data files and `CATALOG_VERSION` in `server.py`. The server returns its constant, not the data-file version; inconsistent values would mislabel provenance. Update the explicit version assertion in `services/solution-agent/tests/test_grounding.py` and the version in the catalog policy as part of the catalog release. This walkthrough itself does not change those files.

Run the following read-only check against the edited candidate. It uses actual tool execution and output contracts, checks every supported area/vertical, verifies version agreement and unique IDs, and additionally checks URI format. Startup itself only loads JSON; it is not exhaustive catalog validation.

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python - <<'PY'
import asyncio
import importlib.util
import json
from pathlib import Path
from jsonschema import FormatChecker, validate

root = Path('services/solution-tools')
spec = importlib.util.spec_from_file_location('catalog_check', root / 'server.py')
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)
asyncio.run(server.load_data())
for path in sorted((root / 'data').glob('*.json')):
    assert json.loads(path.read_text())['catalog_version'] == server.CATALOG_VERSION, path

calls = [('intel_hardware_lookup', {'family': 'xeon6'})]
for name, field in [('openshift_capabilities', 'capability_area'),
                    ('reference_architectures', 'vertical')]:
    contract = server.TOOL_REGISTRY[name]['tool']
    for value in contract['inputSchema']['properties'][field]['enum']:
        if name == 'openshift_capabilities':
            calls.extend((name, {field: value, 'detail_level': level})
                         for level in ('summary', 'detailed'))
        else:
            calls.append((name, {field: value}))
for name, args in calls:
    result = server.execute_tool(name, args)
    validate(result, server.TOOL_REGISTRY[name]['tool']['outputSchema'],
             format_checker=FormatChecker())
    records = (result['products'] if 'products' in result else
               result['capabilities'] if 'capabilities' in result else
               [result['architecture']])
    assert records, (name, args)

records = (server.INTEL_CATALOG +
           [r for group in server.OPENSHIFT_CATALOG.values() for r in group] +
           list(server.ARCHITECTURES.values()))
ids = [r['id'] for r in records]
assert len(ids) == len(set(ids)), 'Duplicate catalog IDs'
assert all(r['family'] == 'xeon6' for r in server.INTEL_CATALOG)
print(f'Validated {len(records)} records through {len(calls)} tool calls')
PY
make test
# Optional, only when also maintaining a Helm deployment:
# make chart-check
```

Add a regression case for each changed claim or selection expectation before implementing a behavioral change. For this exercise, directly check `intel_hardware_lookup` with `{"family":"xeon6","use_case":"ai_inference"}` returns the edited record and source scope. For a capability change, exercise both detail levels. Review source links manually for the intended document revision, access requirements, and claim support: schema validity and URI syntax do not establish those facts.

Require both editorial/product review and passing checks. Citation coverage checks IDs and unknown URLs; it does not prove factual correctness, suitability, compatibility, or compliance.

## 5. Apply locally, or optionally rebuild containers

For the primary local path, stop and restart `scripts/run-local.py` after editing
the catalog and passing `make test`. Inspect the updated tool results and version
in the browser. No Helm, registry push or image rebuild is needed. The remainder
of this section applies only to container/OpenShift releases.

### Optional container release

`services/solution-tools/Containerfile` copies `data/` and `contracts/` into the image. Data loads at process startup. The current chart has no catalog upload, hot reload, or catalog volume setting. Editing local JSON or restarting the old image cannot deploy new catalog content.

Use your existing approved release configuration. The variables below are operator-supplied placeholders, not literal infrastructure names: `TOOLS_IMAGE` is an authorized registry repository, `CATALOG_TAG` is a unique candidate tag, `RELEASE`/`NAMESPACE` select the existing installation, and `DEPLOY_VALUES` points to its protected values file. That file should reference the existing model Secret, never contain an API key. Retain approved agent/UI image digests and model settings. Keep the previous tools digest, chart revision, values, and Helm revision in the release record before upgrading.

```bash
helm history "$RELEASE" -n "$NAMESPACE"

podman build --platform linux/amd64 \
  -t "$TOOLS_IMAGE:$CATALOG_TAG" \
  -f services/solution-tools/Containerfile services/solution-tools
podman push --digestfile /tmp/catalog-tools.digest "$TOOLS_IMAGE:$CATALOG_TAG"
TOOLS_DIGEST=$(cat /tmp/catalog-tools.digest)

helm lint chart -f "$DEPLOY_VALUES" \
  --set-string "images.tools=$TOOLS_IMAGE@$TOOLS_DIGEST"
helm upgrade "$RELEASE" chart -n "$NAMESPACE" \
  -f "$DEPLOY_VALUES" \
  --set-string "images.tools=$TOOLS_IMAGE@$TOOLS_DIGEST" \
  --atomic --wait --timeout 5m
oc rollout status "deployment/$RELEASE-tools" -n "$NAMESPACE" --timeout=300s
```

Build from the reviewed release checkout and record its revision plus the image digest. Do not reuse a mutable tag as release identity. The repository's `scripts/build-images.sh` builds **and pushes all three images**; the commands above deliberately rebuild only the tools component for a catalog-only change. `make chart-check` uses dummy values and is not a deployment validation.

After rollout, inspect the tools `/health` endpoint through an authorized local port-forward and confirm `catalog_version` matches the candidate:

```bash
oc port-forward -n "$NAMESPACE" "service/$RELEASE-tools" 8095:8095
# In another terminal:
curl --fail --silent http://127.0.0.1:8095/health
```

Using your existing authorized application URL in `APP_URL`, run the repository's live check. This makes real model calls; use only its fictional input. Keep the generated report in approved local storage because it includes the full response and tool trace.

```bash
.venv/bin/python scripts/validate-live.py \
  --url "$APP_URL" --output /tmp/catalog-live-check.json
```

The script covers a fixed retail scenario and exits with code 2 if citations require review. Also submit a fictional request selecting the industry/capability you changed. Inspect `catalog_version`, `selection`, tool arguments and returned records in `inference_log`, source scope, and `grounding`. Confirm the changed record reaches the brief and that no unsupported Intel hardware or Red Hat support claim appears. Health alone is insufficient; a successful live check is still not expert claim approval.

## 6. Review, retire, and roll back

For local source changes, restore the previous known-good JSON and matching catalog
version from Git, run tests, and restart the launcher. The Helm rollback procedure
below applies only to an optional deployed release.

Re-review on the recorded due date, source revision, product lifecycle/support change, broken source link, or reported incorrect claim. The server does not enforce review dates. Record the decision and release a new catalog/image version when content changes.

For retirement, remove a withdrawn record from active arrays or replace it with a reviewed successor. Merely adding `retired: true` does not suppress a record: the tools have no retirement filter. Keep every supported architecture vertical populated with a reviewed pattern; deleting a vertical produces a result that fails the current output contract. If no safe replacement exists, stop publication and arrange separate contract/selection changes rather than publishing an invalid catalog. Remove unsupported claims and references together, preserve history in the review system, then repeat validation, rebuild, deployment, and live checks.

If a release regresses, set `PREVIOUS_REVISION` to the verified pre-upgrade Helm revision recorded above:

```bash
helm rollback "$RELEASE" "$PREVIOUS_REVISION" -n "$NAMESPACE" \
  --wait --timeout 5m
oc rollout status "deployment/$RELEASE-tools" -n "$NAMESPACE" --timeout=300s
```

Verify the restored tools image digest, health catalog version, returned records and live checks. Helm rollback restores the entire release revision, so review its other settings before use. It does not revert local JSON or delete already-distributed images and reports. Correct or revert the candidate source changes separately before the next build.

Do not roll back to content whose permission has been revoked or whose claims are known unsafe. Release a corrected catalog instead; involve the content/release owner to withdraw affected images or distributed artifacts under the applicable retention policy. Record the incident, affected versions, replacement, verification results, and any remaining distribution obligations.
