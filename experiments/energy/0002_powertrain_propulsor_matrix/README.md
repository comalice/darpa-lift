# Powertrain Propulsor Matrix

Experiment ID: `ENERGY-0002`

## Purpose

Eliminate powertrain and propulsor paths that do not make sense early, before investing in detailed vendor catalogs or geometry.

## Question

Across all current aircraft branches, which all-electric, fuel/electric hybrid, and fuel-only powertrain plus propulsor combinations are mass-feasible and physically credible enough for follow-on work?

## Files

- `metadata.json`: experiment metadata and traceability.
- `params_snapshot.csv`: parameter snapshot used by the run.
- `assumptions.md`: modeling assumptions and known limitations.
- `mission_demands.csv`: all `MSN-0002` branch energy and peak-power demands.
- `power_architectures.csv`: energy carrier and conversion assumptions.
- `propulsor_architectures.csv`: motor, propeller, shaft, jet, duct, and blown-slot assumptions.
- `compatibility.csv`: explicit branch/power/propulsor compatibility gates.
- `run.py`: stdlib-only coarse matrix model.
- `results.csv`: generated full matrix results.
- `branch_summary.csv`: generated best non-rejected option by branch.
- `report.md`: generated markdown report.
- `decision.md`: decision record and follow-on work.

## Run

```sh
make energy-0002
```
