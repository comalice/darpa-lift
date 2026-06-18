# Blended VTOL Low-Fidelity Model Method

Status: draft

This method defines the coarse analysis workflow for the blended winged VTOL branch. The goal is to produce simulation-grade coarse vehicle models, not final aircraft geometry.

## Purpose

The blended branch should prove whether a wing-assisted VTOL aircraft with approximately `10 x 34 in` propulsors can satisfy the LIFT mission at coarse fidelity before detailed aircraft design begins.

The model should be precise enough to support static checks, segment simulations, and whole-mission simulations. It should remain coarse enough to avoid committing to detailed structure, manufacturing geometry, final fasteners, wiring, plumbing, or final control implementation.

## Non-Goals

- Do not design final spars, ribs, skins, brackets, fasteners, or landing gear hardware.
- Do not optimize airfoils or final propeller blade geometry.
- Do not build a validated flight-dynamics model in this phase.
- Do not generate manufacturing-ready PicoGK geometry.
- Do not treat low-fidelity pass results as flight readiness evidence.

## Inputs

Primary inputs:

- `docs/design_parameters.csv`
- future `docs/derived_design_parameters.csv`
- branch-specific case files
- mission profile parameters
- experiment-specific `params_snapshot.csv`

The inputs should resolve into a single branch case file before geometry generation:

```text
resolved_case.json
```

The resolved case should include parameter IDs, values, units, sources, branch name, payload point, mission segment definitions, and required output metrics.

## PicoGK Role

PicoGK should generate coarse simulation geometry and geometry metrics. It should not decide whether the aircraft works.

The generator should consume `resolved_case.json` and emit:

- coarse outer envelope
- wing reference surface
- central body volume
- `10 x 34 in` propulsor disk locations
- propulsor thrust vectors
- boom or support corridors
- payload mass proxy
- payload attachment point
- landing/deposit stance envelope
- engine/source volume
- fuel volume
- avionics and tracker volumes
- CG markers
- center-of-lift or center-of-pressure markers
- spar/load-path corridors
- component keep-out volumes
- geometry metrics and manifest files

Generated geometry in this phase is simulation geometry, not manufacturing geometry.

## Required Static Checks

The blended branch should first pass static or quasi-static checks before segment simulation.

Required checks:

- propulsor disks fit without unacceptable overlap
- propulsor disks clear wing, payload, body, landing gear, and ground
- loaded gross weight has VTOL thrust margin
- unloaded gross weight has VTOL thrust margin
- hover control moment arms are plausible
- loaded CG is inside the coarse control envelope
- unloaded CG is inside the coarse control envelope
- fuel burn does not move CG outside the coarse control envelope
- payload release does not move CG outside the coarse control envelope
- wing loading is inside the selected band
- propulsor disk loading is inside the selected band
- payload attachment point is compatible with CG and deposit geometry
- major component placement does not require absurd ballast
- rough structure corridors exist for propulsor loads, wing loads, and payload loads

## Required Fluid And Aero Checks

Fluid analysis should stay low fidelity in this phase.

Required checks:

- wing lift and drag polar approximation
- loaded cruise lift coefficient
- unloaded cruise lift coefficient
- loaded cruise power estimate
- unloaded cruise power estimate
- rotor induced power estimate
- wing/propulsor interference flags
- payload drag sensitivity
- climb and descent power estimates
- control surface availability and coarse moment authority

## Segment Simulation Scope

The branch should feed a shared segment simulation interface.

Required mission segments:

1. Loaded vertical takeoff.
2. Loaded climb to 250 ft AGL within 0.5 nmi.
3. Loaded 4 nmi cruise.
4. Loaded descent after verbal descent announcement.
5. Payload ground contact, release, and deposit.
6. Unloaded vertical takeoff with tracker and retained hardware.
7. Unloaded climb to 250 ft AGL within 0.2 nmi.
8. Unloaded 1 nmi cruise.
9. Unloaded descent.
10. Final vertical landing and power cut.

Each segment should consume aircraft state, mass properties, payload state, fuel state, aero model, propulsion model, and mission constraints.

Each segment should emit time, distance, power, fuel consumed, lift/thrust margin, CG margin, control/moment margin, and pass/fail flags.

## Whole-Mission Simulation Scope

The whole-mission model should orchestrate segment simulations without changing physics models. It should track state transitions across payload release, fuel burn, tracker retention, and final landing.

Whole-mission outputs:

- total time
- total fuel consumed
- reserve fuel
- payload-to-weight score
- segment pass/fail flags
- loaded and unloaded CG envelope
- peak power
- maximum lift/thrust demand
- mass budget summary
- failure reasons

## Recommended Artifacts

Each analysis case should emit:

```text
resolved_case.json
manifest.json
geometry/outer_envelope.stl
geometry/analysis_surfaces.stl
geometry/propulsor_disks.stl
geometry/component_boxes.stl
geometry/payload_proxy.stl
geometry/structural_corridors.stl
metrics/geometry_metrics.json
metrics/mass_properties.json
metrics/static_checks.json
metrics/segment_results.json
metrics/whole_mission_results.json
parameter_updates.csv
report.md
decision.md
```

## Pass/Fail Gates

Retain the branch for deeper analysis only if:

- loaded and unloaded VTOL margins are positive under bounded assumptions
- propulsor placement is geometrically plausible
- hover control authority is plausible
- wing benefit survives coarse wing mass and payload drag penalties
- payload attachment and deposit geometry are plausible
- whole-mission time and fuel remain inside constraints
- remaining mass budget is credible after structure, payload interface, avionics, tracker integration, landing gear, and safety reserves

Reject or defer the branch if any hard gate fails without a plausible parameter change.
