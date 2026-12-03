.PHONY: test chart-check
PYTHON ?= .venv/bin/python
test:
	$(PYTHON) -m pytest -q
chart-check:
	helm lint chart --set model.endpoint=https://example.invalid/v1 --set model.name=test --set model.existingSecret=test --set images.agent=example.invalid/agent:test --set images.tools=example.invalid/tools:test --set images.ui=example.invalid/ui:test
