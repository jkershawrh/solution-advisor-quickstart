# Solution Advisor QuickStart

Build a grounded solution-advisor workflow on Red Hat OpenShift, with Intel Xeon CPU inference as the reference configuration.

**Status: initial extraction; not yet release-ready or live-certified.**

A fictional workload request passes through two model calls and three catalog tools:

Request → extract requirements → Intel hardware lookup → OpenShift capability lookup → architecture pattern → draft solution brief.

This is a fixed LangGraph workflow. The model does not autonomously select tools. Catalogs are bundled illustrative data, not live infrastructure discovery or validated customer sizing.

## Repository ownership

- `services/`: standalone application, tool service, and browser UI.
- `deploy/openshift/`: imported manifests, currently reference assets pending release hardening. Do not deploy as a supported release yet.
- `docs/quickstart-plan.md`: scope, learner journey, and release gates.
- `docs/provenance.md`: extraction source and limitations.

Launchpad provisioning, credentials, and certification remain outside this repository. Triforce and the existing Intel 201 lab are not modified.

## Development

Use Python 3.11 or newer. Create a virtual environment and install the agent and tools requirements, plus pytest. Configure the endpoint and authorized model using `.env.example`; never commit actual credentials.

Run the tools service with `python services/solution-tools/server.py` and the agent from its directory with `python agent.py`. Export environment variables first. The browser UI requires the nginx proxy described in its Containerfile.

Run agent checks with `python -m pytest services/solution-agent/tests`.

## Current boundaries

No local model-serving hardware is provisioned by this app. The model endpoint is external. CPU execution must be established by endpoint evidence, not inferred from a model name. Recommendations require review before customer use.
