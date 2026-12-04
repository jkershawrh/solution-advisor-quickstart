> Historical snapshot preserved December 4, 2026. This describes earlier milestones, not current app behavior or release requirements. Start with the [current README](../../README.md).

# QuickStart implementation plan

Current handoff status is maintained in the [reviewer checklist](../reviewer-checklist.md); this implementation plan is not an acceptance record.

## V1 outcome

Deploy a three-service advisor, inspect the evidence behind a draft architecture brief, customize one bounded control, prove the behavior, and clean up only owned resources.

## Learner journey

1. Frame one fictional retail inventory-assistant request and explicit constraints.
2. Inspect the architecture: browser, fixed workflow, model endpoint, catalog tools.
3. Configure an approved endpoint and deploy in an existing OpenShift namespace.
4. Follow requirements, tool arguments, returned catalog records, and the draft brief.
5. Change the advisor prompt or a catalog record; compare the same request.
6. Export evidence, exercise dependency failure, and clean up.

## Implementation sequence

- Establish contracts for requirements, tool results, status, and evidence provenance.
- Add failing tests for malformed model output, unavailable tools, missing domain, and prompt customization.
- Fail closed instead of presenting partial execution as successful advice.
- Replace default healthcare/medium assumptions with explicit selection or clarification.
- Select applicable capability areas from validated requirements.
- Version catalog entries, add citations and review dates, and remove unsupported quantitative claims.
- Verify MCP SDK initialization, discovery, tool calls and invalid-input behavior.
- Show source evidence and honest inference status in the UI.
- Provide standalone deployment configuration, preflight, health checks, and scoped cleanup.
- Build immutable images for linux/amd64 and pin manifests to digests.
- Author standalone learner content and versioned reuse instructions.

## Completion gates

Unit/contract tests, tool-client interoperability, end-to-end evidence propagation, model failure and timeout tests, UI review, fresh-namespace install, prompt-change comparison, cleanup verification, secret scan, and immutable-image provenance.

A healthy HTTP response alone is not proof of successful model execution. Catalog claims require cited evidence. Performance observations apply only to the configured endpoint and test case.

## Out of scope for v1

Autonomous deployment, customer sizing approval, multi-agent coordination, live hardware inventory, full TCO modeling, and environment-specific provisioning integrations.
