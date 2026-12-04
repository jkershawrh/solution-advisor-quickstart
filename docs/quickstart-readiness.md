# Red Hat x Intel Solution Architect Advisor — local status

The current source is ready to share as a **local discovery tool**. It is not a validated architecture recommendation engine. Organizational acceptance of [submission #85](https://github.com/rh-ai-quickstart/ai-quickstart-contrib/issues/85) remains a maintainer decision, not implied by tests or public source.

## Implemented and checked

- Python-only localhost launcher for UI, agent and MCP catalog; configurable model endpoint and owned-process cleanup.
- One AI extraction call, three read-only tool types, deterministic hosting exclusions and discovery questions.
- Original request, unverified targets and illustrative workflow visible; local Markdown export implemented.
- 84 tests passed at the latest application review, including real local/MCP transport with a synthetic model fixture.
- Desktop and mobile browser review completed; mobile controls corrected. See [browser evidence](validation/2026-12-04/browser-review.json).
- Secret scans passed at recorded commits; these are dated checks, not a permanent guarantee.

## Practical limits

The synthetic fixture validates plumbing, not a chosen model's accuracy. Users must confirm extracted intent, especially negation. The production summary is deterministic; no architecture proposal is generated. Markdown content generation is tested and the button executed without console errors, but saved-file confirmation in the embedded browser remains unverified. No complete accessibility audit is claimed.

Other model-service qualification, independent OpenShift installation and formal certification are **not local release blockers**. They are optional paths if a recipient needs them. New free-form recommendations would require separate work; their absence does not prevent using the present discovery tool.

## Source versus images

Use current repository source for local use. [rc.6 images](../releases/0.1.0-rc.6-images.yaml) package discovery v1 from `83ae9e4`, before the local launcher, tailored v2 questions, export and later mobile fixes. [Image evidence](validation/2026-12-04/rc6-images.json) is specific to those artifacts. It does not qualify current source as a new container release.

Earlier milestones are preserved in [readiness history](history/quickstart-readiness-before-local-first.md) and immutable validation records. Start with the [README](../README.md), not historical deployment instructions.
