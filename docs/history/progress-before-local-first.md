> Historical snapshot preserved December 4, 2026. This describes earlier milestones, not current app behavior or release requirements. Start with the [current README](../../README.md).

# Release-candidate progress

The UBI 10 rc.3 candidate adds configurable endpoint/model selection, output allowance, model deadlines and an opt-in legacy token parameter. It passes 41 tests, Helm validation, non-root image smoke tests and zero HIGH/CRITICAL findings across all three images.

Two live workflows using the CPU-labeled 3B endpoint passed in 17.48 and 18.05 seconds, including the external OpenShift route and all required citation IDs. Physical serving hardware was not independently verified. The 8B CPU configuration remains unqualified. Larger models and Mac-hosted compatible APIs are configurable, not certified by these tests.

The temporary validation release and namespace have been deleted. The immutable image lock is `releases/0.1.0-rc.3-images.yaml`; see the model configuration guide and sanitized CPU validation evidence.

The public source is ready for Level 1 community review, with `work-in-progress` status. Remaining decisions include supported Red Hat AI evidence, recommendation review, image access and maintenance/organizational ownership; see [reviewer checklist](../reviewer-checklist.md). Later redhat.com publication has separate requirements. Generated wording still requires expert review. This is a self-deployed GitHub QuickStart, not a maintained hosted demo.
