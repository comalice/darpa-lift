# AERO-0002 Blown Wing Special Case

This experiment screens a blended-wing-body powered-lift concept using blown flaps or directed jets for VTOL stages and opened gates for forward flight.

## Question

Can a BWB blown-wing concept plausibly satisfy loaded VTOL and forward-flight constraints without immediately failing mass, score, or powered-lift feasibility screens?

## Run

```sh
make aero-0002
```

## Files

- `metadata.json`: experiment metadata and traceability.
- `params_snapshot.csv`: parameter values used by this experiment.
- `assumptions.md`: modeling assumptions and limitations.
- `candidates.csv`: BWB blown-wing candidates.
- `run.py`: stdlib-only powered-lift screening model.
- `results.csv`: generated screening results.
- `report.md`: generated experiment report.
- `decision.md`: human-maintained decision record.

## Scope

This is not CFD and not a duct/jet design model. It is a coarse special-case screen that keeps blown-wing concepts separate from rotor-disk sizing assumptions.
