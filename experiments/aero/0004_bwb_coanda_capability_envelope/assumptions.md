# Assumptions

## Scope

This experiment treats BWB/Coanda as a split-mode aircraft:

- Coanda/slot/flap powered lift is used for ascent, descent, payload-deposit, and landing-control segments.
- BWB aerodynamic lift is used for loaded and unloaded cruise.
- Electric ducted fan and Jet-A flow-source paths are compared at the same useful powered-lift loading assumptions.

## Powered-Lift Benefit

- Coanda/slot/flap benefit is represented by useful powered-lift loading in `lb/kW`.
- Candidate values span conservative, nominal, and optimistic cases based on `AERO-0003`, where retained cases landed near 5.6-6.6 lb/kW.
- The model applies a lift margin factor to loaded gross weight before sizing peak powered-lift flow.
- Descent and payload-deposit segments use fractional powered-lift settings instead of peak lift flow.

## Cruise Model

- Cruise power is estimated from a BWB drag polar using planform area, aspect ratio, Oswald efficiency, `CD0`, speed, and propulsive efficiency.
- Cruise is a lower-power state and does not size the powered-lift flow source unless it exceeds peak Coanda demand.

## Powertrain Model

- Source mass is sized from useful peak output and installed useful specific power.
- Battery cases size storage from useful mission energy, reserve fraction, and usable battery-to-useful-output efficiency.
- Jet-A cases size fuel from useful mission energy, reserve fraction, fuel energy density, and useful output conversion efficiency.
- Fixed installation mass represents minimal mounts, controls, fuel handling, or electrical integration only.

## Known Limitations

- No duct pressure loss model.
- No slot height, plenum pressure, or jet attachment/separation model.
- No hot-section, duct, or plenum heat-resistance penalty.
- No fan, compressor, turbine, or EDF catalog evidence.
- No acoustic, ingestion, or ground-effect model.
- No structural volume, hinge moment, or flap-load model.
- No transition dynamics or flight-control authority model.

This experiment is intended to bound whether the branch is worth deeper flow-path geometry and component-catalog work, not to validate a BWB/Coanda design.
