"""Coarse static aerodynamic and BWB fluid checks."""

from __future__ import annotations

import math
from typing import Any

from analysis.common.units import FT2_TO_M2, KNOT_TO_FT_S, LB_TO_N, RHO_KG_M3, RHO_SLUG_FT3, SPEED_OF_SOUND_FT_S


def solve_aero(case: dict[str, Any], candidate: dict[str, Any], geometry: dict[str, Any], mass: dict[str, Any]) -> dict[str, Any]:
    if case["branch"] == "blended":
        return blended_aero(case, candidate, geometry, mass)
    if case["branch"] == "bwb":
        return bwb_aero(case, candidate, geometry, mass)
    raise ValueError(f"Unsupported branch: {case['branch']}")


def blended_aero(case: dict[str, Any], candidate: dict[str, Any], geometry: dict[str, Any], mass: dict[str, Any]) -> dict[str, Any]:
    aero = case["aero"]
    speed_ft_s = case["mission"]["loaded_cruise_speed_kt"] * KNOT_TO_FT_S
    unloaded_speed_ft_s = case["mission"]["unloaded_cruise_speed_kt"] * KNOT_TO_FT_S
    q = 0.5 * RHO_SLUG_FT3 * speed_ft_s**2
    q_unloaded = 0.5 * RHO_SLUG_FT3 * unloaded_speed_ft_s**2
    area = geometry["wing_area_ft2"]
    ar = geometry["aspect_ratio"]
    e = aero["oswald_efficiency"]
    cl_loaded = mass["loaded_gross_weight_lb"] / (q * area)
    cl_unloaded = mass["unloaded_gross_weight_lb"] / (q_unloaded * area)
    k = 1.0 / (math.pi * e * ar)
    cd_loaded = aero["cd0"] + k * cl_loaded**2 + aero["payload_drag_cd"]
    cd_unloaded = aero["cd0"] + k * cl_unloaded**2
    drag_loaded_lbf = q * area * cd_loaded
    drag_unloaded_lbf = q_unloaded * area * cd_unloaded
    cruise_power_kw = drag_loaded_lbf * speed_ft_s / (550.0 * aero["propulsive_efficiency"]) * 0.7457
    unloaded_cruise_power_kw = drag_unloaded_lbf * unloaded_speed_ft_s / (550.0 * aero["propulsive_efficiency"]) * 0.7457
    return {
        "branch": "blended",
        "wing_loading_lb_ft2": mass["loaded_gross_weight_lb"] / area,
        "unloaded_wing_loading_lb_ft2": mass["unloaded_gross_weight_lb"] / area,
        "loaded_cruise_cl": cl_loaded,
        "unloaded_cruise_cl": cl_unloaded,
        "drag_polar_cd0": aero["cd0"],
        "drag_polar_k": k,
        "loaded_cruise_cd": cd_loaded,
        "unloaded_cruise_cd": cd_unloaded,
        "loaded_cruise_drag_lbf": drag_loaded_lbf,
        "unloaded_cruise_drag_lbf": drag_unloaded_lbf,
        "loaded_cruise_power_kw": cruise_power_kw,
        "unloaded_cruise_power_kw": unloaded_cruise_power_kw,
        "payload_drag_sensitivity_cd": aero["payload_drag_cd"],
        "center_of_pressure_x_ft": geometry["center_of_lift_x_ft"],
        "propulsor_placement_flag": geometry["disk_overlap"] or geometry["propulsor_wing_interference"] or geometry["ground_clearance_ft"] < 0.2,
    }


def bwb_aero(case: dict[str, Any], candidate: dict[str, Any], geometry: dict[str, Any], mass: dict[str, Any]) -> dict[str, Any]:
    aero = case["aero"]
    speed_ft_s = case["mission"]["loaded_cruise_speed_kt"] * KNOT_TO_FT_S
    q = 0.5 * RHO_SLUG_FT3 * speed_ft_s**2
    area = geometry["projected_lifting_area_ft2"]
    cl_body = mass["loaded_gross_weight_lb"] / (q * area)
    cd = aero["cd0"] + aero["induced_k"] * cl_body**2 + aero["duct_drag_cd"]
    drag_lbf = q * area * cd
    power_kw = drag_lbf * speed_ft_s / (550.0 * aero["propulsive_efficiency"]) * 0.7457
    return {
        "branch": "bwb",
        "projected_lifting_area_ft2": area,
        "loaded_cruise_cl_proxy": cl_body,
        "loaded_cruise_cd_proxy": cd,
        "loaded_cruise_drag_lbf": drag_lbf,
        "loaded_cruise_power_kw": power_kw,
        "rough_lift_increment_lbf": q * area * aero["flap_delta_cl_proxy"],
        "center_of_pressure_x_ft": geometry["center_of_lift_x_ft"],
    }


def solve_bwb_fluid(case: dict[str, Any], candidate: dict[str, Any], geometry: dict[str, Any], mass: dict[str, Any]) -> dict[str, Any]:
    fluid = case["fluid"]
    mass_flow_kg_s = candidate["source_mass_flow_kg_s"]
    duct_area_m2 = geometry["duct_area_ft2"] * FT2_TO_M2
    slot_area_m2 = geometry["slot_area_ft2"] * FT2_TO_M2
    duct_velocity_m_s = mass_flow_kg_s / (RHO_KG_M3 * max(duct_area_m2, 1e-6))
    slot_velocity_m_s = mass_flow_kg_s / (RHO_KG_M3 * max(slot_area_m2, 1e-6)) * candidate["discharge_coefficient"]
    slot_mach = slot_velocity_m_s / 340.3
    pressure_loss_pa = candidate["duct_loss_coeff"] * 0.5 * RHO_KG_M3 * duct_velocity_m_s**2
    source_power_kw = candidate["source_power_kw"]
    jet_thrust_n = mass_flow_kg_s * slot_velocity_m_s
    entrained_lift_lbf = jet_thrust_n * candidate["entrainment_ratio"] * math.sin(math.radians(candidate["slot_angle_deg"])) / LB_TO_N
    flap_lift_lbf = geometry["flap_area_ft2"] * fluid["flap_lift_lbf_per_ft2"] * (candidate["flap_deflection_deg"] / fluid["reference_flap_deflection_deg"])
    static_lift_lbf = entrained_lift_lbf + flap_lift_lbf
    pitch_moment_lbf_ft = static_lift_lbf * (geometry["center_of_lift_x_ft"] - mass["loaded_cg_x_ft"])
    thermal_risk = candidate["source_exit_temp_f"] > fluid["thermal_warning_temp_f"] or not geometry["thermal_keepout_fits"]
    return {
        "branch": "bwb",
        "source_mass_flow_kg_s": mass_flow_kg_s,
        "source_power_kw": source_power_kw,
        "duct_velocity_m_s": duct_velocity_m_s,
        "duct_pressure_loss_pa": pressure_loss_pa,
        "plenum_pressure_pa_proxy": max(0.0, fluid["source_total_pressure_pa"] - pressure_loss_pa),
        "slot_velocity_m_s": slot_velocity_m_s,
        "slot_velocity_ft_s": slot_velocity_m_s * 3.28084,
        "slot_mach": slot_mach,
        "entrainment_ratio": candidate["entrainment_ratio"],
        "entrained_lift_lbf": entrained_lift_lbf,
        "flap_lift_lbf": flap_lift_lbf,
        "static_lift_proxy_lbf": static_lift_lbf,
        "static_lift_margin_lb": static_lift_lbf - mass["loaded_gross_weight_lb"],
        "pitch_moment_proxy_lbf_ft": pitch_moment_lbf_ft,
        "thermal_risk": thermal_risk,
        "source_exit_temp_f": candidate["source_exit_temp_f"],
    }


def induced_hover_power_kw(weight_lbf: float, disk_area_ft2: float, efficiency: float) -> float:
    induced_velocity_ft_s = (weight_lbf / (2.0 * RHO_SLUG_FT3 * max(disk_area_ft2, 1e-6))) ** 0.5
    return weight_lbf * induced_velocity_ft_s / (550.0 * max(efficiency, 1e-6)) * 0.7457


def mach_from_ft_s(speed_ft_s: float) -> float:
    return speed_ft_s / SPEED_OF_SOUND_FT_S
