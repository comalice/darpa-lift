# Decision

Status: draft

## Preliminary Findings

- Fuel mass is explicitly included in this experiment and is not the limiting term for most fuel-based paths.
- Engine, generator, transmission, duct, thermal, and fixed installation mass dominate fuel/electric hybrid and fuel-only comparisons.
- The only retained case in this coarse pass is `compound_10x34_medium_wing` with `gasoline_direct_shaft` and `direct_engine_prop`, at roughly 24 lb powertrain mass and 26 lb non-powertrain budget.
- Aggressive battery-electric, gasoline hybrid-electric, Jet-A turbogenerator-electric, and Jet-A turboshaft/turboprop paths are generally deferred rather than retained because they need catalog evidence and still leave tight non-powertrain budgets.
- Fuel-only mechanical distributed multirotor paths are deferred at best and should be treated as likely elimination candidates unless a concrete lightweight transmission concept appears.
- Jet/direct-thrust and blown-slot/Coanda paths avoid propeller gearboxes but should remain deferred or rejected until low-speed thrust/lift and thermal integration evidence exists.
- The BWB powered-lift branch remains rejected even with Jet-A/turbogenerator, direct-jet, and blown-slot provisions because ducted/blown installation mass and peak-power demand dominate.
- BWB and pure multirotor branches are included for robust comparison, not prioritized.

## Decision

Use this experiment as an early-elimination gate. Provisionally retain the compound/direct-gasoline-shaft path for direct-drive feasibility work. Defer aggressive battery-electric, gasoline hybrid-electric, Jet-A turbogenerator-electric, Jet-A turboshaft/turboprop, and pure-multirotor hybrid paths until catalog data replaces coarse assumptions. Do not revive BWB solely because fuel mass is low; it remains rejected in this screen.

## Next Experiments

- `experiments/propulsion/0002_motor_prop_catalog`: catalog motor, propeller, rotor, and ESC options for electric and hybrid-electric branches.
- `experiments/energy/0003_engine_generator_catalog`: catalog gasoline, diesel, Jet-A/turboshaft, and turbogenerator mass, power, fuel flow, and availability.
- `experiments/propulsion/0003_direct_drive_feasibility`: evaluate direct propeller, geared propeller, and mechanical distributed shaft feasibility.
