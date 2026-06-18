"""Generate bounded BWB/Coanda candidates."""

from __future__ import annotations

from itertools import product
from typing import Any


def generate_candidates(case: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    sweep = case["sweep"]
    for index, (area, slot_height, duct_loss, entrainment) in enumerate(
        product(sweep["reference_area_ft2"], sweep["slot_height_ft"], sweep["duct_loss_coeff"], sweep["entrainment_ratio"]),
        start=1,
    ):
        rows.append(
            {
                "candidate_id": f"BWB-{index:03d}",
                "reference_area_ft2": area,
                "body_length_ft": 7.0,
                "span_ft": 12.0,
                "engine_x_ft": 2.2,
                "plenum_volume_ft3": 10.0,
                "duct_length_ft": 8.5,
                "duct_bend_count": 3,
                "duct_area_ft2": 1.0,
                "duct_loss_coeff": duct_loss,
                "slot_length_ft": 18.0,
                "slot_height_ft": slot_height,
                "slot_angle_deg": 82.0,
                "flap_area_ft2": 8.0,
                "flap_deflection_deg": 35.0,
                "source_mass_flow_kg_s": 4.8,
                "source_power_kw": 95.0,
                "source_exit_temp_f": 900.0,
                "discharge_coefficient": 0.82,
                "entrainment_ratio": entrainment,
                "structure_corridor_width_ft": 0.65,
            }
        )
    return rows
