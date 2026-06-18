# ARCH-0002 Coarse Architecture Triage

This experiment applies the generic mission-profile harness to architecture-level reject/defer/advance decisions.

It is intentionally coarse. The purpose is to eliminate branches that do not fit current DARPA LIFT mission needs before spending effort on branch-specific power scaling.

## Inputs

- `cases.csv`: open architecture/powertrain cases from the common mission harness.
- `powertrain_catalog.csv`: catalog-backed energy carrier, source, distribution, and duct/thermal mass terms.
- `sweep_axes.csv`: payload, aircraft weight, reserve fraction, and cruise-speed sweep axes.
- `evidence_gates.csv`: downstream evidence gates from targeted subsystem experiments.
- `params_snapshot.csv`: mission timing, distance, mass, payload, and scoring gates.

## Outputs

- `baseline_results.csv`: baseline harness evaluation.
- `sweep_results.csv`: full sweep output.
- `sweep_summary.csv`: per-case sweep summary.
- `triage_decisions.csv`: coarse architecture decisions.
- `report.md`: human-readable report.

## Use

Run with:

```bash
make architecture-0002
```
