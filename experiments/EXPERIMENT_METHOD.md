# Experiment Method

Experiments are permanent design-history records. Each experiment captures the inputs, assumptions, model, outputs, report, and decision for one question in the design loop.

The goal is to make the project auditable: later decisions should be traceable to previous experiments, and old experiments should remain understandable even after the main parameter registry changes.

## Design Loop Connection

Experiments implement the loop described in `DESIGN_METHOD.md`:

```text
requirements
-> parameters
-> mission or subsystem model
-> generated geometry or simulation
-> metrics
-> report
-> decision
-> parameter updates
```

Experiments should generally move from system-level questions to subsystem questions, then return to the system model.

## Directory Layout

Experiment classes live under `experiments/`.

Initial classes:

- `architecture/`: broad aircraft architecture screening and concept trades.
- `mission/`: segment timing, energy, and operational envelope experiments.
- `propulsion/`: bulk lift, thrust, rotor/prop, power, and energy experiments.
- `aero/`: wing, cruise, drag, stability, and control-surface experiments.
- `structures/`: load paths, spars, joints, landing gear, and generated structure experiments.
- `payload_interface/`: payload attachment, release, deposit, and plate-interface experiments.
- `tracker_integration/`: tracker, antenna, cable routing, and final-mile retention experiments.
- `controls/`: lane keeping, manual override, emergency response, and landing precision experiments.
- `verification/`: test cards, readiness gates, and evidence mapping experiments.

Do not create empty classes until there is an actual experiment to place in them.

## Experiment Naming

Use numbered experiment folders inside each class:

```text
experiments/<class>/0001_short_name/
```

Examples:

```text
experiments/architecture/0001_initial_screening/
experiments/propulsion/0001_bulk_lift_sizing/
experiments/aero/0001_wing_cruise_trade/
```

Numbers are local to each class and should not be reused.

## Required Files

Each experiment should include:

- `README.md`: purpose, question, files, and how to run.
- `metadata.json`: experiment ID, title, status, linked requirements, linked parameters, and model file.
- `params_snapshot.csv`: copied parameter values used by the experiment.
- `assumptions.md`: human-readable modeling assumptions and known limitations.
- model/input files, such as `candidates.csv` or `segments.csv`.
- `run.py`: executable model or orchestration script.
- generated outputs, such as `results.csv` and `report.md`.
- `decision.md`: design decision, recommendation, and next steps.

For experiments that call external tools, also include tool versions, command lines, and generated artifact paths.

## Append-Only Convention

Experiments should be treated as append-only records after their decision is made.

Allowed after completion:

- fix typos
- add clarifying notes
- add links to follow-on experiments

Avoid after completion:

- changing original assumptions
- replacing results without changing experiment ID
- rewriting decisions to match later knowledge

If the question needs to be rerun with different assumptions, create a new experiment folder.

## Parameter Snapshots

Every experiment should snapshot the relevant parameter registry values into `params_snapshot.csv`.

The snapshot is not the source of truth for future design work. It is the historical input record for that experiment.

If a parameter value changes because of an experiment, update `docs/design_parameters.csv` separately and reference the experiment in the parameter notes or rationale.

## Reports And Decisions

`report.md` should state:

- what was tested or modeled
- input assumptions
- pass/fail results against constraints
- sensitivity observations
- limitations
- recommended follow-on work

`decision.md` should be short and explicit:

- retained concepts
- rejected or deferred concepts
- parameter changes recommended
- next experiments
- decision status: `draft`, `accepted`, `superseded`, or `rejected`

## First Experiment Class

The first experiment class is `architecture`.

The first experiment is `architecture/0001_initial_screening`, which screens broad aircraft architectures against the mission and scoring constraints before detailed subsystem optimization.

The purpose is to decide which concepts deserve deeper propulsion, aero, controls, and mechanical design work.
