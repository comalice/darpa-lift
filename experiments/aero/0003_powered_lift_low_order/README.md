# AERO-0003 Low-Order Powered Lift

This experiment is a bounded follow-on to `AERO-0002` for the BWB blown-wing idea.

## Question

If we replace the placeholder effective blown CL with a coarse fan/jet/flap model, does the BWB powered-lift idea still look plausible enough to keep in the deferred architecture set?

## Run

```sh
make aero-0003
```

## Files

- `metadata.json`: experiment metadata and traceability.
- `params_snapshot.csv`: parameter values used by this experiment.
- `assumptions.md`: modeling assumptions and limitations.
- `candidates.csv`: powered-lift candidates.
- `run.py`: stdlib-only low-order powered-lift model.
- `results.csv`: generated screening results.
- `report.md`: generated experiment report.
- `decision.md`: human-maintained decision record.

## Scope

This is still not CFD and not a detailed duct/fan/flap model. It is only a sanity check before deciding whether to spend more effort on the BWB blown-wing idea.
