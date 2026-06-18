# AERO-0005 BWB Coanda Fluid Power Gate

This experiment refines the deferred Jet-A BWB/Coanda cases from `AERO-0004` with a lightweight slot/duct/plenum fluid-power model.

The goal is not CFD. The goal is to replace arbitrary duct and thermal penalties with first-order conservation of mass, momentum, pressure, and energy.

## Inputs

- `candidates.csv`: deferred Jet-A BWB/Coanda cases derived from `AERO-0004`.
- `flow_path_scenarios.csv`: slot velocity, discharge, duct loss, delivery efficiency, and mass assumptions.
- `params_snapshot.csv`: payload, tracker, and mass gate values.

## Outputs

- `results.csv`: scenario-level fluid-power and mass results.
- `summary.csv`: per-candidate pass/defer/fail gate decision.
- `report.md`: human-readable findings.

Run with:

```bash
make aero-0005
```
