PYTHON := .venv/bin/python

.PHONY: venv rollup requirements-rollup experiments low-fidelity-smoke architecture-0001 architecture-0002 propulsion-0001 aero-0001 aero-0002 aero-0003 aero-0004 aero-0005 aero-0006 aero-0007 mission-0001 mission-0002 mission-0003 energy-0001 energy-0002

.venv/bin/python:
	python3 -m venv .venv

venv: .venv/bin/python

requirements-rollup: .venv/bin/python
	$(PYTHON) docs/scripts/generate_requirements_rollup.py

rollup: requirements-rollup

architecture-0001: .venv/bin/python
	$(PYTHON) experiments/architecture/0001_initial_screening/run.py

architecture-0002: .venv/bin/python
	$(PYTHON) experiments/architecture/0002_coarse_architecture_triage/run.py

propulsion-0001: .venv/bin/python
	$(PYTHON) experiments/propulsion/0001_bulk_lift_sizing/run.py

aero-0001: .venv/bin/python
	$(PYTHON) experiments/aero/0001_wing_cruise_trade/run.py

aero-0002: .venv/bin/python
	$(PYTHON) experiments/aero/0002_blown_wing_special_case/run.py

aero-0003: .venv/bin/python
	$(PYTHON) experiments/aero/0003_powered_lift_low_order/run.py

aero-0004: .venv/bin/python
	$(PYTHON) experiments/aero/0004_bwb_coanda_capability_envelope/run.py

aero-0005: .venv/bin/python
	$(PYTHON) experiments/aero/0005_bwb_coanda_fluid_power_gate/run.py

aero-0006: .venv/bin/python
	$(PYTHON) experiments/aero/0006_bwb_coanda_jetcat_lift_benefit_gate/run.py

aero-0007: .venv/bin/python
	$(PYTHON) experiments/aero/0007_bwb_coanda_static_venturi_lift_napkin/run.py

mission-0001: .venv/bin/python
	$(PYTHON) experiments/mission/0001_segment_time_budget/run.py

mission-0002: .venv/bin/python
	$(PYTHON) experiments/mission/0002_segment_energy_budget/run.py

mission-0003: .venv/bin/python
	$(PYTHON) experiments/mission/0003_profile_harness/run.py

energy-0001: .venv/bin/python
	$(PYTHON) experiments/energy/0001_energy_storage_trade/run.py

energy-0002: .venv/bin/python
	$(PYTHON) experiments/energy/0002_powertrain_propulsor_matrix/run.py

experiments: architecture-0001 architecture-0002 propulsion-0001 aero-0001 aero-0002 aero-0003 aero-0004 aero-0005 aero-0006 aero-0007 mission-0001 mission-0002 mission-0003 energy-0001 energy-0002

low-fidelity-smoke: .venv/bin/python
	$(PYTHON) -m analysis.blended.run_pipeline --run-id smoke
	$(PYTHON) -m analysis.bwb.run_pipeline --run-id smoke
