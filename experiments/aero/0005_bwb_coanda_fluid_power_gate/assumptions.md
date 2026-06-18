# Assumptions

## Fluid Model

- AERO-0004 powered-lift power is treated as required slot jet kinetic power.
- Jet kinetic power is `0.5 * mdot * V^2`.
- Jet momentum flux is `mdot * V`.
- Slot dynamic pressure is `0.5 * rho * V^2`.
- Required total pressure is dynamic pressure times discharge and duct/manifold coefficients.
- Source power is `total_pressure * volume_flow / delivery_efficiency`.

## Mass Model

- Source mass is sized from peak fluid source power and catalog useful source specific power.
- Fuel mass is sized from source energy with a 20 percent reserve and fuel-to-source efficiency.
- Duct/plenum mass is a wetted-area estimate with a pressure multiplier.
- Thermal mass scales with peak waste power between source power and jet kinetic power.

## Gate Policy

- Fail if slot Mach is at least 0.75.
- Fail if required total pressure is above 60 kPa.
- Fail if slot height is below 0.03 in or above 1.0 in.
- Fail if remaining non-powertrain aircraft budget is below 20 lb.
- Pass if remaining non-powertrain aircraft budget is at least 25 lb, slot Mach is at most 0.65, and pressure is at most 35 kPa.
- Otherwise defer.

## Known Limits

- The model does not predict Coanda attachment or lift augmentation directly.
- It assumes the AERO-0004 useful lift-loading target is already valid.
- It does not model hot-gas material compatibility, acoustic limits, or detailed nozzle geometry.
- It is intended as a coarse architecture gate before branch-specific scaling.
