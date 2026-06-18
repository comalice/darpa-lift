# Design Method

This project uses a mission-first, parameter-driven design loop for the DARPA LIFT aircraft.

The central idea is that requirements should not drive geometry directly. Requirements define constraints and objectives. A typed parameter registry converts those constraints and objectives into machine-readable values. Geometry generators, simulation tools, optimization loops, and test plans consume the parameters and write evidence back against the same requirement IDs.

## Core Loop

```text
competition requirements
-> derived design requirements
-> design parameters
-> mission profile and operating envelope
-> generated geometry
-> simulation and test
-> metrics and verification evidence
-> parameter updates
-> repeat
```

This is a spiral, not a waterfall. Start general enough to define the mission and envelope, go granular where a subsystem blocks a system decision, then return to the system model after every result.

## Mission-First Approach

The first design object is the mission profile, not a component.

The canonical competition mission is:

1. Loaded VTOL takeoff.
2. Loaded climb to 250 ft AGL within 0.5 nmi.
3. Loaded forward flight for 4 nmi.
4. Loaded descent after verbal descent announcement.
5. Controlled payload deposit in the payload circle.
6. Unloaded takeoff or climb with tracker retained.
7. Unloaded forward flight for 1 nmi.
8. Unloaded descent.
9. Final vertical landing in the landing circle.
10. Power cut.

For each segment, define:

- start mass and end mass
- aircraft configuration
- required distance
- altitude band
- time budget
- energy budget
- propulsion mode
- control mode
- governing constraints
- success criteria
- verification evidence

The mission profile sets the load cases and performance targets for all lower-level design work.

## Granularity Rule

Work from general to granular, then back to general.

```text
general mission constraint
-> subsystem analysis or generated geometry
-> measured or simulated metric
-> system-level scoring and feasibility update
```

Example: a wing may reduce loaded cruise energy, but if its structural mass reduces payload-to-weight ratio more than the energy savings help mission completion, it should be resized or rejected.

## Parameter Registry

`docs/design_parameters.csv` is the design control surface.

Parameter kinds:

- `fixed`: DARPA constants or non-negotiable external constraints.
- `decision`: design choices we select manually or optimize.
- `derived`: values computed from other parameters.
- `measured`: values produced by weighing or test.
- `simulated`: values produced by analysis or simulation.
- `constraint`: pass/fail limits used by optimization and verification.

Fixed competition constants must be separate from chosen design targets and measured values.

Example:

```text
aircraft_weight_limit = 55 lb
aircraft_competition_weight_objective = 50 lb
aircraft_weight_current_estimate = TBD
aircraft_weight_measured = TBD
```

## PicoGK Role

PicoGK should consume parameter subsets, not prose requirements.

Good PicoGK inputs include:

- envelope dimensions
- interface geometry
- mounting planes
- fastener patterns
- clearances and keep-outs
- wall and lattice thicknesses
- rib or spar spacing
- cable routing corridors
- payload centerline and CG constraints

Each generated geometry artifact should have a metadata sidecar listing:

- generator name
- input parameter IDs and values
- linked derived requirement IDs
- output files
- simulation or inspection status

Initial PicoGK targets should be bounded mechanical problems before full-aircraft generation:

1. Tracker mount.
2. Payload interface and release fixture.
3. Landing gear and payload-deposit geometry.
4. Motor/boom/propulsion structural nodes.
5. Wing ribs, spar, and attach structures if a winged architecture survives mission trades.
6. Integrated airframe structures after subsystem constraints stabilize.

## Simulation And Test

Simulation and test tools should read parameters and write metrics tied to parameter IDs and requirement IDs.

Initial analysis layers:

- mission timing and energy model
- mass properties model
- rotor/propulsion static thrust model
- simplified aero model
- structural load and FEA cases
- payload-release ground-test model
- controls and lane-keeping simulation

Testing should escalate incrementally:

1. Parameter and model sanity checks.
2. Mass mockups.
3. Component load tests.
4. Propulsion static thrust tests.
5. Payload interface ground tests.
6. Tracker and antenna fit checks.
7. Controls and kill switch bench tests.
8. Restrained or tethered hover tests.
9. Unloaded free flight.
10. Legally authorized loaded lift tests.
11. Payload release tests.
12. Segment tests.
13. Partial mission tests.
14. Full mission rehearsal.

## Objective Structure

Top-level objective:

```text
maximize payload_weight / aircraft_weight
```

Primary constraints:

- aircraft competition weight less than 55 lb
- payload at least 110 lb for a qualifying score
- 4 nmi loaded plus 1 nmi unloaded
- complete mission within 30 min
- hold 250 ft AGL +/- 50 ft after ascent
- loaded ascent/descent within 0.5 nmi
- unloaded ascent/descent within 0.2 nmi
- VTOL takeoff and landing
- controlled payload deposit
- payload and landing centers inside 5-ft-radius circles as applicable
- tracker retained for final mile
- VLOS, manual override, kill switch, and emergency procedures
- FAA and competition operations compliance

Subsystem objectives must be evaluated against this top-level objective. A subsystem improvement is useful only if it improves total mission feasibility or scoring after its mass, complexity, and risk are included.

## Next Engineering Artifacts

The next project artifacts should be:

- `docs/mission_profile.csv`: segment-by-segment mission definition.
- `docs/operational_envelope.csv`: system-level envelope assumptions and limits.
- `analysis/mission/mission_model.py`: first-pass timing, mass, and scoring calculator.
- PicoGK generator metadata convention for generated mechanical artifacts.
