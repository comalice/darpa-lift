"""Coarse static mechanical and mass-property gates."""

from __future__ import annotations

from typing import Any

from analysis.common.mass_properties import cg_margin


def solve_mechanics(
    case: dict[str, Any],
    candidate: dict[str, Any],
    geometry: dict[str, Any],
    mass: dict[str, Any],
    aero: dict[str, Any],
    fluid: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if case["branch"] == "blended":
        return blended_mechanics(case, candidate, geometry, mass, aero)
    if case["branch"] == "bwb":
        return bwb_mechanics(case, candidate, geometry, mass, aero, fluid or {})
    raise ValueError(f"Unsupported branch: {case['branch']}")


def blended_mechanics(case: dict[str, Any], candidate: dict[str, Any], geometry: dict[str, Any], mass: dict[str, Any], aero: dict[str, Any]) -> dict[str, Any]:
    propulsion = case["propulsion"]
    thrust_available_lbf = propulsion["static_thrust_per_prop_lbf"] * propulsion["propulsor_count"]
    loaded_margin = thrust_available_lbf / mass["loaded_gross_weight_lb"] - 1.0
    unloaded_margin = thrust_available_lbf / mass["unloaded_gross_weight_lb"] - 1.0
    loaded_cg_margin = cg_margin(case, mass["loaded_cg_x_ft"])
    unloaded_cg_margin = cg_margin(case, mass["unloaded_cg_x_ft"])
    return {
        "loaded_cg_x_ft": mass["loaded_cg_x_ft"],
        "unloaded_cg_x_ft": mass["unloaded_cg_x_ft"],
        "fuel_burn_cg_shift_ft": mass["fuel_burn_cg_shift_ft"],
        "payload_release_cg_shift_ft": mass["payload_release_cg_shift_ft"],
        "loaded_cg_margin_ft": loaded_cg_margin,
        "unloaded_cg_margin_ft": unloaded_cg_margin,
        "disk_loading_lb_ft2": mass["loaded_gross_weight_lb"] / geometry["total_disk_area_ft2"],
        "wing_loading_lb_ft2": aero["wing_loading_lb_ft2"],
        "static_thrust_available_lbf": thrust_available_lbf,
        "required_static_thrust_per_prop_lbf": mass["loaded_gross_weight_lb"] / propulsion["propulsor_count"],
        "loaded_thrust_margin_fraction": loaded_margin,
        "unloaded_thrust_margin_fraction": unloaded_margin,
        "hover_control_arm_ft": max(abs(y) for y in candidate["propulsor_y_ft"]),
        "propulsor_disk_clearance_ok": geometry["span_clearance_ft"] >= 0.0 and geometry["ground_clearance_ft"] >= 0.2 and not geometry["disk_overlap"],
        "landing_stance_plausible": candidate["landing_stance_width_ft"] >= 0.35 * geometry["span_ft"],
        "rough_load_path_corridor_exists": candidate["structure_corridor_width_ft"] >= case["mechanical"]["min_structure_corridor_width_ft"],
    }


def bwb_mechanics(
    case: dict[str, Any],
    candidate: dict[str, Any],
    geometry: dict[str, Any],
    mass: dict[str, Any],
    aero: dict[str, Any],
    fluid: dict[str, Any],
) -> dict[str, Any]:
    loaded_cg_margin = cg_margin(case, mass["loaded_cg_x_ft"])
    unloaded_cg_margin = cg_margin(case, mass["unloaded_cg_x_ft"])
    lift_margin = fluid.get("static_lift_margin_lb", aero.get("rough_lift_increment_lbf", 0.0) - mass["loaded_gross_weight_lb"])
    moment_limit = case["mechanical"]["pitch_moment_limit_lbf_ft"]
    return {
        "loaded_cg_x_ft": mass["loaded_cg_x_ft"],
        "unloaded_cg_x_ft": mass["unloaded_cg_x_ft"],
        "fuel_burn_cg_shift_ft": mass["fuel_burn_cg_shift_ft"],
        "payload_release_cg_shift_ft": mass["payload_release_cg_shift_ft"],
        "loaded_cg_margin_ft": loaded_cg_margin,
        "unloaded_cg_margin_ft": unloaded_cg_margin,
        "wing_loading_lb_ft2": mass["loaded_gross_weight_lb"] / geometry["projected_lifting_area_ft2"],
        "engine_fit": geometry["engine_fits"],
        "plenum_and_duct_fit": geometry["plenum_fits"] and geometry["duct_fits"],
        "thermal_keepout_fit": geometry["thermal_keepout_fits"],
        "flap_actuation_plausible": candidate["flap_deflection_deg"] <= case["mechanical"]["max_flap_deflection_deg"],
        "rough_load_path_corridor_exists": candidate["structure_corridor_width_ft"] >= case["mechanical"]["min_structure_corridor_width_ft"],
        "static_lift_margin_lb": lift_margin,
        "static_lift_margin_fraction": lift_margin / mass["loaded_gross_weight_lb"],
        "pitch_moment_proxy_lbf_ft": fluid.get("pitch_moment_proxy_lbf_ft", 0.0),
        "pitch_moment_margin_lbf_ft": moment_limit - abs(fluid.get("pitch_moment_proxy_lbf_ft", 0.0)),
    }


def gate_status(case: dict[str, Any], mass: dict[str, Any], geometry: dict[str, Any], aero: dict[str, Any], mechanical: dict[str, Any], fluid: dict[str, Any] | None = None) -> tuple[str, list[str]]:
    reasons: list[str] = []
    defer_reasons: list[str] = []
    if mass["hard_limit_margin_lb"] < 0.0:
        reasons.append("aircraft_weight_hard_limit_exceeded")
    if mechanical["loaded_cg_margin_ft"] < 0.0 or mechanical["unloaded_cg_margin_ft"] < 0.0:
        reasons.append("cg_outside_envelope")
    if case["branch"] == "blended":
        if mechanical["loaded_thrust_margin_fraction"] < case["mechanical"]["min_thrust_margin_fraction"]:
            reasons.append("insufficient_loaded_thrust_margin")
        if mechanical["disk_loading_lb_ft2"] > case["mechanical"]["max_disk_loading_lb_ft2"]:
            defer_reasons.append("high_disk_loading")
        if not mechanical["propulsor_disk_clearance_ok"]:
            reasons.append("propulsor_clearance_or_overlap")
        if aero["loaded_cruise_cl"] > case["aero"]["max_cruise_cl"]:
            defer_reasons.append("high_loaded_cruise_cl")
        if aero["propulsor_placement_flag"]:
            defer_reasons.append("propulsor_wing_interference_flag")
    else:
        fluid = fluid or {}
        if mechanical["static_lift_margin_fraction"] < case["mechanical"]["min_static_lift_margin_fraction"]:
            reasons.append("insufficient_static_lift_margin")
        if fluid.get("slot_mach", 0.0) > case["fluid"]["max_slot_mach"]:
            reasons.append("slot_mach_above_limit")
        if fluid.get("thermal_risk", False):
            defer_reasons.append("thermal_risk")
        if fluid.get("entrainment_ratio", 0.0) > case["fluid"].get("retain_entrainment_ratio_limit", 999.0):
            defer_reasons.append("high_entrainment_assumption")
        if mechanical["pitch_moment_margin_lbf_ft"] < 0.0:
            reasons.append("pitch_moment_untrimmed")
        for flag in ["engine_fit", "plenum_and_duct_fit", "thermal_keepout_fit", "flap_actuation_plausible", "rough_load_path_corridor_exists"]:
            if not mechanical[flag]:
                reasons.append(flag + "_failed")
    if reasons:
        return "reject", reasons
    if defer_reasons:
        return "defer", defer_reasons
    return "retain", ["coarse_gates_passed"]
