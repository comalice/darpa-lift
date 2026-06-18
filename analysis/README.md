# Analysis

This folder contains low-fidelity analysis tools for branch-level feasibility work.

The current analysis code is intentionally coarse. It is meant to produce decision evidence for subsystem and mission feasibility, not final aircraft geometry or flight-ready validation.

## Purpose

The analysis pipeline supports two active branches:

- `blended/`: wing-assisted VTOL branch with approximately `10 x 34 in` propulsors.
- `bwb/`: BWB/Coanda branch with turbine, duct, plenum, slot, and flap assumptions.

Both branches use the same basic loop:

```text
case file
-> candidate generation
-> analytic geometry metrics
-> static aero checks
-> static mechanical checks
-> branch fluid checks where needed
-> segment mission simulation
-> whole-mission aggregation
-> CSV and Markdown evidence
```

Generated geometry in this phase is simulation geometry, not manufacturing geometry.

## Current Status

The current implementation is a deterministic Python skeleton using only low-order analytic formulas.

It does not require PicoGK, CFD, FEA, CAD, OpenVDB, or external solvers.

It currently supports smoke runs for:

- blended baseline case
- BWB/Coanda baseline case

## Quick Start

Run both branch smoke pipelines:

```bash
make low-fidelity-smoke
```

Run branches directly:

```bash
python -m analysis.blended.run_pipeline --run-id smoke
python -m analysis.bwb.run_pipeline --run-id smoke
```

Use a custom case file:

```bash
python -m analysis.blended.run_pipeline --case analysis/blended/cases/baseline.json --run-id my_run
python -m analysis.bwb.run_pipeline --case analysis/bwb/cases/baseline.json --run-id my_run
```

Outputs are written under:

```text
analysis/blended/runs/<run_id>/
analysis/bwb/runs/<run_id>/
```

Each run emits:

```text
resolved_case.json
candidates.csv
results.csv
best_cases.csv
report.md
```

## Folder Guide

```text
analysis/common/
```

Shared low-fidelity pipeline code.

Important files:

- `adapters.py`: protocol seam for future PicoGK and external solver adapters.
- `geometry.py`: analytic geometry proxy calculations.
- `mass_properties.py`: mass and CG helpers.
- `static_aero.py`: low-order aero and BWB fluid proxy calculations.
- `static_mech.py`: static mechanical and feasibility checks.
- `mission_segments.py`: segment-level mission model.
- `whole_mission.py`: whole-mission aggregation.
- `sweep.py`: candidate evaluation and ranking.
- `reports.py`: Markdown report generation.
- `schemas/`: draft JSON schemas for future validation.

```text
analysis/blended/
```

Blended VTOL branch cases, candidate generation, and run entry point.

```text
analysis/bwb/
```

BWB/Coanda branch cases, candidate generation, and run entry point.

```text
analysis/docs/planning/
```

Planning documents for pipeline scope, tool integration, and development direction.

## Planning Documents

- `analysis/docs/planning/LOW_FIDELITY_SIM_PIPELINE_PLAN.md`: pipeline scope, required analyses, implementation priorities, and non-goals.
- `analysis/docs/planning/SIM_TOOL_SLOT_IN_POINTS.md`: adapter contracts and future integration points for PicoGK, CFD/fluid tools, and mechanical tools.
- `analysis/blended/LOW_FIDELITY_MODEL_METHOD.md`: blended branch method.
- `analysis/bwb/LOW_FIDELITY_MODEL_METHOD.md`: BWB/Coanda branch method.

## Adapter Strategy

The stable seam is `analysis/common/adapters.py`.

Current contracts:

- `GeometryProvider`
- `AeroSolver`
- `MechanicalSolver`
- `FluidSolver`
- `MissionModel`

The current implementation uses analytic Python formulas. Future tools should attach by implementing those roles and reducing their outputs to the same JSON-friendly metrics used by the current pipeline.

Intended future swaps:

- PicoGK replaces or augments analytic geometry as a `GeometryProvider`.
- Panel methods, OpenVSP/VSPAERO-style tools, or CFD adapters replace selected `AeroSolver` checks.
- Duct network, OpenVDB, or CFD tools replace selected BWB `FluidSolver` checks.
- Beam models or FEA replace selected `MechanicalSolver` checks.

The smoke pipeline should remain fast and dependency-light even after external adapters exist.

## Development Workflow

Use the simplest model that answers the current question.

Recommended workflow:

1. Add or edit a branch case in `analysis/<branch>/cases/`.
2. Adjust candidate generation in `analysis/<branch>/generate_candidates.py`.
3. Run the branch pipeline with a named `--run-id`.
4. Inspect `report.md`, `results.csv`, and `best_cases.csv`.
5. Promote only reviewed findings into experiments or parameter updates.

For new formulas:

- Keep constants visible and easy to change.
- Include units in variable names or case fields where practical.
- Prefer explicit pass/defer/reject reasons over silent scoring.
- Keep branch-specific assumptions out of shared code unless both branches use them.
- Preserve analytic fallbacks when adding external tools.

## Current Limitations

- Geometry is analytic proxy geometry only.
- CG is currently coarse and primarily longitudinal.
- Aero uses crude low-order approximations.
- BWB fluid behavior is represented by continuity, loss, slot Mach, entrainment, and moment proxies.
- Propulsion-source selection for the ten 34-inch propulsors is not solved here.
- Reports are screening evidence, not validation evidence.

## Relationship To Experiments

The analysis folder is for reusable low-fidelity tooling and branch exploration.

When an analysis result becomes a design-history decision, create or update an experiment under `experiments/` with the usual experiment files: assumptions, parameter snapshot, model inputs, results, report, and decision.

Do not treat an ad hoc analysis run as a completed experiment unless it has been captured as an experiment record.
