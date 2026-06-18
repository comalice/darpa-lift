# Decision

Status: draft

The first energy-budget pass shows that a battery-electric assumption of 220 Wh/kg usable specific energy is too mass-constraining for most 200 lb payload / 50 lb aircraft branches.

## Preliminary Findings

- Pure multirotor branches are rejected in this screen because cruise energy drives estimated battery mass above 43 lb, leaving less than 7 lb for non-energy aircraft mass.
- Lift-plus-cruise and compound branches reduce mission energy substantially but still require roughly 27-28 lb of battery mass at 220 Wh/kg usable specific energy, leaving about 22-23 lb for non-energy aircraft mass.
- The BWB powered-lift branch is rejected in this screen and should remain non-prioritized.
- The tiltrotor branch is deferred, not retained, because it still has high energy-system and transition risk and was already below the 4:1 score target in `MSN-0001`.

## Decision

Do not choose an architecture from this screen yet. Use this result to create a focused energy-system experiment comparing battery-electric, hybrid-electric, and fuel/engine assumptions for the winged and compound branches.

## Next Experiments

- `experiments/energy/0001_energy_storage_trade`: compare usable Wh/kg assumptions, hybrid/fuel alternatives, reserve policy, and non-energy aircraft mass budget.
- `experiments/propulsion/0002_motor_prop_catalog`: replace segment power placeholders with motor/prop data for retained lift layouts.
- `experiments/mission/0003_energy_sensitivity`: sweep payload, aircraft weight, cruise speed, reserve fraction, and specific energy assumptions.
