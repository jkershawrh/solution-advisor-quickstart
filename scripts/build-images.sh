#!/usr/bin/env bash
set -euo pipefail
: "${IMAGE_PREFIX:?Set IMAGE_PREFIX to your registry/org/solution-advisor}"
revision=$(git rev-parse HEAD)
tag="${IMAGE_TAG:-${revision:0:12}}"
for component in agent tools ui; do
  podman build --platform linux/amd64 \
    --label "org.opencontainers.image.revision=${revision}" \
    --label "org.opencontainers.image.source=https://github.com/jkershawrh/solution-advisor-quickstart" \
    -t "${IMAGE_PREFIX}-${component}:${tag}" \
    -f "services/solution-${component}/Containerfile" "services/solution-${component}"
  podman push --digestfile "/tmp/solution-advisor-${component}-${tag}.digest" "${IMAGE_PREFIX}-${component}:${tag}"
  printf '%s=%s@%s\n' "$component" "${IMAGE_PREFIX}-${component}" "$(cat "/tmp/solution-advisor-${component}-${tag}.digest")"
done
