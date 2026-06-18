# ARCH-0001 Initial Architecture Screening

This experiment screens broad aircraft architectures against DARPA LIFT mission and scoring constraints using a coarse, transparent model.

## Question

Which architecture classes are plausible enough to justify deeper subsystem analysis?

## Run

```sh
make architecture-0001
```

## Files

- `metadata.json`: experiment metadata and traceability.
- `params_snapshot.csv`: parameter values used for this experiment.
- `assumptions.md`: modeling assumptions and limitations.
- `candidates.csv`: architecture candidates and coarse estimates.
- `run.py`: stdlib-only scoring/timing model.
- `results.csv`: generated model results.
- `report.md`: generated experiment report.
- `decision.md`: human-maintained decision record.

## Scope

This model is not an aero or propulsion simulation. It is a first screening pass over mass, score, timing, feasibility flags, and qualitative risk.
