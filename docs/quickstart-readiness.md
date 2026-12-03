# rh-ai-quickstart readiness

Target organization: https://github.com/rh-ai-quickstart
Conventions reviewed 2026-12-03 against ai-quickstart-template and ai-quickstart-contrib/CONTRIBUTING.md.

## Implemented in development

- Business-led retail use case and README metadata.
- Standalone application, architecture diagram and guided journey.
- Namespace-scoped Helm chart with existing model Secret and configurable endpoint.
- No Launchpad/Showroom runtime dependency; keep Showroom content in its own repository.
- Versioned catalog evidence, explicit industry selection, failure behavior, CI tests.

## Before admission/publication

- Confirm license and attribution for extracted upstream code. The upstream license API returned 404 during review; no license has been invented or assigned to that code.
- Complete source/product review and model-output citation evaluation.
- Verify compatible supported Red Hat AI runtime and an open-weight model, with tested product versions.
- Build, scan and publish immutable images; clean-namespace install, browser review and cleanup on OpenShift.
- Standard MCP client/lifecycle interoperability (current HTTP service implements tools/list and tools/call only).
- Assign backup maintenance ownership and support boundaries.
- Organization membership/transfer or fork, public visibility and publication review. No transfer or visibility change has been performed.

Current repository remains the private development source under jkershawrh. Neither passing local tests nor README metadata constitutes organizational acceptance or supported-product certification.
