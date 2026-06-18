# AERO-0005 Report

This experiment refines the deferred BWB/Coanda Jet-A cases with a lightweight fluid-power model.

## Summary

| candidate_id | name | pass_count | defer_count | fail_count | best_scenario_id | best_source_power_multiplier | best_total_powertrain_mass_lb | best_non_powertrain_mass_budget_lb | best_total_pressure_kpa | gate_decision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FLD-001 | jet_optimistic_lift_fluid_path | 0 | 0 | 6 | FPS-001 | 1.65 | 40.50 | 9.50 | 13.1 | fail |
| FLD-002 | jet_high_lift_benefit_fluid_path | 0 | 0 | 6 | FPS-001 | 1.65 | 33.80 | 16.20 | 13.1 | fail |

## Scenario Results

| id | loaded_peak_jet_power_kw | loaded_source_power_kw | source_power_multiplier | slot_mach | slot_height_in | total_pressure_kpa | fuel_mass_lb | source_mass_lb | duct_plenum_mass_lb | thermal_mass_lb | total_powertrain_mass_lb | non_powertrain_mass_budget_lb | recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FLD-001-FPS-001 | 40.8 | 67.2 | 1.65 | 0.35 | 0.498 | 13.1 | 10.65 | 21.17 | 3.15 | 0.53 | 40.50 | 9.50 | fail |
| FLD-001-FPS-002 | 40.8 | 67.2 | 1.65 | 0.52 | 0.148 | 29.4 | 10.65 | 21.17 | 3.22 | 0.53 | 40.57 | 9.43 | fail |
| FLD-001-FPS-003 | 40.8 | 128.7 | 3.15 | 0.52 | 0.148 | 51.3 | 19.26 | 40.53 | 6.40 | 3.07 | 74.26 | -24.26 | fail |
| FLD-001-FPS-004 | 40.8 | 128.7 | 3.15 | 0.70 | 0.062 | 91.2 | 19.26 | 40.53 | 6.87 | 3.07 | 74.73 | -24.73 | fail |
| FLD-001-FPS-005 | 40.8 | 235.0 | 5.76 | 0.52 | 0.148 | 82.2 | 34.14 | 74.02 | 11.75 | 9.71 | 134.61 | -84.61 | fail |
| FLD-001-FPS-006 | 40.8 | 235.0 | 5.76 | 0.70 | 0.062 | 146.2 | 34.14 | 74.02 | 13.38 | 9.71 | 136.25 | -86.25 | fail |
| FLD-002-FPS-001 | 37.0 | 60.9 | 1.65 | 0.35 | 0.452 | 13.1 | 8.37 | 16.80 | 3.15 | 0.48 | 33.80 | 16.20 | fail |
| FLD-002-FPS-002 | 37.0 | 60.9 | 1.65 | 0.52 | 0.134 | 29.4 | 8.37 | 16.80 | 3.22 | 0.48 | 33.86 | 16.14 | fail |
| FLD-002-FPS-003 | 37.0 | 116.7 | 3.15 | 0.52 | 0.134 | 51.3 | 15.10 | 32.15 | 6.40 | 2.79 | 61.44 | -11.44 | fail |
| FLD-002-FPS-004 | 37.0 | 116.7 | 3.15 | 0.70 | 0.056 | 91.2 | 15.10 | 32.15 | 6.87 | 2.79 | 61.91 | -11.91 | fail |
| FLD-002-FPS-005 | 37.0 | 213.1 | 5.76 | 0.52 | 0.134 | 82.2 | 26.74 | 58.72 | 11.75 | 8.80 | 111.01 | -61.01 | fail |
| FLD-002-FPS-006 | 37.0 | 213.1 | 5.76 | 0.70 | 0.056 | 146.2 | 26.74 | 58.72 | 13.38 | 8.80 | 112.64 | -62.64 | fail |

## Interpretation

The AERO-0004 powered-lift power is treated as slot jet kinetic power. Source power is then recomputed from slot dynamic pressure, discharge coefficient, duct/manifold losses, and delivery efficiency.
Even low-loss scenarios require source power materially above jet kinetic power because the source must supply both jet dynamic pressure and installation losses.
In these cases, explicit fluid losses drive source mass, fuel mass, duct/plenum mass, and thermal allowance high enough that no deferred Jet-A BWB/Coanda case passes the 20 lb non-powertrain budget gate.

## Follow-On Work

- Feed this gate back into ARCH-0002 before assigning BWB/Coanda branch-specific scaling work.
- Only reopen BWB/Coanda if component evidence shows much higher useful source specific power or a lower required slot jet kinetic power than AERO-0004 assumed.
- Start branch-specific power scaling on the compound/direct-shaft branch unless new BWB/Coanda evidence appears.