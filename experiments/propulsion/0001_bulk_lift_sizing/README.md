# PROP-0001 Bulk Lift Sizing

This experiment estimates bulk vertical-lift requirements for coarse architecture screening.

## Question

What rotor count and diameter combinations plausibly provide enough loaded VTOL thrust margin for the initial payload and aircraft mass targets?

## Run

```sh
make propulsion-0001
```

## Files

- `metadata.json`: experiment metadata and traceability.
- `params_snapshot.csv`: parameter values used by this experiment.
- `assumptions.md`: modeling assumptions and limitations.
- `candidates.csv`: rotor/propulsion layout candidates.
- `run.py`: stdlib-only bulk lift sizing model.
- `results.csv`: generated sizing results.
- `report.md`: generated experiment report.
- `decision.md`: human-maintained decision record.

## Scope

This is not a detailed propeller or motor model. It uses actuator-disk momentum theory and simple climb-power estimates to identify plausible and implausible lift-system scales.
