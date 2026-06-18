# AERO-0006 Report

This experiment uses the reusable JetCat PRO turbine catalog and a lightweight Coanda lift-benefit model to test whether real turbine source characteristics rescue the BWB/Coanda branch.

## Summary

| candidate_id | scenario_turbine_points | pass_count | defer_count | fail_count | best_turbine_model | best_scenario_id | best_loaded_c_mu | best_loaded_cl_required | best_non_powertrain_mass_budget_lb | gate_decision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BWB-JTC-001 | 35 | 0 | 0 | 35 | P190-PRO-S | BEN-005 | 0.07 | 4.14 | 37.33 | fail |

## Results

| scenario_id | turbine_model | powered_lift_speed_kt | speed_qualifies | lift_gain_factor | loaded_cl_required | loaded_c_mu | loaded_source_power_kw | engine_count | total_system_mass_lb | non_powertrain_mass_budget_lb | recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BEN-001 | P190-PRO-S | 7.5 | true | 8.0 | 29.46 | 3.43 | 30.92 | 1 | 19.96 | 30.04 | fail |
| BEN-001 | P250-PRO-S-V2 | 7.5 | true | 8.0 | 29.46 | 3.43 | 30.92 | 1 | 21.87 | 28.13 | fail |
| BEN-001 | P350-PRO-S | 7.5 | true | 8.0 | 29.46 | 3.43 | 30.92 | 1 | 24.01 | 25.99 | fail |
| BEN-001 | P400-PRO-LN | 7.5 | true | 8.0 | 29.46 | 3.43 | 30.92 | 1 | 26.54 | 23.46 | fail |
| BEN-001 | P500-PRO-S | 7.5 | true | 8.0 | 29.46 | 3.43 | 30.92 | 1 | 29.36 | 20.64 | fail |
| BEN-001 | P550-PRO-S | 7.5 | true | 8.0 | 29.46 | 3.43 | 30.92 | 1 | 28.58 | 21.42 | fail |
| BEN-001 | P1000-PRO | 7.5 | true | 8.0 | 29.46 | 3.43 | 30.92 | 1 | 40.07 | 9.93 | fail |
| BEN-002 | P190-PRO-S | 7.5 | true | 12.0 | 29.46 | 2.20 | 10.51 | 1 | 14.42 | 35.58 | fail |
| BEN-002 | P250-PRO-S-V2 | 7.5 | true | 12.0 | 29.46 | 2.20 | 10.51 | 1 | 15.64 | 34.36 | fail |
| BEN-002 | P350-PRO-S | 7.5 | true | 12.0 | 29.46 | 2.20 | 10.51 | 1 | 17.51 | 32.49 | fail |
| BEN-002 | P400-PRO-LN | 7.5 | true | 12.0 | 29.46 | 2.20 | 10.51 | 1 | 20.01 | 29.99 | fail |
| BEN-002 | P500-PRO-S | 7.5 | true | 12.0 | 29.46 | 2.20 | 10.51 | 1 | 22.95 | 27.05 | fail |
| BEN-002 | P550-PRO-S | 7.5 | true | 12.0 | 29.46 | 2.20 | 10.51 | 1 | 22.58 | 27.42 | fail |
| BEN-002 | P1000-PRO | 7.5 | true | 12.0 | 29.46 | 2.20 | 10.51 | 1 | 34.50 | 15.50 | fail |
| BEN-003 | P190-PRO-S | 10.5 | true | 16.0 | 15.03 | 0.75 | 5.55 | 1 | 13.11 | 36.89 | fail |
| BEN-003 | P250-PRO-S-V2 | 10.5 | true | 16.0 | 15.03 | 0.75 | 5.55 | 1 | 14.16 | 35.84 | fail |
| BEN-003 | P350-PRO-S | 10.5 | true | 16.0 | 15.03 | 0.75 | 5.55 | 1 | 15.97 | 34.03 | fail |
| BEN-003 | P400-PRO-LN | 10.5 | true | 16.0 | 15.03 | 0.75 | 5.55 | 1 | 18.46 | 31.54 | fail |
| BEN-003 | P500-PRO-S | 10.5 | true | 16.0 | 15.03 | 0.75 | 5.55 | 1 | 21.43 | 28.57 | fail |
| BEN-003 | P550-PRO-S | 10.5 | true | 16.0 | 15.03 | 0.75 | 5.55 | 1 | 21.16 | 28.84 | fail |
| BEN-003 | P1000-PRO | 10.5 | true | 16.0 | 15.03 | 0.75 | 5.55 | 1 | 33.19 | 16.81 | fail |
| BEN-004 | P190-PRO-S | 15.0 | false | 12.0 | 7.36 | 0.41 | 14.91 | 1 | 17.55 | 32.45 | fail |
| BEN-004 | P250-PRO-S-V2 | 15.0 | false | 12.0 | 7.36 | 0.41 | 14.91 | 1 | 18.90 | 31.10 | fail |
| BEN-004 | P350-PRO-S | 15.0 | false | 12.0 | 7.36 | 0.41 | 14.91 | 1 | 20.82 | 29.18 | fail |
| BEN-004 | P400-PRO-LN | 15.0 | false | 12.0 | 7.36 | 0.41 | 14.91 | 1 | 23.33 | 26.67 | fail |
| BEN-004 | P500-PRO-S | 15.0 | false | 12.0 | 7.36 | 0.41 | 14.91 | 1 | 26.25 | 23.75 | fail |
| BEN-004 | P550-PRO-S | 15.0 | false | 12.0 | 7.36 | 0.41 | 14.91 | 1 | 25.80 | 24.20 | fail |
| BEN-004 | P1000-PRO | 15.0 | false | 12.0 | 7.36 | 0.41 | 14.91 | 1 | 37.65 | 12.35 | fail |
| BEN-005 | P190-PRO-S | 20.0 | false | 16.0 | 4.14 | 0.07 | 1.91 | 1 | 12.67 | 37.33 | fail |
| BEN-005 | P250-PRO-S-V2 | 20.0 | false | 16.0 | 4.14 | 0.07 | 1.91 | 1 | 13.60 | 36.40 | fail |
| BEN-005 | P350-PRO-S | 20.0 | false | 16.0 | 4.14 | 0.07 | 1.91 | 1 | 15.36 | 34.64 | fail |
| BEN-005 | P400-PRO-LN | 20.0 | false | 16.0 | 4.14 | 0.07 | 1.91 | 1 | 17.84 | 32.16 | fail |
| BEN-005 | P500-PRO-S | 20.0 | false | 16.0 | 4.14 | 0.07 | 1.91 | 1 | 20.84 | 29.16 | fail |
| BEN-005 | P550-PRO-S | 20.0 | false | 16.0 | 4.14 | 0.07 | 1.91 | 1 | 20.63 | 29.37 | fail |
| BEN-005 | P1000-PRO | 20.0 | false | 16.0 | 4.14 | 0.07 | 1.91 | 1 | 32.74 | 17.26 | fail |

## Interpretation

JetCat turbine source power density is not the limiting factor in this gate. The limiting factor is the low-speed lift requirement imposed by the loaded ascent/deposit distance constraint.
At mission-compatible powered-lift speeds, the BWB needs implausibly high total lift coefficient and momentum coefficient even under optimistic Coanda lift-gain assumptions.
Scenarios that reduce the required coefficient by flying faster violate the loaded ascent distance gate, so they do not rescue the architecture for this mission.

## Follow-On Work

- Keep the JetCat catalog for future turbine-backed source modeling.
- Treat BWB/Coanda as rejected for near-term branch-specific scaling unless new evidence shows attainable low-speed circulation-control coefficients under the mission distance gates.
- Proceed to branch-specific power scaling for the compound/direct-shaft architecture.