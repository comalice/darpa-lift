# ARCH-0002 Report

Coarse architecture triage using the generic mission-profile harness, catalog-backed powertrain masses, and a payload/weight/reserve/speed sweep.

## Triage Decisions

| id | name | evidence_ref | evidence_gate | baseline_recommendation | retain_count | reject_count | triage_decision | next_action |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HAR-001 | compound_direct_shaft_reference |  |  | retain | 27 | 0 | advance | branch_specific_power_scaling |
| HAR-002 | lift_plus_cruise_advanced_battery |  |  | reject | 0 | 57 | reject | stop_architecture_work |
| HAR-003 | tiltrotor_deferred_reference |  |  | defer | 0 | 59 | reject | stop_architecture_work |
| HAR-004 | bwb_coanda_jet_optimistic | AERO-0005;AERO-0006 | fail | defer | 4 | 20 | reject | stop_architecture_work |

## Baseline Mission Results

| id | name | score_payload_to_weight | total_time_min | peak_power_kw | total_powertrain_mass_lb | non_energy_mass_budget_lb | risk_score | recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HAR-001 | compound_direct_shaft_reference | 4.05 | 18.43 | 18.9 | 21.55 | 28.45 | 6 | retain |
| HAR-002 | lift_plus_cruise_advanced_battery | 4.05 | 17.93 | 19.8 | 31.24 | 18.76 | 7 | reject |
| HAR-003 | tiltrotor_deferred_reference | 3.89 | 16.26 | 19.4 | 31.81 | 20.19 | 7 | defer |
| HAR-004 | bwb_coanda_jet_optimistic | 4.05 | 17.69 | 40.8 | 27.11 | 22.89 | 9 | defer |

## Sweep Summary

| base_case_id | retain_count | defer_count | reject_count | max_payload_retained_lb | max_payload_non_rejected_lb | best_200lb_recommendation | best_200lb_non_powertrain_budget_lb |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HAR-001 | 27 | 108 | 0 | 220 | 220 | retain | 28.75 |
| HAR-002 | 0 | 78 | 57 | 0 | 220 | defer | 24.74 |
| HAR-003 | 0 | 76 | 59 | 0 | 220 | defer | 24.21 |
| HAR-004 | 4 | 111 | 20 | 220 | 220 | defer | 27.58 |

## Decision Counts

- Advance: 1
- Defer: 0
- Reject: 3

## Interpretation

`advance` means the branch fits current coarse mission needs and should move to branch-specific power scaling.
`defer` means the branch is not eliminated, but retained cases rely on optimistic or unresolved physics.
`reject` means the branch does not fit current coarse needs at this granularity and should not receive branch-specific work now.

At this point, direct-shaft compound advances. Advanced-battery lift-plus-cruise, the current tiltrotor reference, and BWB/Coanda Jet-A are rejected for this triage round. BWB/Coanda is rejected because AERO-0005 shows explicit slot/duct/plenum fluid-power losses collapse the assumed-power case, and AERO-0006 shows JetCat-backed source power does not rescue the branch under the mission-compatible low-speed lift gates.

## Follow-On Work

- Start branch-specific power scaling with the advanced direct-shaft compound branch.
- Do not spend near-term branch-specific modeling effort on BWB/Coanda unless new evidence changes the attainable low-speed CL/C_mu, required slot jet kinetic power, source specific power, or flow-path losses.
- Do not spend near-term branch-specific modeling effort on advanced-battery lift-plus-cruise or the current tiltrotor reference unless new catalog evidence changes the mass budget.