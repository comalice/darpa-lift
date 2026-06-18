# Assumptions

## Triage Policy

- Baseline retained cases with retained sweep points advance to branch-specific power scaling.
- Baseline rejected cases with zero retained sweep points are rejected from near-term architecture work.
- Cases with zero retained sweep points and high unresolved risk are rejected for this triage round.
- Cases with retained sweep points but high unresolved physics are deferred rather than selected.
- Failed downstream evidence gates override coarse retained/deferred sweep evidence.

## Sweep Model

- Sweep axes are payload, aircraft weight, reserve fraction, and cruise-speed scale.
- Loaded powered-lift segment powers scale linearly with loaded gross weight.
- Unloaded powered-lift segment powers scale linearly with unloaded gross weight.
- Cruise powers scale with gross weight^0.6 and cruise speed^3.
- Phase times, ascent/descent distances, and payload-deposit time remain fixed except cruise time, which follows cruise speed.

## Known Limits

- This is architecture triage, not final sizing.
- Branch-specific rotor, propeller, wing, transition, and BWB/Coanda physics are intentionally deferred.
- Catalog rows remain coarse and need vendor/component evidence before final selection.
- BWB/Coanda Jet-A retained points exclude heat/plenum/duct penalties and should not be treated as selected.
- BWB/Coanda Jet-A is rejected when `AERO-0005` and `AERO-0006` evidence is included because explicit fluid-power losses collapse the assumed-power case and JetCat-backed source power does not rescue the low-speed lift requirement.
