# Assumptions

This experiment uses coarse segment powers and times to estimate mission energy and energy-storage mass pressure.

## Model

- Segment energy is `power_kw * time_min / 60`.
- Total required energy includes a reserve fraction.
- Energy storage mass is estimated from usable specific energy.
- Energy storage mass is part of aircraft competition weight.
- Candidate aircraft weight is treated as the total target aircraft weight, including energy storage.
- Remaining non-energy mass budget is aircraft weight minus estimated energy storage mass.
- Hover/climb power values are informed by `PROP-0001`.
- Wing cruise power values are informed by `AERO-0001`.
- BWB flow power values are informed by `AERO-0003`.

## Known Limitations

- No battery voltage/current model.
- No fuel engine brake-specific fuel consumption model.
- No thermal model.
- No motor/ESC efficiency stack.
- No reserve policy validation.
- No wind, maneuvering, or transition energy dynamics.

This experiment is intended to expose energy mass pressure and identify which branches need more detailed energy-system modeling.
