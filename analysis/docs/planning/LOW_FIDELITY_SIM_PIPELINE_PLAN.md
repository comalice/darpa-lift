# Low-Fidelity Simulation Pipeline Plan

Status: draft

Purpose: planning input for the first low-fidelity analysis pipeline implementation.

## Guiding Principle

Build the simplest pipeline that gives useful design evidence.

We are not recreating ANSYS, a full CFD stack, a full FEA stack, or a final aircraft design tool. The goal is to quickly reject bad concepts, identify hard blockers, and preserve enough evidence to guide subsystem work.

The first pipeline should be coarse, deterministic, file-based, and easy to inspect.

## Design Intent

The pipeline should support two simultaneous branches:

- blended VTOL wing branch
- BWB/Coanda branch

Both branches should use the same basic evidence loop:

```text
design parameters
+ derived design parameters
+ branch case
-> resolved case
-> coarse generated geometry or analytic geometry proxy
-> static aero checks
-> static mechanical checks
-> low-order fluid checks where needed
-> segment simulations
-> whole-mission simulation
-> report, decision, and proposed parameter updates
```

Generated geometry in this phase is simulation geometry, not manufacturing geometry.

## Required Scope

The first implementation should support these analysis families:

- static aero
- static mechanics and mass properties
- bounded generative wing envelope exploration
- bounded generative BWB duct/plenum/slot exploration
- segment-level mission simulation
- whole-mission mission simulation

The pipeline should answer whether a branch is worth deeper design. It should not produce a final vehicle.

## Out Of Scope For First Implementation

- high-fidelity CFD automation
- detailed FEA
- detailed CAD
- manufacturing-ready PicoGK output
- propeller blade design
- final airfoil optimization
- final spar, rib, fastener, or bracket design
- full six-degree-of-freedom flight dynamics
- autopilot implementation
- detailed electrical, fuel, or control system routing
- heavyweight workflow orchestration
- complex optimization frameworks unless simple sweeps are insufficient

## Propulsion Source Boundary

The blended branch assumes approximately `10 x 34 in` propulsors for the current coarse layout work.

The pipeline must track required propulsor power, thrust, disk loading, fuel or energy use, and source mass allowance. It does not need to select the final propulsion source in the first implementation.

The question of what physically spins the ten 34-inch propulsors is a major follow-on subsystem problem. The pipeline should make that problem explicit by emitting:

- required static thrust per propulsor
- required climb power
- required cruise power where propulsors contribute
- total mission fuel or energy demand
- source mass allowance
- drivetrain mass allowance
- speed, torque, or reduction-ratio placeholders if available

Do not hide propulsion uncertainty behind optimistic constants.

## Minimum Viable Pipeline

The first version can use analytic geometry and low-order formulas. PicoGK should not be required on day one.

Recommended flow:

```text
resolved_case.json
        |
        v
candidate generator
        |
        v
static aero model
        |
        v
static mechanical model
        |
        v
low-order branch fluid model
        |
        v
segment model
        |
        v
whole-mission model
        |
        v
CSV, JSON, Markdown evidence
```

The code should be organized so a future PicoGK generator can replace or augment analytic geometry without changing the simulation/reporting interfaces.

## Recommended Directory Shape

Initial implementation target:

```text
analysis/common/
  __init__.py
  io.py
  units.py
  geometry.py
  mass_properties.py
  static_aero.py
  static_mech.py
  mission_segments.py
  whole_mission.py
  sweep.py
  reports.py
  schemas/
    resolved_case.schema.json
    candidate_result.schema.json

analysis/blended/
  cases/
    baseline.json
  generate_candidates.py
  run_pipeline.py

analysis/bwb/
  cases/
    baseline.json
  generate_candidates.py
  run_pipeline.py
```

Generated run outputs should go under branch-local ignored run folders later, for example:

```text
analysis/blended/runs/<run_id>/
analysis/bwb/runs/<run_id>/
```

Each run should emit:

```text
resolved_case.json
candidates.csv
results.csv
best_cases.csv
report.md
```

Optional per-candidate outputs can be added after the first implementation works.

## Common Case Interface

The pipeline should use a normalized `resolved_case.json` rather than having each model read raw CSVs directly.

The resolved case should include:

- case ID
- branch name
- payload target
- aircraft weight target and hard limit
- mission segment definitions
- geometry variables
- mass variables
- propulsion variables or placeholders
- fluid variables where applicable
- units
- source parameter IDs
- source experiment IDs, if any

This keeps the analysis models simple and makes later PicoGK integration cleaner.

## Blended Branch Required Checks

The blended branch should support candidate generation over bounded wing and layout variables.

Initial variables:

- wing area
- span
- aspect ratio
- taper ratio if useful
- wing longitudinal position
- propulsor disk positions
- payload attachment point
- source/component placement
- fuel placement
- coarse structure corridor assumptions

Static aero checks:

- wing loading
- disk loading
- lift coefficient by segment
- crude drag polar
- loaded cruise drag and power
- unloaded cruise drag and power
- payload drag sensitivity
- center-of-lift or center-of-pressure estimate
- propulsor/wing interference flags

Static mechanical checks:

- loaded CG
- unloaded CG
- fuel burn CG shift
- payload release CG shift
- propulsor disk clearance
- landing/deposit stance plausibility
- hover thrust margin
- hover control moment-arm plausibility
- rough load-path corridor existence

The first blended branch goal is not to optimize the wing. It is to determine whether a plausible wing/prop/payload/component layout exists inside coarse constraints.

## BWB Branch Required Checks

The BWB branch should support candidate generation over bounded envelope, engine, duct, plenum, slot, flap, fuel, and payload variables.

Initial variables:

- BWB reference area
- body/envelope dimensions
- engine placement
- exhaust vector
- plenum volume
- duct route length
- duct bend count or equivalent loss factor
- duct cross-section area
- slot length
- slot height
- slot outlet angle
- flap area
- flap deflection limit
- fuel bag placement
- payload attachment point

Static aero and fluid checks:

- projected lifting area
- body/flap lift approximation
- source mass flow and power
- duct pressure loss
- plenum pressure estimate
- slot velocity
- slot Mach
- discharge coefficient sensitivity
- entrainment sensitivity
- Coanda or venturi lift sensitivity
- pitching moment estimate
- thermal risk flag
- cruise drag approximation

Static mechanical checks:

- engine fit
- plenum and duct fit
- thermal keep-out fit
- flap actuation envelope plausibility
- loaded CG
- unloaded CG
- fuel burn CG shift
- payload release CG shift
- rough load-path corridor existence

The first BWB branch goal is to let the idea fail or survive under explicit assumptions. It should not proceed only because losses, thermal mass, slot Mach, or pitching moments were ignored.

## Segment Simulation Scope

Both branches should feed the same segment model interface.

Required segments:

1. Loaded VTOL or near-static takeoff.
2. Loaded climb to 250 ft AGL within 0.5 nmi.
3. Loaded 4 nmi cruise.
4. Loaded descent after verbal descent announcement.
5. Payload ground contact, release, and deposit.
6. Unloaded VTOL or near-static takeoff with tracker and retained hardware.
7. Unloaded climb to 250 ft AGL within 0.2 nmi.
8. Unloaded 1 nmi cruise.
9. Unloaded descent.
10. Final vertical landing and power cut.

Each segment should consume:

- vehicle mass state
- payload state
- fuel or energy state
- CG state
- geometry metrics
- branch aero model
- branch propulsion/fluid model
- mission constraints

Each segment should emit:

- pass/fail
- time
- distance
- fuel or energy consumed
- peak power or source power
- lift or thrust margin
- CG margin
- moment/control margin where available
- failure reason

## Whole-Mission Simulation Scope

The whole-mission model should orchestrate segment models without changing the underlying low-order physics.

It should track:

- mission time
- total distance
- fuel or energy remaining
- payload attached/released state
- tracker retained state
- aircraft mass
- payload mass
- CG before and after payload release
- score payload-to-aircraft-weight ratio
- segment failures
- hard mission-gate failures

Whole-mission results should be clear enough to explain why a candidate was retained, deferred, or rejected.

## Recommended First Physics Models

Keep formulas simple and explicit.

Useful first-pass models:

- wing loading
- disk loading
- static thrust margin
- actuator-disk hover induced power estimate
- crude parabolic drag polar
- basic cruise power estimate
- component-weighted CG
- simple payload release mass-state transition
- simple fuel burn mass-state transition
- duct continuity
- duct pressure loss using coarse loss coefficients
- slot velocity and Mach estimate
- source-to-slot efficiency
- bounded entrainment or lift-gain sensitivity
- simple pitching moment from force and moment arm

Document all constants and make them easy to change.

## Reporting Requirements

Each branch run should produce a short Markdown report with:

- case set summary
- number of retained, deferred, and rejected candidates
- best candidates by branch objective
- hard failure counts
- key sensitivities
- limitations
- proposed parameter updates
- recommended next experiment

The reports should be decision-focused. Avoid burying the result in raw data.

## Implementation Priorities

First pass:

- build common file I/O and case loading
- implement baseline blended and BWB case files
- implement candidate generation with bounded simple sweeps
- implement static aero checks
- implement static mechanical checks
- implement BWB duct/slot low-order checks
- implement simple segment and whole-mission models
- emit CSV and Markdown reports

Second pass:

- add schema validation
- add unit tests
- add richer mass budget handling
- add parameter update files
- add geometry manifest stubs for PicoGK
- add optional visualization outputs

Later:

- add PicoGK coarse geometry generator
- add OpenVDB or mesh-based simulation setup
- add external solver adapters only where low-order models are insufficient
- add more advanced optimization only after simple sweeps stop being useful

## Agent Task Boundary

The implementation agent should build a useful first skeleton and avoid overreach.

It should not try to solve the whole aircraft. It should implement enough infrastructure and low-order calculations that we can run both branches, inspect outputs, and decide which formulas or assumptions need refinement next.

The expected outcome is a simple, reviewable, runnable analysis pipeline.
