# Assumptions

This is a coarse wing/cruise trade model.

## Model

- Winged candidates use a parabolic drag polar: `CD = CD0 + CL^2 / (pi * e * AR)`.
- Cruise power is drag times velocity divided by propulsive efficiency.
- Loaded and unloaded cruise are evaluated separately because mass changes after payload drop.
- Wing mass is treated as part of the total aircraft competition weight for each candidate.
- Candidate total aircraft weight includes the wing; non-wing aircraft mass remaining is computed for budget pressure.
- Baseline no-wing cruise power is provided as an assumed reference, not computed from rotor physics.

## Known Limitations

- No airfoil-specific stall or Reynolds analysis.
- No stability, trim, or control-surface analysis.
- No wing structural sizing beyond a mass estimate input and total aircraft weight budget pressure.
- No drag from payload stack, rotor pylons, landing gear, or tracker antennas beyond candidate CD0 assumptions.
- No transition penalty from vertical to forward flight.

Follow-on aero experiments should add OpenVSP/VSPAERO or similar low-order aero analysis if winged concepts survive this screen.
