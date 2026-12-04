# Business-first QuickStart alignment review

> Historical upstream comparison captured December 3, 2026; no fresh upstream policy check is claimed. The app now returns local discovery summaries, not proposals or role-prompt comparisons. The [current handoff](reviewer-checklist.md) states local scope. Upstream maintainers decide acceptance independently; changing our scope does not waive their requirements.

Reviewed December 3, 2026 against the upstream files below. This is a contributor assessment, not approval by rh-ai-quickstart. Only the named files/sections were reviewed; this is not an audit of the entire organization.

## What upstream actually requires

The [contribution guide](https://github.com/rh-ai-quickstart/ai-quickstart-contrib/blob/main/CONTRIBUTING.md) explicitly says **“Must lead with the business problem”** and warns against explaining technology before the use case. It also requires a real industry use case, a maintenance plan, OpenShift or RHEL execution, and at least one supported Red Hat AI component or roadmap item. The current endpoint tests do not yet document that last requirement fully.

The [template](https://github.com/rh-ai-quickstart/ai-quickstart-template/blob/main/README.md) asks who the application is for, what problem it addresses and what users can do afterward, with technical details later. The [publishing guide](https://github.com/rh-ai-quickstart/ai-quickstart-contrib/blob/main/PUBLISHING.md) adds publication/editorial checks; GitHub community participation does not automatically imply catalog publication.

## Comparison with existing QuickStarts

| Reviewed example | Observed approach | Applied here |
|---|---|---|
| [Speeding up ticket resolution](https://github.com/rh-ai-quickstart/speeding-up-ticket-resolution/blob/main/README.md), opening through business case | Names the audience and describes service-delivery friction before implementation | Names the retail operations sponsor and solution architect, the incomplete request, and the brief they need for a design discussion |
| [Data Governance Co-Pilot](https://github.com/rh-ai-quickstart/data-governance-co-pilot/blob/main/README.md), opening through requirements | Starts with a concrete retail information-discovery problem and a familiar scenario | Uses the inventory-assistant proposal as the concrete scenario; distinguishes architecture planning from an operational inventory assistant |

These examples inform structure, not claims. Their outcome language and technical choices are not evidence for our application. We make no measured savings, privacy, compliance or productivity guarantee.

## Our business story

- **Audience:** retail solution architect and operations sponsor planning an inventory assistant.
- **Problem:** a short request leaves data access, privacy, scale and approval decisions unclear before design work begins.
- **User action:** submit the fictional request, inspect extracted requirements and supplied references, then change the prompt and compare the draft.
- **Deliverable:** an illustrative architecture brief, traceable references and open questions for the next design conversation.
- **Success in the exercise:** the learner can explain the business objective, identify missing requirements and challenge unsupported claims. API completion and citation coverage are necessary engineering checks, not proof of business value.
- **Boundary:** no live inventory integration, stock ordering, deployment, customer sizing or measured ROI. The open-weight model is external; underlying serving hardware is not established by its label.

The README now follows that order and keeps the technical diagram and setup after the use case. The learner guide closes with business-review questions. The existing UI labels output “AI-generated draft — verify before use”; this pass did not change or visually retest the UI.

## Requirement mapping

| Upstream expectation | Current evidence / disposition |
|---|---|
| Business use case first; real industry example | Retail planning scenario leads the README and journey. Maintainer decides whether its scope is sufficiently concrete for the catalog. |
| Action-led title under 64 characters; description under 160 | README title and immediate description checked during this documentation pass |
| README sections, architecture in docs/images, deploy/delete | Present; relative links and anchors checked |
| Runs on OpenShift or RHEL | OpenShift 4.18.16 application evidence; RHEL standalone deployment not qualified |
| Supported Red Hat AI component or roadmap item | **Open:** record the actual serving stack/version or an accepted roadmap basis; an OpenAI-compatible endpoint alone does not prove this |
| Open-weight model by default; user choice | Documented Qwen CPU example and earlier Granite endpoint; provider-specific names, context and token settings require validation |
| Standard permissions | Namespace-scoped chart; existing namespace, model Secret and endpoint are prerequisites; no model operator is installed |
| Engaging UI and learner journey | UI and guided exercise present; prior rc.2 browser evidence, no new rc.3 full visual/accessibility qualification |
| Maintenance plan | Proposed in reviewer checklist; named owner acceptance and backup still to confirm |
| Repository metadata, license and status | Public jkershawrh source; About description present; work-in-progress topic; Apache-2.0 and NOTICE present |
| Partner components | Intel catalog references present; confirm the applicable partner review with the receiving maintainer |
| Arcade/video | Recommended, not required for Level 1; no reviewed standalone QuickStart recording is linked |

## Source snapshots

File blob SHAs identify the text reviewed; links above track upstream and may change.

| Source | Blob SHA |
|---|---|
| ai-quickstart-contrib/CONTRIBUTING.md | `419acc541b4602e4582e879baee131c5978fd671` |
| ai-quickstart-contrib/PUBLISHING.md | `39476e73c19734bea314eb505b72ab41dce9913b` |
| ai-quickstart-template/README.md | `c46196b6cd62c9e28a3b32a81cd3c1e63f617d6c` |
| speeding-up-ticket-resolution/README.md | `6fcb7c064fe0bf84690f9e10d802d403bb4feb0f` |
| data-governance-co-pilot/README.md | `a8ed7352af9fbb0d8eb9e4c36d1fb783b54b430f` |

See the [reviewer checklist](reviewer-checklist.md) for decisions, owners and required closure evidence.
