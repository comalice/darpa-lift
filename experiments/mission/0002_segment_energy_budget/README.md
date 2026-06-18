# MSN-0002 Segment Energy Budget

This experiment adds coarse segment energy estimates to the mission candidates from `MSN-0001`.

## Question

Which architecture families remain plausible when segment power, energy reserve, and energy-storage mass pressure are included?

## Run

```sh
make mission-0002
```

## Files

- `metadata.json`: experiment metadata and traceability.
- `params_snapshot.csv`: parameter values used by this experiment.
- `assumptions.md`: modeling assumptions and limitations.
- `candidates.csv`: mission energy candidates.
- `run.py`: stdlib-only energy budget model.
- `results.csv`: generated energy results.
- `report.md`: generated experiment report.
- `decision.md`: human-maintained decision record.

## Scope

This is an energy and mass-pressure screen. It does not replace motor/prop, battery, fuel, thermal, or controls modeling.
