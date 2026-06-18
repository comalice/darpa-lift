# Assumptions

## Lift-Benefit Model

- Required lift coefficient is `W / (q_inf * S)`.
- Unblown/flapped lift coefficient is a scenario input.
- Blown lift increment is modeled as `Delta_CL = lift_gain_factor * C_mu`.
- Momentum coefficient is therefore `C_mu = Delta_CL / lift_gain_factor`.
- Required jet kinetic power is `Delta_CL * V_jet * q_inf * S / (2 * lift_gain_factor)`.

## Mission Constraint

- Powered-lift speed must not exceed the loaded ascent distance limit divided by loaded ascent time.
- Faster scenarios are included only to show why apparently feasible lift coefficients do not satisfy the mission distance gate.

## JetCat Catalog Use

- Engine mass, exhaust power, and full-load fuel flow come from `catalog/jetcat_pro_turbines.csv`.
- Fuel mass scales linearly with required source energy using full-load kg/kWh derived from the catalog row.
- Engine count is the ceiling of peak required source power divided by catalog exhaust power.

## Gates

- Fail if powered-lift speed violates the loaded ascent distance gate.
- Fail if loaded `C_mu > 0.30` or loaded `CL_required > 6.0`.
- Fail if slot Mach, pressure, slot height, engine count, or remaining mass budget are outside coarse bounds.
- Pass only if `C_mu <= 0.20`, `CL_required <= 4.0`, and remaining non-powertrain budget is at least 25 lb.

## Limits

- This remains a low-order circulation-control gate, not CFD.
- It does not validate Coanda attachment, detailed flap shape, thermal survivability, or transient controls.
- It is intended to decide whether BWB/Coanda deserves near-term branch-specific power scaling.
