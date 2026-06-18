# Energy Storage Trade

Experiment ID: `ENERGY-0001`

## Purpose

Compare coarse energy-system architectures against the winged, compound, and tiltrotor mission energy demands from `MSN-0002`.

## Question

Can any near-term energy-system architecture leave enough non-energy aircraft mass for a 200 lb payload mission attempt under the 55 lb DARPA aircraft weight limit?

## Files

- `metadata.json`: experiment metadata and traceability.
- `params_snapshot.csv`: parameter snapshot used for this run.
- `assumptions.md`: coarse model assumptions and limitations.
- `mission_demands.csv`: branch energy and peak-power demands copied from `MSN-0002` outputs.
- `energy_systems.csv`: candidate energy-system architecture assumptions.
- `run.py`: stdlib-only analysis script.
- `results.csv`: generated comparison table.
- `report.md`: generated markdown report.
- `decision.md`: decision record and follow-on work.

## Run

```sh
make energy-0001
```
