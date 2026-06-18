# Assumptions

This experiment treats the BWB blown-wing idea as a powered-lift special case, not as a rotor-disk multicopter.

## Concept

- A blended-wing-body planform provides wing area and integrated volume.
- During VTOL stages, powered flow over flaps or lift surfaces increases effective lift coefficient.
- Directed jets may carry some fraction of gross weight directly during vertical or near-vertical stages.
- During forward flight, gates or flow paths open to reduce hover-mode losses and allow cruise thrust.

## Model

- Required wing area for powered-lift VTOL support is estimated from effective blown-flow dynamic pressure, blown effective CL, and the wing-supported fraction of loaded gross weight.
- Remaining loaded gross weight is assigned to directed jet lift fraction.
- Jet lift power is estimated from a coarse effective jet power loading in lb/kW.
- Cruise power is estimated using a simple drag polar with candidate CD0, aspect ratio, and Oswald efficiency.
- Flow-system mass is included within the candidate total aircraft weight and creates non-flow mass budget pressure.

## Known Limitations

- No CFD or jet/flap interaction model.
- No duct pressure loss model.
- No fan, compressor, or nozzle sizing.
- No transition dynamics.
- No ground-effect or hot-gas ingestion model.
- No acoustic or thermal model.
- No BWB structural model.

This experiment should only decide whether the concept deserves a dedicated low-order powered-lift/duct model.
