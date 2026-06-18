PYTHON := .venv/bin/python

.PHONY: venv rollup requirements-rollup experiments architecture-0001

.venv/bin/python:
	python3 -m venv .venv

venv: .venv/bin/python

requirements-rollup: .venv/bin/python
	$(PYTHON) docs/scripts/generate_requirements_rollup.py

rollup: requirements-rollup

architecture-0001: .venv/bin/python
	$(PYTHON) experiments/architecture/0001_initial_screening/run.py

experiments: architecture-0001
