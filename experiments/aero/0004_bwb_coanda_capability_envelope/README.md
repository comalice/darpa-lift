# AERO-0004 BWB Coanda Capability Envelope

Experiment ID: `AERO-0004`

## Question

If Coanda/slot/flap powered lift is used only for ascent, descent, payload-deposit, and landing-control segments while the BWB carries cruise aerodynamically, do electric ducted fan or Jet-A flow-source branches leave enough aircraft mass budget to remain plausible?

## Run

```sh
make aero-0004
```

## Files

- `metadata.json`: experiment metadata and traceability.
- `params_snapshot.csv`: parameter values used by this experiment.
- `assumptions.md`: modeling assumptions and limitations.
- `candidates.csv`: split-mode BWB/Coanda powertrain and lift-loading cases.
- `run.py`: stdlib-only coarse split-mode mission and mass model.
- `results.csv`: generated screening results.
- `report.md`: generated experiment report.
- `decision.md`: human-maintained decision record.

## Scope

This is a coarse capability-envelope screen. It ignores detailed plenum, duct, hot-section heat resistance, slot attachment, and structural packaging penalties so that EDF and Jet-A source options can be compared before deeper geometry work.
