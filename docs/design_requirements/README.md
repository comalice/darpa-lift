# Design Requirements

Derived design requirements are split by requirement class so each pass can be reviewed independently.

`../competition_requirements.csv` remains the source-of-truth traceability file for DARPA competition language. These files translate those competition requirements into engineering requirements, parameters, targets, and verification methods.

## File Convention

- `mass_and_scoring.csv`: mass properties, payload ratio, scoring, and weigh-in constraints.
- `mission_performance.csv`: mission distance, timing, altitude, climb/descent, segment sequencing, landing readiness, and weather performance constraints.
- `payload_interface.csv`: payload plate compatibility, payload stack configuration, attachment, release, deposit, and final-mile retention constraints.
- `course_and_geofence.csv`: flight-lane geometry, lateral containment, zone transitions, pilot alerts, geofence breach response, and recovery constraints.
- `tracker_integration.csv`: government tracker form factors, mass treatment, attachment, antenna placement, cable routing, and final-mile retention constraints.
- `safety_and_flight_termination.csv`: emergency procedures, kill switch, manual override, preflight safety checks, stop commands, and flight termination constraints.
- `regulatory_and_operations.csv`: FAA compliance, RPIC credentials, Remote ID, VLOS, staffing, flight windows, logs, check-in, and competition documentation constraints.
- `verification_and_test.csv`: verification planning, acceptance evidence, test readiness, data collection, reviews, and competition readiness gates.
- Future files should use the same CSV schema unless a class needs additional columns.

## Reference Images

DARPA reference images used during derivation are stored in `assets/`. These are supporting design references, not a substitute for the traceable CSV requirements.

## CSV Columns

- `id`: Unique derived requirement ID scoped to the file, such as `DR-MASS-001`.
- `parent_ids`: Semicolon-separated source IDs from `competition_requirements.csv`.
- `category`: Requirement class.
- `subsystem`: Engineering subsystem or concern.
- `requirement`: Derived engineering requirement.
- `design_parameter`: Parameter constrained or created by the requirement.
- `threshold`: Minimum acceptable or maximum allowed value.
- `objective`: Target value when different from the threshold; `TBD` means we need a design decision.
- `unit`: Unit of the threshold/objective.
- `verification_method`: Expected verification method, such as `analysis`, `inspection`, `test`, or `demonstration`.
- `rationale`: Why the requirement was derived.
- `status`: `draft`, `active`, or `needs-review`.
- `notes`: Assumptions, ambiguities, and follow-up details.
