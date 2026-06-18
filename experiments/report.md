# Experiments Rollup Report

Date: 2026-06-18

Status: synthesis for discussion

This report summarizes the experiment history under `experiments/` and frames the transition from coarse architecture screening to precise subsystem analysis. It does not replace the individual experiment records. Completed experiments should remain append-only records; this file is the current interpretation layer.

## Scope Reviewed

Primary method documents:

- `DESIGN_METHOD.md`
- `experiments/EXPERIMENT_METHOD.md`

Experiment reports reviewed:

- `experiments/architecture/0001_initial_screening/report.md`
- `experiments/architecture/0002_coarse_architecture_triage/report.md`
- `experiments/mission/0001_segment_time_budget/report.md`
- `experiments/mission/0002_segment_energy_budget/report.md`
- `experiments/mission/0003_profile_harness/report.md`
- `experiments/propulsion/0001_bulk_lift_sizing/report.md`
- `experiments/energy/0001_energy_storage_trade/report.md`
- `experiments/energy/0002_powertrain_propulsor_matrix/report.md`
- `experiments/aero/0001_wing_cruise_trade/report.md`
- `experiments/aero/0002_blown_wing_special_case/report.md`
- `experiments/aero/0003_powered_lift_low_order/report.md`
- `experiments/aero/0004_bwb_coanda_capability_envelope/report.md`
- `experiments/aero/0005_bwb_coanda_fluid_power_gate/report.md`
- `experiments/aero/0006_bwb_coanda_jetcat_lift_benefit_gate/report.md`
- `experiments/aero/0007_bwb_coanda_static_venturi_lift_napkin/report.md`

Supporting files reviewed:

- `docs/design_parameters.csv`
- `docs/competition_requirements.csv`
- `docs/design_requirements/README.md`
- `docs/design_requirements/rollup_summary.md`
- selected `decision.md` files for current decision status

## Method Alignment

The project method is sound for the current phase transition. `DESIGN_METHOD.md` defines a mission-first, parameter-driven spiral: requirements become parameters, parameters drive mission and subsystem models, results write evidence back, and the design loops from general to granular and back to the system model. `EXPERIMENT_METHOD.md` gives the right audit structure: each experiment records inputs, assumptions, model outputs, report, and decision.

The current experiment set has mostly completed the first coarse spiral. It has screened broad aircraft architectures, mission time and energy, first-order rotor sizing, wing/cruise benefit, and several energy/powertrain branches. The experiment set is now less useful for asking broad questions like "which architecture is best?" and more useful for identifying which precise subsystem unknowns block the next system-level decision.

## Current Findings

### Mission And Scoring

The mission and scoring constraints are clear enough for subsystem work:

- Aircraft competition weight must remain below `55 lb`, with an internal objective of `50 lb` in `PARAM-MASS-002`.
- Minimum qualifying payload is `110 lb`; the current stretch objective is `200 lb`.
- The full mission is `5 nmi`, split into `4 nmi` loaded and `1 nmi` unloaded.
- The aircraft must complete the mission within `30 min`, with an internal objective of `25 min`.
- Loaded ascent/descent distance gates and unloaded ascent/descent gates are tight enough to materially affect architecture viability.

The coarse mission timing screens are not the limiting issue at this point. `MSN-0001` and `MSN-0003` show that multiple concepts can satisfy the timing gates in coarse form. The more serious constraint is total aircraft mass after powertrain, energy, payload attachment, avionics, structure, landing gear, and control hardware are included.

### Architecture Direction

`ARCH-0001` initially retained pure multirotor and deferred several winged or compound options. Later evidence supersedes that broad screen.

`ARCH-0002` is the current coarse architecture triage gate. It advances `compound_direct_shaft_reference` and rejects advanced-battery lift-plus-cruise, the current tiltrotor reference, and BWB/Coanda for near-term branch-specific work under the evidence then available. The direct-shaft compound branch has the strongest current support because it survives the common mission harness with:

- score payload-to-weight: `4.05`
- total time: about `18.4 min`
- peak power: about `18.9 kW`
- total powertrain mass estimate: about `21.6 lb` in the mission harness and about `23.8 lb` in the later powertrain matrix
- non-powertrain budget: roughly `26-28 lb`, depending on the screen

This should be treated as a provisional working baseline, not a validated design. It is the branch with enough remaining budget and enough supporting evidence to justify precise subsystem analysis.

### Propulsion And Lift

`PROP-0001` shows that coarse rotor sizing is plausible for several rotor counts and diameters. The retained cases include 12 x 34 in, 16 x 30 in, and compound 10 x 34 in arrangements, with coarse climb power in the `16.5-18.9 kW` range.

The key limitation is that this is still actuator-disk-level sizing. It does not yet answer propeller availability, engine or motor matching, static thrust curves, tip speed, structural packaging, rotor interaction, thermal margins, current limits, or real installation losses.

The direct-shaft compound path is currently attractive because it avoids the battery mass problem and avoids some hybrid-electric fixed-mass penalties. It has not yet been checked for mechanical feasibility: engine speed versus propeller speed, shafting, clutches, gearboxes if needed, torque loads, vibration, prop clearance, redundancy, and controllability.

### Energy And Powertrain

The energy experiments show that energy carrier mass alone is not enough to select a design.

`MSN-0002` rejects most battery-only coarse cases because required energy mass leaves too little non-energy budget. `ENERGY-0001` shows that aggressive battery assumptions and aggressive series-hybrid assumptions can cross coarse retain bands for selected winged, compound, and tiltrotor branches, but those retained cases remain high-risk and assumption-sensitive.

`ENERGY-0002` is the strongest current powertrain screen. Out of 630 matrix cases, it retains only one: `compound_10x34_medium_wing` with `gasoline_direct_shaft` and `direct_engine_prop`, at roughly:

- fuel mass: `2.41 lb`
- total powertrain mass: `23.82 lb`
- non-powertrain budget: `26.18 lb`
- combined risk: `high`

The important finding is that fuel mass is small, but engines, generators, transmissions, ducts, thermal allowances, and installation masses dominate. Low fuel mass does not automatically rescue fuel-based architectures.

### Wing And Cruise Aerodynamics

`AERO-0001` supports continuing with a winged or compound branch. Medium and high-efficiency wing cases reduce coarse cruise energy while maintaining the 4:1 score objective in the model. The retained cases are not geometry-validated; the experiment explicitly calls for drag polar replacement, structural mass estimates, transition penalties, and payload-drag penalties.

The wing is now a subsystem design problem, not an abstract efficiency multiplier. We need an actual wing area, span, aspect ratio, airfoil or low-order polar, structural mass estimate, attachment concept, interference model, and low-speed handling constraints.

### BWB/Coanda Status

The BWB/Coanda history needs careful separation:

- `AERO-0002` and `AERO-0003` showed that BWB blown-wing concepts were worth better powered-lift modeling under optimistic assumptions.
- `AERO-0004` showed that split-mode BWB cruise could reduce mission energy, but peak Coanda flow still sized source mass.
- `AERO-0005` added slot, duct, plenum, pressure, fuel, source, and thermal penalties and failed the deferred Jet-A BWB/Coanda cases against the non-powertrain budget gate.
- `AERO-0006` used JetCat catalog-backed turbine data and found that raw turbine source power density was not the limiting factor. The limiting factor was low-speed lift under the loaded ascent/deposit distance constraints. Mission-compatible low-speed cases required implausibly high total lift coefficient or momentum coefficient.
- `AERO-0007` reopens only a narrower question: whether a P1000-PRO-backed static ejector/venturi/Coanda arrangement could generate enough vertical lift in a static or near-static condition.

Current interpretation: BWB/Coanda remains rejected for near-term mission-compatible low-speed forward-flight circulation-control scaling. It may be reopened as a separate high-risk static-lift/ejector experiment only if we deliberately allocate effort to answer entrainment, slot Mach, thermal protection, pitching moment, ground effect, ingestion, and controllability.

The AERO-0007 result should not be used to erase AERO-0005 or AERO-0006. It changes the question, not the prior answer.

### Parameter And Requirement State

The requirement base is strong enough to support the next work. `docs/competition_requirements.csv` captures 112 active competition requirements. `docs/design_requirements/rollup_summary.md` shows 210 derived design requirements with no missing parent references and no duplicate IDs.

The parameter registry is less mature than the experiment history. `docs/design_parameters.csv` currently contains 46 parameters, mostly fixed competition constants. It has only 8 decision parameters and 2 derived parameters. It does not yet contain the subsystem-level control surface needed for precise analysis, such as selected baseline architecture, rotor count, rotor diameter, engine model, fuel reserve, shaft/gearbox mass, wing geometry, structural mass budget, payload attachment mass, avionics mass, landing gear mass, or measured/simulated performance outputs.

Two existing parameters are already marked `TBD` and directly affect the next mass budget:

- `PARAM-MASS-004`: payload attachment mass reserve
- `PARAM-MASS-005`: required avionics mass reserve

Those should be resolved or bounded before relying on any `26-28 lb` non-powertrain budget as real margin.

## Limitations Of Experiments To Date

The current experiment set is useful for ranking and elimination. It is not yet sufficient for design freeze, procurement, structural layout, flight readiness, or competition commitment.

Primary limitations:

- Most models are coarse algebraic screens using assumed powers, mass factors, risk scores, and scaling exponents.
- Several experiments use candidate rows and catalog rows as proxies rather than vendor-backed component selections.
- No experiment yet produces a full aircraft mass budget with structure, landing gear, payload interface, tracker integration, avionics, wiring, fuel system, safety systems, and fasteners.
- No experiment yet validates static thrust against actual propeller, engine, motor, or drivetrain data for the retained compound/direct-shaft branch.
- No experiment yet validates wing drag polar, low-speed stability, transition behavior, payload drag, or interference between rotors, wing, body, and payload.
- No experiment yet validates structural load paths, wing/boom stiffness, rotor torque reaction, payload attachment load cases, landing loads, or crash/kill-switch safety loads.
- No experiment yet validates controlled payload deposit in a 5-ft-radius circle.
- No experiment yet validates landing precision, course keeping inside the 100-ft lane and 60-ft Green Zone, wind handling, manual override, or geofence response.
- No experiment yet verifies tracker packaging, antenna placement, cable routing, or final-mile retention.
- No experiments are in `structures/`, `payload_interface/`, `tracker_integration/`, `controls/`, or `verification/` yet.
- The BWB/Coanda work has intentionally explored aggressive assumptions; it is useful for bounding risk, but not yet suitable for architecture revival without a dedicated static-lift gate.
- The design parameter registry has not yet been updated with all experiment-derived values, so the registry is not yet a complete machine-readable design state.
- Most derived design requirements are still `draft`, so requirements are traceable but not yet reviewed as controlled engineering baselines.

## Practical Implications

The project should stop spending primary effort on broad architecture enumeration. The coarse trade space has already done its job. The current practical question is whether the provisionally retained compound/direct-shaft path survives precise subsystem gates.

The next phase should be organized around subsystem gates that each produce one of three outputs:

- a parameter update into `docs/design_parameters.csv`
- a branch-specific model row compatible with `experiments/mission/0003_profile_harness`
- a stop/defer decision for the branch

If a subsystem experiment cannot produce at least one of those outputs, it is probably not the right next experiment.

## Recommended Path Forward

### 1. Adopt A Working Baseline For Analysis

Use `compound_10x34_medium_wing` with gasoline direct shaft/direct prop as the working baseline for precise analysis. This does not need to be a final architecture selection. It is a control configuration so subsystem work can stop drifting.

Baseline values to carry forward as provisional, not final:

- aircraft weight objective: `50 lb`
- payload objective: `200 lb`
- score objective: `4.0+`
- rotor layout: `10 x 34 in` class
- mission time: about `18-19 min` in coarse harnesses
- peak power: about `19 kW` in coarse harnesses
- powertrain mass target: about `24 lb`
- non-powertrain budget target: about `26 lb`

### 2. Update The Parameter Registry Before More Modeling

Add or update design parameters for the working baseline and for subsystem budgets. Minimum needed parameters:

- selected working architecture
- rotor count and rotor diameter
- propulsor disk area and disk loading target
- engine or source power target
- engine/source mass target
- fuel mass and reserve policy
- drivetrain or shafting mass reserve
- wing area, span, aspect ratio, and wing mass target
- structure mass reserve
- payload attachment mass reserve
- required avionics mass reserve
- landing gear mass reserve
- tracker integration choice and mass treatment
- mission reserve fraction
- measured or simulated static thrust margin
- measured or simulated cruise drag and power

This turns the next subsystem experiments into parameter updates rather than isolated studies.

### 3. Run Direct-Shaft Propulsion Feasibility First

Suggested experiment: `experiments/propulsion/0002_direct_shaft_feasibility/`

Question: Can the retained compound/direct-shaft branch produce the required static and climb thrust with real source, propulsor, and drivetrain assumptions inside the mass budget?

Required outputs:

- candidate engine/source rows
- candidate propeller rows or static thrust curves
- shaft speed and prop speed compatibility
- gearbox or reduction requirement, if any
- drivetrain mass reserve
- fuel flow and fuel mass for the mission profile
- static thrust margin loaded and unloaded
- thermal and vibration risk notes
- mission-harness-compatible powertrain row

Decision gate: retain the baseline only if propulsion can produce required thrust and mission energy with enough remaining budget for structure, payload interface, controls, landing gear, avionics, and tracker integration.

### 4. Build A Real Mass Budget In Parallel

Suggested experiment: `experiments/structures/0001_aircraft_mass_budget/`

Question: Does the retained branch have enough mass left after realistic structure, payload interface, landing gear, controls, avionics, wiring, fuel system, safety, and fastener allowances?

Required outputs:

- line-item mass budget
- minimum, expected, and growth mass bands
- owner for each mass item
- mass margins against `50 lb` objective and `55 lb` hard limit
- explicit treatment of payload attachment mass as aircraft weight
- explicit treatment of tracker mass as payload/scoring contribution but tracker integration hardware as aircraft weight

Decision gate: continue only if expected mass remains below the objective or if growth margin below `55 lb` is credible.

### 5. Convert Wing Benefit Into Wing Geometry

Suggested experiment: `experiments/aero/0008_compound_wing_geometry_polar/`

Question: What wing geometry actually supports the compound branch across loaded cruise, unloaded cruise, ascent/descent, payload drag, and rotor/wing interference assumptions?

Required outputs:

- wing area, span, aspect ratio, and airfoil assumptions
- drag polar or low-order aerodynamic model
- cruise power estimate tied to the mission harness
- wing structural mass estimate
- lift coefficient margins loaded and unloaded
- payload drag sensitivity
- controls and stall-speed implications

Decision gate: retain the wing only if net mission benefit survives structural mass and integration penalties.

### 6. Start Payload Interface Early

Suggested experiment: `experiments/payload_interface/0001_plate_stack_release_geometry/`

Question: Can we safely attach, carry, ground-contact, release, and retain required hardware for a 110-200 lb Olympic-plate payload while meeting the 5-ft deposit circle rule?

Required outputs:

- valid plate combinations for 110 lb and 200 lb objectives
- payload stack dimensions and center of gravity envelope
- attachment and release concept
- attachment hardware mass estimate
- ground-contact and release sequence
- final-mile retained hardware concept
- landing/deposit geometry constraints for airframe and landing gear

Decision gate: no architecture should advance to detailed geometry without a payload interface mass and geometry reserve.

### 7. Add Controls, Tracker, And Verification Gates

Suggested experiments:

- `experiments/controls/0001_course_precision_and_wind_gate/`
- `experiments/tracker_integration/0001_tracker_mount_and_antenna_layout/`
- `experiments/verification/0001_evidence_map_and_test_ramp/`

These should convert competition constraints into testable engineering gates: lane keeping, landing circle accuracy, payload deposit accuracy, manual override, kill switch, VLOS operations, tracker retention, antenna placement, and staged test evidence.

### 8. Treat BWB/Coanda As Optional High-Risk Parallel Work

If we choose to keep BWB/Coanda alive, the next experiment should not be another broad architecture comparison. It should be a dedicated static-lift/ejector gate.

Suggested experiment: `experiments/aero/0008_bwb_static_ejector_gate/` if this is prioritized before the compound wing experiment, otherwise use the next available aero number.

Question: Can a P1000-class turbine exhaust system generate controllable static vertical lift through ejector/Coanda/venturi effects without violating mass, thermal, slot Mach, pitching moment, ingestion, and ground-effect constraints?

Decision gate: BWB/Coanda remains parked unless this gate produces credible, bounded, mission-compatible parameters that can plug into the mission harness.

## Discussion Questions

These are the decisions needed before opening the next experiment batch:

1. Should `compound_10x34_medium_wing` with gasoline direct shaft/direct prop become the explicit working baseline for subsystem analysis?
2. Should BWB/Coanda receive a small parallel static-lift/ejector gate, or should it remain parked until the compound branch fails a hard subsystem gate?
3. Should the next system target be minimum qualification at `110 lb`, stretch competition at `200 lb`, or a two-point envelope that carries both through every subsystem experiment?
4. Should `docs/design_parameters.csv` be expanded before the next experiments, or should the next experiments emit proposed parameter rows as outputs?
5. Which subsystem is the first hard blocker: direct-shaft propulsion feasibility, full mass budget, wing geometry/polar, or payload interface?

## Recommended Immediate Decision

Use the compound/direct-shaft branch as the primary working baseline and start two experiments immediately:

- `propulsion/0002_direct_shaft_feasibility`
- `structures/0001_aircraft_mass_budget`

Run payload interface immediately after those are scoped, not after detailed aircraft geometry. Keep BWB/Coanda as an optional high-risk parallel gate only if we are willing to treat it as a separate static-lift physics question with a clear stop rule.
