#!/usr/bin/env bash
# Scan complete image contents; retain all severities and fail on HIGH/CRITICAL.
set -euo pipefail
: "${IMAGE_PREFIX:?Set IMAGE_PREFIX to the image prefix}"
: "${IMAGE_TAG:?Set IMAGE_TAG to the tested tag}"
: "${SCAN_DIR:?Set SCAN_DIR to an existing absolute output directory}"
scanner='docker.io/aquasec/trivy@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36'
[[ "$SCAN_DIR" = /* && -d "$SCAN_DIR" ]] || { echo 'SCAN_DIR must be an existing absolute directory' >&2; exit 2; }
failed=0
for component in agent tools ui; do
  podman save -o "$SCAN_DIR/$component.tar" "${IMAGE_PREFIX}-${component}:${IMAGE_TAG}"
  podman run --rm -v "$SCAN_DIR:/scan" -v advisor-trivy-cache:/root/.cache/trivy \
    "$scanner" image --input "/scan/$component.tar" --scanners vuln \
    --format json --output "/scan/$component-scan.json"
  python3 - "$SCAN_DIR/$component-scan.json" <<'PY' || failed=1
import json, sys
report = json.load(open(sys.argv[1]))
results = report.get('Results')
if not results or not any(r.get('Class') == 'os-pkgs' for r in results):
    raise SystemExit('Missing operating-system scan result')
findings = [v for r in results for v in r.get('Vulnerabilities', [])
            if v['Severity'] in ('HIGH', 'CRITICAL')]
print(f'{sys.argv[1]}: {len(findings)} HIGH/CRITICAL findings')
raise SystemExit(bool(findings))
PY
done
exit "$failed"
