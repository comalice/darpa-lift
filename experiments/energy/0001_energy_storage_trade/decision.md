# Decision

Status: draft

## Preliminary Findings

- Current-pack battery-only energy systems remain mass-constrained for the winged and compound mission-energy demands.
- Aggressive 300 Wh/kg usable battery packs cross the coarse retain band, but should be treated as high risk until pack availability, discharge rate, thermal behavior, and reserve policy are verified.
- Conservative series-hybrid assumptions are still too heavy because generator mass dominates the aircraft weight budget.
- Aggressive series-hybrid assumptions also cross the coarse retain band for selected branches and deserve a focused follow-on.
- Fuel-cell hybrid is not competitive in this coarse screen because balance-of-plant mass and low specific power dominate.
- Pure multirotor and BWB powered-lift branches remain outside this trade and should not be revived from this experiment alone.

## Decision

Do not select a final aircraft architecture yet. Retain the winged and compound branches for both aggressive battery-pack verification and hybrid-focused follow-on work. Keep the tiltrotor branch deferred because transition and scoring risk remain unresolved even when the energy-system mass screen looks favorable.

## Next Experiments

- `experiments/propulsion/0002_motor_prop_catalog`: replace segment peak-power placeholders with motor, propeller, and lift-system data.
- `experiments/energy/0002_hybrid_architecture_detail`: evaluate generator, buffer battery, fuel mass, thermal rejection, throttle transient, and safety packaging.
- `experiments/mission/0003_energy_sensitivity`: sweep payload, aircraft weight, reserve fraction, cruise power, and usable energy assumptions.
