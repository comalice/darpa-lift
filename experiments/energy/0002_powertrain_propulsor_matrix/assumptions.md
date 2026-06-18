# Assumptions

## Scope

This experiment is a coarse early-elimination screen. It is meant to reject or defer obviously poor powertrain and propulsor paths, not to select a final design.

All seven aircraft branches from `MSN-0002` are included so that multirotor and BWB branches are tested against fuel and non-hybrid options, not only battery-electric assumptions.

## Fuel And Battery Mass

- Fuel mass is always included for fuel/electric hybrid and fuel-only architectures.
- Battery mass is always included for all-electric architectures and buffer-battery hybrid architectures.
- Fuel energy density is chemical lower-heating-value order-of-magnitude input.
- Conversion efficiency maps chemical fuel energy to usable shaft, electrical bus, or jet/blown-flow equivalent work.
- The model does not yet include fuel tank volume, unusable fuel, slosh, venting, fuel pump details, or fire-containment hardware beyond coarse fixed fuel-system mass.

## Power Conversion

- All-electric architectures size battery mass by energy and motor/ESC mass by peak power.
- Fuel/electric hybrid architectures size fuel mass, generator mass, buffer battery mass, and motor/ESC mass.
- Fuel-only architectures size fuel mass and engine/turbine mass, then add the applicable propulsor distribution mass.
- Direct jet and blown-slot options are treated as fuel-only turbine paths with no propeller gearbox, but with inlet/nozzle/duct/thermal installation mass.

## Propulsor And Distribution

- Motor + prop/rotor paths include motor/ESC mass and wiring/installation mass.
- Direct propeller paths may have low transmission mass if engine RPM is compatible.
- Geared propeller and turboshaft/turboprop paths include gearbox/reduction mass.
- Mechanical distributed shaft rotor paths include high shafting/clutch/gearbox mass and high control risk.
- Direct jet paths have no prop gearbox but are penalized for low-speed propulsive efficiency and thermal/noise/inlet risk.
- Blown slot or Coanda paths have no prop gearbox but are penalized for duct, plenum, slot, thermal, and lift-evidence risk.

## Compatibility

`compatibility.csv` is intentionally explicit. Combinations not listed are rejected as `not_listed` so physically nonsensical pairings do not accidentally score well.

## Recommendation Bands

- `retain`: compatible, total powertrain mass is at or below 25 lb, remaining non-powertrain mass is at least 25 lb, and combined risk is not very high.
- `defer`: compatible or explicitly deferred, total powertrain mass is at or below 32 lb, remaining non-powertrain mass is at least 18 lb, and the path is not an obvious dead end.
- `reject`: incompatible, mass-infeasible, or too risk-heavy for this stage.

These bands are intentionally conservative because the remaining aircraft mass must cover structure, payload interface, landing gear, avionics, controls, cooling, wiring, fasteners, and test margin.
