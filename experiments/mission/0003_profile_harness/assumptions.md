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
- Energy carrier mass uses the referenced catalog model's usable/effective specific energy.
- Source mass is sized from peak mission segment power and catalog useful specific power.
- Distribution and thermal/duct masses are fixed-plus-peak-power terms from the catalog model.

## Sweep Model

- Sweep axes are payload, aircraft weight, reserve fraction, and cruise-speed scale.
- Loaded powered-lift segment powers scale linearly with loaded gross weight.
- Unloaded powered-lift segment powers scale linearly with unloaded gross weight.
- Cruise powers scale with gross weight^0.6 and cruise speed^3.
- Phase times, ascent/descent distances, and payload-deposit time remain fixed in the sweep except cruise time, which follows cruise speed.

## Known Limitations

- No wind, gust, or lane-keeping energy increment.
- No turn geometry or geofence path model.
- No transition dynamics.
- No payload-release mechanics or ground-contact interlock model.
- Catalog rows are still coarse and should be replaced by vendor/component evidence as it becomes available.
- Sweep power scaling is a proxy for propulsion and drag model changes, not a substitute for branch-specific aerodynamics.

Use this harness as a common mission gate before deeper subsystem-specific experiments.
