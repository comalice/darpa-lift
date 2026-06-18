# Analysis Handoff Notes

Status: current handoff for the next test/analysis agent

## Current State

The low-fidelity analysis scaffold is in place for two branches:

- `analysis/blended/`: blended VTOL wing branch with approximately `10 x 34 in` propulsors.
- `analysis/bwb/`: BWB/Coanda branch with turbine, duct, plenum, slot, flap, and fuel-placement assumptions.

The current implementation is intentionally simple. It uses analytic geometry and low-order formulas only. It does not require PicoGK, CFD, FEA, OpenVDB, CAD, or external solvers.

## Smoke Command

Run both branch pipelines:

```bash
make low-fidelity-smoke
```

Direct branch commands:

```bash
python -m analysis.blended.run_pipeline --run-id smoke
python -m analysis.bwb.run_pipeline --run-id smoke
```

Expected output folders:

```text
analysis/blended/runs/smoke/
analysis/bwb/runs/smoke/
```

Each run emits:

```text
resolved_case.json
candidates.csv
results.csv
best_cases.csv
report.md
```

## Current Smoke Results

At handoff time:

- Blended smoke: `8` retained, `0` deferred, `0` rejected.
- BWB smoke: `0` retained, `16` deferred, `0` rejected.
- BWB candidates defer on `high_entrainment_assumption`, which is intentional for this first gate.

Treat these as pipeline proof, not design evidence.

## Important Files

- `analysis/README.md`: orientation, usage, and development workflow.
- `analysis/docs/planning/LOW_FIDELITY_SIM_PIPELINE_PLAN.md`: overall scope and implementation intent.
- `analysis/docs/planning/SIM_TOOL_SLOT_IN_POINTS.md`: adapter and future tool integration points.
- `analysis/blended/LOW_FIDELITY_MODEL_METHOD.md`: blended branch method.
- `analysis/bwb/LOW_FIDELITY_MODEL_METHOD.md`: BWB branch method.
- `analysis/common/adapters.py`: protocol seam for future PicoGK and external solvers.
- `analysis/common/sweep.py`: current candidate evaluation path.

## Adapter Seams

The intended slot-in contracts are in `analysis/common/adapters.py`:

- `GeometryProvider`
- `AeroSolver`
- `MechanicalSolver`
- `FluidSolver`
- `MissionModel`

The current run path still calls analytic functions through `analysis/common/sweep.py`. Before adding PicoGK or external tools, make provider and solver selection explicit, likely by passing an adapter bundle into candidate evaluation.

Do not make PicoGK or any external solver required for default smoke tests.

## Next Practical Work

Recommended order:

1. Add lightweight tests around the current smoke behavior and a few formulas.
2. Add schema validation for `resolved_case.json` and candidate result outputs.
3. Refactor `analysis/common/sweep.py` to use explicit adapter instances while preserving current analytic defaults.
4. Add `parameter_updates.csv` output stubs for retained or deferred candidates.
5. Improve mass-property handling beyond one-dimensional longitudinal CG.
6. Add clearer propulsion placeholders for the blended branch: required thrust per propulsor, source power, source mass allowance, and drivetrain mass allowance.
7. Add BWB sensitivity reporting for slot Mach, pressure loss, entrainment ratio, pitching moment, and thermal flags.
8. Only after those pass, add a PicoGK `GeometryProvider` proof of life for one coarse candidate.

## Development Rules

- Keep the smoke path fast and dependency-light.
- Keep formulas visible and easy to change.
- Prefer explicit pass/defer/reject reasons over aggregate scores.
- Do not hide propulsion uncertainty behind optimistic constants.
- Do not let BWB advance by ignoring pressure loss, slot Mach, thermal mass, or pitching moment.
- Do not let the blended branch advance without loaded and unloaded VTOL checks.
- Preserve analytic fallbacks when adding external adapters.
- Promote analysis findings into `experiments/` only when they become design-history records.

## Known Limitations

- Geometry is analytic proxy geometry only.
- CG is currently coarse and primarily longitudinal.
- Aero uses crude low-order approximations.
- BWB fluid behavior is represented by continuity, loss, slot Mach, entrainment, and moment proxies.
- Propulsion-source selection for the ten 34-inch propulsors is not solved here.
- Reports are screening evidence, not validation evidence.

## Caution

The purpose of this folder is low-fidelity feasibility analysis. Do not grow it into a detailed aircraft design stack unless a specific subsystem gate requires that fidelity.
