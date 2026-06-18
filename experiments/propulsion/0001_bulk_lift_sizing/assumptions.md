# Assumptions

This is a coarse bulk-lift sizing experiment for early architecture screening.

## Model

- Rotor disks are modeled as ideal actuator disks with an empirical figure of merit.
- Hover induced power is estimated from loaded gross weight and total disk area.
- Climb power adds the useful rate-of-climb power term to hover induced power.
- Required thrust is computed from loaded gross weight and target thrust-to-weight ratio.
- Per-rotor thrust is total required thrust divided by rotor count.
- Disk loading is loaded gross weight divided by total disk area.

## Constants

- Air density uses sea-level standard atmosphere: 1.225 kg/m^3.
- 1 lb-force = 4.4482216152605 N.
- 1 ft = 0.3048 m.

## Known Limitations

- No propeller blade geometry.
- No motor, ESC, battery, or thermal model.
- No rotor interaction losses.
- No forward-flight propulsive efficiency.
- No acoustic, tip-speed, or structural blade limits.
- No control allocation model.

Follow-on propulsion experiments should add motor/prop catalogs, voltage/current limits, energy storage mass, thermal constraints, and measured static thrust data.
