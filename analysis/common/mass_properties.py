"""Component-weighted mass properties and CG shifts."""

from __future__ import annotations

from typing import Any


def compute_mass_properties(case: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    components = list(case["mass"]["components"])
    fuel = case["mass"]["fuel"]
    payload = case["mass"]["payload"]
    tracker = case["mass"].get("tracker", {"mass_lb": 0.0, "x_ft": 0.0})
    reserve_fraction = case["mission"]["reserve_fraction"]
    full_components = components + [fuel, tracker]
    aircraft_weight_lb = sum(component["mass_lb"] for component in full_components)
    fuel_reserve = {**fuel, "mass_lb": fuel["mass_lb"] * reserve_fraction}
    burned_components = components + [fuel_reserve, tracker]
    aircraft_burned_lb = sum(component["mass_lb"] for component in burned_components)

    loaded_components = full_components + [payload]
    unloaded_components = full_components
    post_release_components = full_components
    burned_loaded_components = burned_components + [payload]
    burned_unloaded_components = burned_components
    loaded_cg = _cg(loaded_components)
    unloaded_cg = _cg(unloaded_components)
    burned_loaded_cg = _cg(burned_loaded_components)
    burned_unloaded_cg = _cg(burned_unloaded_components)
    post_release_cg = _cg(post_release_components)
    return {
        "aircraft_weight_lb": aircraft_weight_lb,
        "aircraft_weight_after_burn_lb": aircraft_burned_lb,
        "payload_lb": payload["mass_lb"],
        "tracker_lb": tracker["mass_lb"],
        "fuel_lb": fuel["mass_lb"],
        "reserve_fuel_lb": fuel_reserve["mass_lb"],
        "loaded_gross_weight_lb": sum(component["mass_lb"] for component in loaded_components),
        "unloaded_gross_weight_lb": sum(component["mass_lb"] for component in unloaded_components),
        "final_unloaded_gross_weight_lb": sum(component["mass_lb"] for component in burned_unloaded_components),
        "loaded_cg_x_ft": loaded_cg,
        "unloaded_cg_x_ft": unloaded_cg,
        "burned_loaded_cg_x_ft": burned_loaded_cg,
        "burned_unloaded_cg_x_ft": burned_unloaded_cg,
        "fuel_burn_cg_shift_ft": burned_loaded_cg - loaded_cg,
        "payload_release_cg_shift_ft": post_release_cg - loaded_cg,
        "payload_release_cg_x_ft": post_release_cg,
        "component_mass_sum_lb": aircraft_weight_lb,
        "weight_target_margin_lb": case["mass"]["aircraft_weight_target_lb"] - aircraft_weight_lb,
        "hard_limit_margin_lb": case["mass"]["aircraft_weight_hard_limit_lb"] - aircraft_weight_lb,
    }


def cg_margin(case: dict[str, Any], cg_x_ft: float) -> float:
    envelope = case["mass"]["cg_envelope_x_ft"]
    return min(cg_x_ft - envelope[0], envelope[1] - cg_x_ft)


def _cg(components: list[dict[str, Any]]) -> float:
    total = sum(component["mass_lb"] for component in components)
    if total <= 0.0:
        return 0.0
    return sum(component["mass_lb"] * component["x_ft"] for component in components) / total
