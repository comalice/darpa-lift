# AERO-0001 Wing Cruise Trade

This experiment screens whether wing-borne cruise is plausibly worth the added aircraft mass for the DARPA LIFT mission.

## Question

Does a wing reduce loaded/unloaded cruise power enough to justify its mass penalty and added integration risk?

## Run

```sh
make aero-0001
```

## Files

- `metadata.json`: experiment metadata and traceability.
- `params_snapshot.csv`: parameter values used by this experiment.
- `assumptions.md`: modeling assumptions and limitations.
- `candidates.csv`: wing/cruise candidates.
- `run.py`: stdlib-only wing cruise trade model.
- `results.csv`: generated trade results.
- `report.md`: generated experiment report.
- `decision.md`: human-maintained decision record.

## Scope

This is not CFD. It is a first-pass lift/drag and score-impact model for deciding whether winged concepts deserve deeper aero and structures work.
