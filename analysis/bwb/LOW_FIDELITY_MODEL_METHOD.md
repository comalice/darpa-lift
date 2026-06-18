# BWB Coanda Low-Fidelity Model Method

Status: draft

This method defines the coarse analysis workflow for the BWB/Coanda branch. The goal is to let the branch fail or survive on explicit static, fluid, placement, and mission gates before detailed aircraft design begins.

## Purpose

The BWB/Coanda branch should test whether a turbine-backed static or near-static lift concept can be made geometrically, aerodynamically, thermally, and operationally plausible for the LIFT mission.

The model should be precise enough to test bulk aerodynamics, engine placement, ducting, plenum geometry, slot outlets, flap geometry, fuel placement, payload attachment, CG travel, and segment-level mission performance. It should remain coarse enough to avoid final aircraft design.

## Non-Goals

- Do not design final duct walls, thermal liners, hinges, bearings, brackets, or fasteners.
- Do not generate manufacturing-ready BWB geometry.
- Do not perform high-fidelity CFD as the default first-pass gate.
- Do not treat optimistic entrainment or Coanda assumptions as validated physics.
- Do not use this branch to overwrite previous BWB/Coanda evidence without changing the modeled question.

## Inputs

Primary inputs:

- `docs/design_parameters.csv`
- future `docs/derived_design_parameters.csv`
- branch-specific BWB case files
- JetCat or other turbine catalog rows
- mission profile parameters
- experiment-specific `params_snapshot.csv`

The inputs should resolve into a single branch case file before geometry generation:

```text
resolved_case.json
```

The resolved case should include parameter IDs, values, units, sources, branch name, payload point, turbine/source assumptions, duct/plenum assumptions, segment definitions, and required output metrics.

## PicoGK Role

PicoGK should generate coarse simulation geometry and geometry metrics. It should not decide whether the branch works.

The generator should consume `resolved_case.json` and emit:

- BWB outer envelope
- lifting/body reference surface
- engine placement volume
- engine inlet and exhaust vectors
- exhaust capture region
- plenum volume
- duct centerlines
- duct cross-section schedule
- slot outlet lines or surfaces
- flap surfaces and deflection limits
- actuator envelopes and moment arms
- thermal keep-out volumes
- fuel bag volumes
- payload mass proxy
- payload attachment point
- landing/deposit stance envelope
- avionics and tracker volumes
- CG markers
- center-of-lift or center-of-pressure markers
- component keep-out volumes
- geometry metrics and manifest files

Generated geometry in this phase is simulation geometry, not manufacturing geometry.

## Required Static Checks

The BWB branch should first pass static or quasi-static checks before segment simulation.

Required checks:

- engine fits inside the envelope
- inlet and exhaust paths are geometrically plausible
- plenum volume fits without destroying payload, fuel, control, or structure placement
- duct routing fits with plausible bend radii and section areas
- slot outlet geometry has plausible length, height, area, and direction
- flap geometry and deflection range are plausible
- actuator placement and flap moment arms are plausible
- thermal keep-outs fit without consuming the aircraft
- fuel bag placement keeps CG inside the coarse control envelope through burn-down
- payload attachment and release do not move CG outside the coarse control envelope
- static lift vector and pitching moment can be trimmed under bounded assumptions
- rough structure corridors exist for engine loads, duct loads, flap loads, landing loads, and payload loads

## Required Fluid And Aero Checks

Fluid analysis should be low fidelity but explicit.

Required checks:

- source mass flow and source power estimate
- exhaust capture assumption
- duct pressure loss estimate
- plenum pressure estimate
- slot velocity and slot Mach estimate
- slot mass flow and outlet vector
- entrainment ratio sensitivity
- Coanda or venturi lift sensitivity
- flap lift increment sensitivity
- static or near-static lift margin
- pitching moment from jet/flap/body lift
- cruise drag approximation
- thermal risk flag from hot exhaust routing
- ground-effect and ingestion risk flags

The branch should not proceed if it only passes under unbounded entrainment, impossible slot Mach, impossible pressure recovery, or ignored thermal mass.

## Chunked Geometry And Analysis

The BWB system should be chunked so failures are localized.

Recommended chunks:

- outer envelope
- engine placement
- exhaust capture region
- plenum volume
- duct route and section schedule
- slot outlet geometry
- flap geometry and actuation envelope
- fuel placement
- payload attachment and deposit geometry
- thermal keep-out model

Each chunk should emit metrics and pass/fail flags that can be used before whole-branch simulation.

## Segment Simulation Scope

The branch should feed a shared segment simulation interface.

Required mission segments:

1. Loaded vertical or near-static takeoff.
2. Loaded climb to 250 ft AGL within 0.5 nmi.
3. Loaded 4 nmi cruise.
4. Loaded descent after verbal descent announcement.
5. Payload ground contact, release, and deposit.
6. Unloaded vertical or near-static takeoff with tracker and retained hardware.
7. Unloaded climb to 250 ft AGL within 0.2 nmi.
8. Unloaded 1 nmi cruise.
9. Unloaded descent.
10. Final vertical landing and power cut.

Each segment should consume aircraft state, mass properties, payload state, fuel state, aero model, propulsion/jet model, duct/slot model, flap model, and mission constraints.

Each segment should emit time, distance, fuel consumed, source power, slot state, lift margin, CG margin, pitching moment margin, thermal flags, and pass/fail flags.

## Whole-Mission Simulation Scope

The whole-mission model should orchestrate segment simulations without changing physics models. It should track state transitions across payload release, fuel burn, tracker retention, flap configuration, duct/slot mode, and final landing.

Whole-mission outputs:

- total time
- total fuel consumed
- reserve fuel
- payload-to-weight score
- segment pass/fail flags
- loaded and unloaded CG envelope
- peak source power
- peak slot Mach
- maximum duct pressure loss
- maximum thermal risk flag
- mass budget summary
- failure reasons

## Recommended Artifacts

Each analysis case should emit:

```text
resolved_case.json
manifest.json
geometry/outer_envelope.stl
geometry/lifting_body_surface.stl
geometry/engine_volume.stl
geometry/plenum_volume.stl
geometry/duct_centerlines.stl
geometry/slot_outlets.stl
geometry/flap_surfaces.stl
geometry/fuel_bags.stl
geometry/payload_proxy.stl
geometry/component_boxes.stl
metrics/geometry_metrics.json
metrics/mass_properties.json
metrics/static_checks.json
metrics/fluid_checks.json
metrics/segment_results.json
metrics/whole_mission_results.json
parameter_updates.csv
report.md
decision.md
```

## Pass/Fail Gates

Retain the branch for deeper analysis only if:

- engine, fuel, payload, ducts, plenum, slots, flaps, and controls fit inside the envelope
- static or near-static lift margin is positive under bounded assumptions
- slot Mach remains inside the selected bound
- pressure losses do not exceed source power and mass budget
- thermal keep-out and shielding allowances do not break the mass or layout budget
- pitching moments can be trimmed with plausible controls
- payload release and fuel burn keep CG inside the coarse control envelope
- whole-mission time and fuel remain inside constraints
- remaining mass budget is credible after structure, payload interface, avionics, tracker integration, landing gear, and safety reserves

Reject or defer the branch if it only passes by assuming unrealistic entrainment, ignored pressure losses, ignored thermal mass, impossible flap actuation, or untrimmed pitching moments.
