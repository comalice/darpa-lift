# Assumptions

This is a coarse screening model. It is intended to identify plausible architecture classes and obvious risks, not to predict final performance.

## Modeling Assumptions

- Aircraft weight is treated as the official competition aircraft weight denominator.
- Payload is the declared payload plate mass, excluding or including tracker only as noted by the candidate model inputs.
- Tracker mass is included in carried gross weight and added to scoring payload according to DARPA scoring treatment.
- Segment timing is approximated from cruise speeds and non-cruise time estimates.
- Climb, descent, payload deposit, and landing are represented as lumped non-cruise time estimates.
- Risk fields are qualitative and should influence recommendations but are not numerical physics.

## Known Limitations

- No rotor induced-power model.
- No wing lift/drag model.
- No structural mass model.
- No energy model beyond qualitative architecture notes.
- No controls or wind simulation.
- No payload swing or release dynamics.

Follow-on experiments should replace these coarse assumptions with propulsion, aero, mission, and payload-interface models.
