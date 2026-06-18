# MSN-0001 Segment Time Budget

This experiment combines architecture, propulsion, aero, and optional BWB branches into one coarse segment-level mission screen.

## Question

Which architecture families can plausibly complete the full DARPA LIFT mission within 30 minutes while preserving scoring ratio and operational margin?

## Run

```sh
make mission-0001
```

## Files

- `metadata.json`: experiment metadata and traceability.
- `params_snapshot.csv`: parameter values used by this experiment.
- `assumptions.md`: modeling assumptions and limitations.
- `candidates.csv`: mission-level candidate configurations.
- `run.py`: stdlib-only segment timing and score model.
- `results.csv`: generated mission results.
- `report.md`: generated experiment report.
- `decision.md`: human-maintained decision record.

## Scope

This is a timing, mass, and score screen. It does not replace detailed propulsion, aero, controls, or payload-release modeling.
