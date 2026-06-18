# Simulation Tool Slot-In Points

Status: draft

Purpose: define where PicoGK and external simulation tools can replace the current analytic low-fidelity models without changing the whole analysis pipeline.

## Principle

The analysis pipeline should stay file-based and interface-driven.

Current analytic Python models are placeholders for evidence-producing tools. They should remain useful for fast screening, but they should not become hardwired assumptions that prevent later PicoGK, CFD, fluid, beam, FEA, or flight-dynamics adapters.

The stable boundary is:

```text
resolved_case.json
+ candidate dictionary
-> provider or solver adapter
-> JSON-friendly metrics dictionary
```

Adapters should be deterministic for the same inputs. Every adapter should make its assumptions visible in its output metrics or solver manifest.

## Existing Adapter Contracts

The code-level seam is `analysis/common/adapters.py`.

Current protocol contracts:

- `GeometryProvider`
- `AeroSolver`
- `MechanicalSolver`
- `FluidSolver`
- `MissionModel`

These protocols currently pass plain Python dictionaries so every contract can be serialized to JSON and written to run artifacts.

## Pipeline Slots

### Geometry Provider

Current implementation:

- analytic geometry proxies in `analysis/common/geometry.py`

Future tool candidates:

- PicoGK coarse geometry generator
- ShapeKernel-based generator
- OpenVDB field generator
- mesh or STL importer
- simple CAD-derived geometry metrics extractor

Inputs:

- `resolved_case.json`
- one generated candidate

Expected outputs:

- reference areas
- projected areas
- spans, lengths, heights, and volumes
- propulsor disk positions and clearances
- engine, duct, plenum, slot, flap, fuel, payload, and component placement metrics where applicable
- CG reference locations if geometry-derived
- collision or keep-out flags
- artifact paths when generated geometry exists

Future PicoGK output shape:

```text
geometry_manifest.json
geometry/outer_envelope.stl
geometry/analysis_surfaces.stl
geometry/component_boxes.stl
geometry/propulsor_disks.stl
geometry/payload_proxy.stl
geometry/structural_corridors.stl
fields/simulation_setup.vdb
metrics/geometry_metrics.json
```

The downstream pipeline should consume `geometry_metrics.json`, not require STL, VDB, or PicoGK directly.

### Aero Solver

Current implementation:

- low-order static aero in `analysis/common/static_aero.py`

Future tool candidates:

- panel method
- vortex-lattice method
- OpenVSP/VSPAERO-style solver
- CFD adapter for selected candidates
- wind-tunnel or bench-test data importer

Inputs:

- `resolved_case.json`
- candidate
- geometry metrics

Expected outputs:

- wing loading
- lift coefficients by segment or state
- drag estimate
- crude drag polar terms
- center-of-lift or center-of-pressure estimate
- cruise power estimate
- interference flags
- pass/defer/reject reasons attributable to aero

External solver outputs should be reduced to the same metrics before mission simulation.

### Mechanical Solver

Current implementation:

- coarse static mechanical checks in `analysis/common/static_mech.py`
- mass properties helpers in `analysis/common/mass_properties.py`

Future tool candidates:

- beam/spar load proxy
- simple landing gear load model
- static FEA for selected generated structures
- mass-properties extractor from generated geometry
- payload release fixture load model

Inputs:

- `resolved_case.json`
- candidate
- geometry metrics
- aero metrics
- optional fluid metrics

Expected outputs:

- loaded CG
- unloaded CG
- fuel burn CG shift
- payload release CG shift
- thrust or lift margins
- moment-arm checks
- wing loading and disk loading where mechanically relevant
- rough load-path flags
- landing/deposit stance flags
- pass/defer/reject reasons attributable to mechanical feasibility

Detailed structural models should only be added after coarse layout and mass properties justify them.

### Fluid Solver

Current implementation:

- BWB duct, slot, pressure-loss, and entrainment proxies in `analysis/common/static_aero.py` and related calls

Future tool candidates:

- duct network solver
- quasi-1D compressible flow model
- OpenVDB-backed fluid setup
- CFD adapter for selected duct/plenum/slot chunks
- test-data importer for slot or ejector rigs

Inputs:

- `resolved_case.json`
- candidate
- geometry metrics

Expected outputs:

- source mass flow and power proxy
- duct pressure loss
- plenum pressure estimate
- slot velocity
- slot Mach
- discharge coefficient sensitivity
- entrainment or lift-gain sensitivity
- thermal risk flags
- pitching moment proxy when flow-derived
- pass/defer/reject reasons attributable to fluid feasibility

The BWB branch should not advance because a fluid solver omits pressure loss, slot Mach, thermal mass, or pitch moment.

### Mission Model

Current implementation:

- segment and whole-mission aggregation in `analysis/common/mission_segments.py` and `analysis/common/whole_mission.py`

Future tool candidates:

- branch-specific segment solvers
- rigid-body force/moment mission simulator
- autopilot-in-the-loop simulator after coarse feasibility
- fuel-system or battery-state model
- telemetry replay comparison when test data exists

Inputs:

- `resolved_case.json`
- candidate
- geometry metrics
- aero metrics
- mechanical metrics
- optional fluid metrics

Expected outputs:

- segment pass/fail
- segment time and distance
- segment fuel or energy use
- peak power or source power
- lift/thrust margin
- CG and moment margins
- whole-mission time
- whole-mission fuel or energy reserve
- score estimate
- hard mission-gate failures

The mission model should orchestrate lower-level results. It should not hide geometry, aero, mechanical, or fluid failures.

## Adapter Output Manifests

External tools should emit a small manifest next to their metrics.

Suggested manifest fields:

- adapter name
- adapter version
- source executable or package version
- command line, if applicable
- input file paths
- output file paths
- units
- assumptions
- warnings
- runtime
- success/failure status

Suggested file names:

```text
solver_manifest.json
geometry_manifest.json
metrics/<adapter>_metrics.json
report/<adapter>_summary.md
```

## PicoGK Integration Path

PicoGK should be introduced as a `GeometryProvider` first.

Recommended sequence:

1. Keep analytic geometry provider as the default.
2. Add a PicoGK generator that reads `resolved_case.json` and one candidate.
3. Generate coarse simulation geometry only.
4. Emit geometry artifacts and `geometry_metrics.json`.
5. Compare PicoGK-derived metrics against analytic metrics for the same candidate.
6. Use PicoGK metrics downstream only after the comparison is understood.

Do not make PicoGK required for normal smoke tests until the runtime and platform story is stable.

## External CFD Or Fluid Integration Path

External fluid tools should be introduced as `FluidSolver` implementations only for selected candidates or chunks.

Recommended sequence:

1. Keep low-order fluid formulas as the default BWB screen.
2. Pick one or two BWB duct/slot candidates.
3. Generate solver setup artifacts from the same resolved case and geometry metrics.
4. Run the external tool outside the main loop.
5. Reduce output to the standard fluid metrics.
6. Compare against low-order predictions.
7. Only then consider adding batch execution.

This prevents the coarse sweep from depending on slow or fragile solvers.

## External Mechanical Integration Path

External mechanical tools should be introduced as `MechanicalSolver` implementations after the coarse mass and layout checks are meaningful.

Recommended sequence:

1. Add beam and load-path proxies before full FEA.
2. Use generated load corridors from geometry metrics.
3. Run detailed mechanical checks only on retained or borderline candidates.
4. Reduce results to margins, mass penalties, and pass/fail reasons.

## Development Rules

- Keep analytic models available even after external adapters are added.
- Keep smoke tests fast and dependency-light.
- Do not require proprietary or platform-specific tools for default pipeline execution.
- Prefer JSON, CSV, and Markdown artifacts at adapter boundaries.
- Include units in input and output metrics.
- Treat every external result as evidence tied to a candidate and parameter set.
- Add tool adapters incrementally and prove them on one candidate before adding sweeps.

## Current Gap

The protocols exist, but the current run scripts call the analytic pipeline directly through `analysis/common/sweep.py`. A future implementation pass should make provider and solver selection explicit, likely by passing an adapter bundle into candidate evaluation.

That change is not required for the current smoke pipeline, but it is the next step before adding PicoGK or external solvers.
