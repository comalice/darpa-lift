# AERO-0007 Assumptions

- Uses only the `JTC-P1000-PRO` row from `catalog/jetcat_pro_turbines.csv`.
- Gross vertical-lift targets are aircraft weight plus tracker plus either minimum payload or stretch payload.
- Direct turbine thrust is reported as a reference, but is not added to mixed-flow slot momentum.
- Slot mixed-flow lift uses available exhaust power, nozzle-to-slot efficiency, primary mass flow, and entrained mass flow.
- Venturi suction uses entrained mass flow through an effective throat area, then applies a pressure coefficient over the wetted flap/BWB area.
- Combined lift is mixed-flow momentum plus venturi suction.
- The ideal actuator-disk lift over the same wetted area is reported as a sanity check, not as a hard proof.
- This model does not prove controllability, thermal survivability, pitching moment closure, ground ingestion tolerance, or stable Coanda attachment.
