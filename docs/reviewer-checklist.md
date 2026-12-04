# Red Hat x Intel Solution Architect Advisor — handoff

Repository: [rh-ai-quickstart/solution-advisor-quickstart](https://github.com/rh-ai-quickstart/solution-advisor-quickstart), development branch `codex/initial-quickstart`. [Contribution issue #85](https://github.com/rh-ai-quickstart/ai-quickstart-contrib/issues/85) is a submission, not confirmation of upstream acceptance.

## What we are handing over

Red Hat x Intel Solution Architect Advisor is a local AI-assisted discovery
QuickStart for solution architects, specialists and technical sellers. It turns
customer requirements into questions, illustrative catalog workflows and an
exportable evidence-backed brief for Red Hat and Intel solutions. Retail is the
guided walkthrough; manufacturing, financial services, healthcare and
telecommunications are additional included examples.

It is a discovery advisor, not a running retail inventory system or an architecture
approval engine. Use the full product name above when describing the contribution.

## What to try

1. Follow the [README](../README.md) with Python 3.12 and your own compatible model endpoint.
2. Submit the fictional retail request and compare extracted values against the original text.
3. Inspect the illustrative workflow, questions about missing information, confirmations and real MCP records.
4. Download the Markdown handoff; verify targets remain unmeasured and decisions unresolved.
5. Stop the launcher and confirm your model server remains available.

This is a practical local walkthrough, not a certification exercise. There is no requirement to qualify other serving products or deploy to OpenShift first.

## Evidence and boundaries

| Area | Current evidence |
|---|---|
| Local setup and cleanup | [Local runner checks](validation/2026-12-04/local-runner.json): real local services and MCP, synthetic model fixture |
| Discovery questions and export content | [Handoff checks](validation/2026-12-04/local-discovery-handoff.json) |
| Desktop/mobile UI | [Browser review](validation/2026-12-04/browser-review.json); 84 passing tests at this application milestone |
| Known remaining download limitation | Button executed without console errors; embedded-browser saved-file confirmation not established |
| Production behavior | One extraction call and deterministic discovery; no generated recommendation |
| Images | [rc.6](../releases/0.1.0-rc.6-images.yaml) is historical discovery v1, not current local source |
| Licensing and provenance | [LICENSE](../LICENSE), [NOTICE](../NOTICE), [provenance](provenance.md) |

## Community follow-up

Maintainers decide inclusion, repository conventions and maintenance ownership. Those decisions are not claimed as complete. Keep contribution status separate from whether the local app works. Report reproducible bugs without credentials, customer records or internal endpoint details.

For application changes, run relevant tests. For local catalog changes, inspect source accuracy and schema behavior. Helm/image scans belong to optional chart/image changes, not every documentation or local usage change.

## Optional deployment and future recommendations

The [OpenShift guide](openshift-install.md) and [namespace preflight](recipient-install.md) remain available for users choosing that path. Older R1–R7 and publication criteria are retained in the [historical checklist](history/reviewer-checklist-before-local-first.md); they are not mandatory gates for this local scope. Requirements set by an upstream maintainer remain theirs to assess; local readiness does not waive or satisfy them automatically.

If free-form recommendation generation is reintroduced, evaluate factual support and conflict handling separately. The [experimental review](recommendation-review.md) records adverse samples; citation coverage is not accuracy. Current discovery-only behavior deliberately avoids that drafting path.
