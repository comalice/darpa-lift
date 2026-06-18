# Assumptions

## Scope

This is a system-level energy architecture screen. It is not a detailed battery pack, engine, generator, thermal, fuel-system, or propulsion design.

The experiment intentionally starts from the winged, compound, and tiltrotor branches from `MSN-0002`. Pure multirotor and BWB powered-lift branches remain outside this trade because `MSN-0002` rejected them for energy and non-energy mass reasons.

## Demand Inputs

- `mission_energy_kwh` and `total_required_energy_kwh` are copied from `MSN-0002/results.csv`.
- `total_required_energy_kwh` includes the `MSN-0002` reserve fraction.
- `peak_power_kw` is copied from the largest segment power in `MSN-0002/candidates.csv` for each branch.
- Aircraft weight is kept at the candidate's `MSN-0002` value.

## Battery Model

- Battery-only architectures are sized by both usable energy and peak power.
- Battery mass is the larger of energy-required mass and power-required mass, plus fixed pack integration mass.
- Usable Wh/kg is pack-level usable energy, not cell-level nameplate energy.

## Series-Hybrid Model

- Series-hybrid architectures use fuel/primary energy for most mission energy and a battery buffer for peak power above generator output.
- Fuel/primary usable Wh/kg is effective bus energy after conversion losses.
- Generator mass is sized from generator output power and generator specific power.
- Buffer mass is sized from peak-power deficit sustained for a coarse duration.
- This model does not yet penalize acoustic signature, emissions, vibration, packaging, cooling, startup, throttle response, fuel slosh, or fire safety.

## Fuel-Cell Hybrid Model

- Fuel-cell hybrid is represented with the same series-hybrid math using lower effective specific power and larger fixed balance-of-plant mass.
- Hydrogen storage volume and certification issues are not modeled.

## Recommendation Bands

- `retain`: energy-system mass is at or below 25 lb, non-energy mass budget is at least 25 lb, and risk is not very high.
- `defer`: energy-system mass is at or below 30 lb and non-energy mass budget is at least 20 lb.
- `reject`: energy-system mass or remaining non-energy mass is outside the above bands.

These bands are coarse gates for follow-on experiments, not final design requirements.
