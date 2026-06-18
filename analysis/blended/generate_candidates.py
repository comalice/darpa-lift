"""Generate bounded blended VTOL candidates."""

from __future__ import annotations

from itertools import product
from typing import Any


def generate_candidates(case: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    sweep = case["sweep"]
    for index, (area, span, wing_x) in enumerate(product(sweep["wing_area_ft2"], sweep["span_ft"], sweep["wing_x_ft"]), start=1):
        prop_y = [-6.2, -3.1, 0.0, 3.1, 6.2]
        propulsor_positions = [
            {"x": -1.9, "y": y, "z": 1.8} for y in prop_y
        ] + [
            {"x": 1.9, "y": y, "z": 1.8} for y in prop_y
        ]
        rows.append(
            {
                "candidate_id": f"BLD-{index:03d}",
                "wing_area_ft2": area,
                "span_ft": span,
                "taper_ratio": 0.65,
                "wing_x_ft": wing_x,
                "propulsor_x_ft": 0.0,
                "propulsor_y_ft": [position["y"] for position in propulsor_positions],
                "propulsor_z_ft": 1.8,
                "propulsor_positions_ft": propulsor_positions,
                "landing_stance_width_ft": span * 0.45,
                "structure_corridor_width_ft": 0.55,
            }
        )
    return rows
