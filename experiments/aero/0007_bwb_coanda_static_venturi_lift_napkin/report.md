# AERO-0007 Report

Static P1000-PRO BWB/Coanda venturi-lift napkin check.

## Key References

- P1000-PRO direct catalog thrust: `247.3 lb`. This is a reference only; it is not added to mixed slot momentum.
- Minimum-payload gross lift target: `162.44 lb`.
- Stretch-payload gross lift target: `252.44 lb`.
- P1000-PRO engine mass: `24.25 lb`.
- P1000-PRO full-throttle fuel burn: `5.11 lb/min`.

## Sweep Results

| id | entrainment_ratio | wetted_flap_area_ft2 | mixed_mach | slot_height_in | momentum_lift_lb | suction_lift_lb | combined_lift_lb | lift_margin_stretch_lb | recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NAP-001 | 0.00 | 15.0 | 1.74 | 0.032 | 229.0 | 0.0 | 229.0 | -23.5 | fail_slot_flow |
| NAP-002 | 1.00 | 20.0 | 1.13 | 0.098 | 234.6 | 8.9 | 243.5 | -9.0 | fail_slot_flow |
| NAP-003 | 4.00 | 30.0 | 0.69 | 0.401 | 383.1 | 80.0 | 463.1 | 210.7 | physically_interesting |
| NAP-004 | 6.00 | 40.0 | 0.56 | 0.573 | 465.3 | 202.5 | 667.8 | 415.3 | physically_interesting |
| NAP-005 | 8.00 | 60.0 | 0.48 | 0.743 | 538.3 | 616.3 | 1154.6 | 902.2 | stretch_only_with_wild_entrainment |

## Interpretation

You are not insane: a single P1000-PRO is already close to the stretch gross-lift target on direct static thrust alone, and it exceeds the minimum-payload gross-lift target.

The hard part is not raw turbine power. The hard part is turning hot, high-speed turbine exhaust into attached, controllable, distributed low-speed lift without unacceptable slot Mach number, losses, thermal damage, pitching moment, ingestion, or ground-effect instability.

The best napkin point is `NAP-005` with `1154.6 lb` combined lift, but it relies on `8.00` entrainment ratio and `0.65` suction coefficient.

This result is enough to reopen BWB/Coanda as a static-lift/ejector problem, not as the previous low-speed forward-flight circulation-control problem.
