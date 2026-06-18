PYTHON := .venv/bin/python

.PHONY: venv rollup requirements-rollup

.venv/bin/python:
	python3 -m venv .venv

venv: .venv/bin/python

requirements-rollup: .venv/bin/python
	$(PYTHON) docs/scripts/generate_requirements_rollup.py

rollup: requirements-rollup
