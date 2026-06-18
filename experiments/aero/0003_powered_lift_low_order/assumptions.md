# Assumptions

This experiment replaces the `AERO-0002` effective blown CL placeholder with a coarse powered-lift model.

## Model

- Flow power drives an idealized jet stream with selected jet velocity and fan efficiency.
- Jet mass flow is estimated from kinetic power: `mdot = 2 * eta * P / V^2`.
- Vertical momentum lift is estimated from jet momentum, flap deflection, and turning efficiency.
- Blown circulation lift is estimated from jet dynamic pressure over a blown surface area and a candidate circulation lift coefficient.
- Total powered lift is vertical momentum lift plus blown circulation lift.
- Total powered lift is compared to loaded gross weight.
- Flow-system mass is included in total aircraft weight and creates remaining non-flow mass budget pressure.

## Known Limitations

- No duct pressure loss model.
- No fan map or compressor model.
- No ground effect.
- No hot-gas ingestion.
- No jet attachment/separation model.
- No flap structural or hinge moment model.
- No transition dynamics.
- No actual BWB geometry.

This experiment should either keep the concept deferred for future powered-lift analysis or let us put it aside without biasing the main rotor/wing architecture path.
