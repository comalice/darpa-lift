"""Analytic geometry proxies for first-pass branch screening."""

from __future__ import annotations

import math
from typing import Any

from analysis.common.units import IN_TO_FT


def compute_geometry(case: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    if case["branch"] == "blended":
        return blended_geometry(case, candidate)
    if case["branch"] == "bwb":
        return bwb_geometry(case, candidate)
    raise ValueError(f"Unsupported branch: {case['branch']}")


def blended_geometry(case: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    propulsion = case["propulsion"]
    disk_diameter_ft = propulsion["propulsor_diameter_in"] * IN_TO_FT
    disk_area_ft2 = math.pi * (disk_diameter_ft / 2.0) ** 2
    total_disk_area_ft2 = disk_area_ft2 * propulsion["propulsor_count"]
    wing_area_ft2 = candidate["wing_area_ft2"]
    span_ft = candidate["span_ft"]
    aspect_ratio = span_ft**2 / wing_area_ft2
    mean_chord_ft = wing_area_ft2 / span_ft
    propulsor_positions = candidate.get("propulsor_positions_ft")
    if propulsor_positions is None:
        propulsor_positions = [
            {"x": candidate["propulsor_x_ft"], "y": y, "z": candidate["propulsor_z_ft"]}
            for y in candidate["propulsor_y_ft"]
        ]
    prop_y_abs_ft = [abs(position["y"]) for position in propulsor_positions]
    max_prop_y = max(prop_y_abs_ft, default=0.0)
    min_spacing = _minimum_spacing_2d(propulsor_positions)
    disk_overlap = min_spacing < disk_diameter_ft * 1.08
    span_clearance = (span_ft / 2.0 - max_prop_y) - disk_diameter_ft / 2.0
    ground_clearance = candidate["propulsor_z_ft"] - disk_diameter_ft / 2.0
    wing_interference = any(abs(position["x"] - candidate["wing_x_ft"]) < mean_chord_ft * 0.25 for position in propulsor_positions)
    return {
        "branch": "blended",
        "wing_area_ft2": wing_area_ft2,
        "span_ft": span_ft,
        "aspect_ratio": aspect_ratio,
        "mean_chord_ft": mean_chord_ft,
        "taper_ratio": candidate["taper_ratio"],
        "wing_x_ft": candidate["wing_x_ft"],
        "center_of_lift_x_ft": candidate["wing_x_ft"] + 0.25 * mean_chord_ft,
        "disk_diameter_ft": disk_diameter_ft,
        "disk_area_ft2": disk_area_ft2,
        "total_disk_area_ft2": total_disk_area_ft2,
        "propulsor_count": propulsion["propulsor_count"],
        "span_clearance_ft": span_clearance,
        "ground_clearance_ft": ground_clearance,
        "disk_overlap": disk_overlap,
        "propulsor_wing_interference": wing_interference,
        "propulsor_positions_ft": propulsor_positions,
    }


def bwb_geometry(case: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    length_ft = candidate["body_length_ft"]
    span_ft = candidate["span_ft"]
    ref_area_ft2 = candidate["reference_area_ft2"]
    slot_area_ft2 = candidate["slot_length_ft"] * candidate["slot_height_ft"]
    duct_area_ft2 = candidate["duct_area_ft2"]
    plenum_fraction = candidate["plenum_volume_ft3"] / (length_ft * span_ft * case["geometry"]["max_thickness_ft"])
    engine_fits = candidate["engine_x_ft"] < length_ft * 0.75 and candidate["engine_x_ft"] > length_ft * 0.15
    duct_fits = candidate["duct_length_ft"] <= length_ft * 1.35 and duct_area_ft2 <= case["geometry"]["max_duct_area_ft2"]
    thermal_keepout_fraction = case["fluid"]["thermal_keepout_volume_ft3"] / (length_ft * span_ft * case["geometry"]["max_thickness_ft"])
    return {
        "branch": "bwb",
        "body_length_ft": length_ft,
        "span_ft": span_ft,
        "reference_area_ft2": ref_area_ft2,
        "projected_lifting_area_ft2": ref_area_ft2 * case["aero"]["projected_area_factor"],
        "aspect_ratio_proxy": span_ft**2 / ref_area_ft2,
        "slot_area_ft2": slot_area_ft2,
        "duct_area_ft2": duct_area_ft2,
        "plenum_fraction": plenum_fraction,
        "thermal_keepout_fraction": thermal_keepout_fraction,
        "engine_fits": engine_fits,
        "duct_fits": duct_fits,
        "plenum_fits": plenum_fraction <= case["geometry"]["max_plenum_fraction"],
        "thermal_keepout_fits": thermal_keepout_fraction <= case["geometry"]["max_thermal_keepout_fraction"],
        "slot_angle_deg": candidate["slot_angle_deg"],
        "flap_area_ft2": candidate["flap_area_ft2"],
        "flap_deflection_deg": candidate["flap_deflection_deg"],
        "center_of_lift_x_ft": candidate["body_length_ft"] * case["aero"]["center_of_lift_fraction"],
    }


def _minimum_spacing(values: list[float]) -> float:
    if len(values) < 2:
        return 999.0
    return min(right - left for left, right in zip(values, values[1:]))


def _minimum_spacing_2d(positions: list[dict[str, float]]) -> float:
    if len(positions) < 2:
        return 999.0
    minimum = 999.0
    for left_index, left in enumerate(positions):
        for right in positions[left_index + 1 :]:
            distance = math.hypot(right["x"] - left["x"], right["y"] - left["y"])
            minimum = min(minimum, distance)
    return minimum
