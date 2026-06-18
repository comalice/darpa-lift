# Assumptions

This is a coarse segment-level mission timing screen.

## Mission Segments

The mission is modeled as:

1. Loaded ascent.
2. Loaded cruise for 4 nmi.
3. Loaded descent.
4. Payload deposit.
5. Unloaded ascent with tracker retained.
6. Unloaded cruise for 1 nmi.
7. Unloaded descent.
8. Final landing and power cut.

## Model

- Candidate aircraft weight is the official aircraft scoring denominator.
- Scoring payload includes payload plus tracker.
- Loaded gross weight is aircraft plus payload plus tracker.
- Unloaded gross weight is aircraft plus tracker.
- Segment cruise times are computed from segment distances and candidate speeds.
- Ascent, descent, payload deposit, and landing times are candidate estimates.
- Ascent/descent distance limits are checked from candidate distance estimates.
- Risk score is qualitative and does not represent physics.

## Known Limitations

- No energy model.
- No wind model.
- No lane-keeping model.
- No payload swing or release dynamics.
- No transition dynamics.
- No propulsion thermal model.

This experiment should identify which architecture families deserve detailed energy and controls modeling next.
