# Assumptions

## Source Mission Profile

The harness encodes the documented mission profile from `docs/design_requirements` and `docs/design_parameters.csv`:

- 4 nmi loaded segment.
- payload deposit with mission clock running.
- 1 nmi unloaded return segment.
- 30 min mission time limit and 25 min objective.
- loaded ascent/descent within 0.5 nmi.
- unloaded ascent/descent within 0.2 nmi.
- aircraft competition weight below 55 lb.
- minimum payload of 110 lb.
- payload-to-aircraft-weight objective of 4.0.

## Candidate Inputs

Phase time allocations, cruise speeds, and phase powers are candidate inputs because the docs define the overall mission and distance limits but do not prescribe exact phase budgets.

## Energy Model

- Segment energy is `power_kw * time_min / 60`.
- Total required energy is mission energy plus a candidate reserve fraction.
- Energy carrier mass uses a candidate usable/effective specific energy value.
- Total powertrain mass is energy carrier mass plus candidate fixed/installed powertrain mass.

## Known Limitations

- No wind, gust, or lane-keeping energy increment.
- No turn geometry or geofence path model.
- No transition dynamics.
- No payload-release mechanics or ground-contact interlock model.
- No internal component catalog mass model; fixed/installed powertrain mass is provided by each candidate row or a source experiment.

Use this harness as a common mission gate before deeper subsystem-specific experiments.
