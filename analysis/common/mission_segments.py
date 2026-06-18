"""Segment-level mission simulation using explicit low-order formulas."""

from __future__ import annotations

from typing import Any

from analysis.common.static_aero import induced_hover_power_kw
from analysis.common.units import FT_PER_NMI


def run_segments(
    case: dict[str, Any],
    candidate: dict[str, Any],
    geometry: dict[str, Any],
    mass: dict[str, Any],
    aero: dict[str, Any],
    mechanical: dict[str, Any],
    fluid: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    fluid = fluid or {}
    fuel_remaining_lb = mass["fuel_lb"]
    payload_attached = True
    rows: list[dict[str, Any]] = []
    for segment in case["mission"]["segments"]:
        gross_weight_lb = _gross_weight_for_segment(segment["state"], mass, fuel_remaining_lb, payload_attached)
        time_min = _segment_time_min(case, segment)
        distance_nmi = segment["distance_nmi"]
        power_kw = _segment_power_kw(case, segment, gross_weight_lb, geometry, aero, mechanical, fluid)
        energy_kwh = power_kw * time_min / 60.0
        fuel_used_lb = energy_kwh / case["mission"]["fuel_energy_kwh_per_lb"]
        fuel_remaining_lb = max(0.0, fuel_remaining_lb - fuel_used_lb)
        if segment["kind"] == "deposit":
            payload_attached = False
        lift_margin = _lift_margin(case, gross_weight_lb, geometry, mechanical, fluid)
        cg_margin = min(mechanical["loaded_cg_margin_ft"], mechanical["unloaded_cg_margin_ft"])
        pass_segment = fuel_remaining_lb >= 0.0 and lift_margin >= segment.get("min_lift_margin_fraction", -0.05) and cg_margin >= 0.0
        failure_reason = "" if pass_segment else "fuel_lift_or_cg_margin"
        rows.append(
            {
                "segment_id": segment["id"],
                "name": segment["name"],
                "kind": segment["kind"],
                "state": segment["state"],
                "pass": pass_segment,
                "time_min": time_min,
                "distance_nmi": distance_nmi,
                "fuel_used_lb": fuel_used_lb,
                "fuel_remaining_lb": fuel_remaining_lb,
                "peak_power_kw": power_kw,
                "lift_or_thrust_margin_fraction": lift_margin,
                "cg_margin_ft": cg_margin,
                "moment_or_control_margin": _moment_margin(case, mechanical),
                "failure_reason": failure_reason,
            }
        )
    return rows


def _gross_weight_for_segment(state: str, mass: dict[str, Any], fuel_remaining_lb: float, payload_attached: bool) -> float:
    aircraft_without_fuel = mass["aircraft_weight_lb"] - mass["fuel_lb"]
    weight = aircraft_without_fuel + fuel_remaining_lb
    if state == "loaded" and payload_attached:
        weight += mass["payload_lb"]
    return weight


def _segment_time_min(case: dict[str, Any], segment: dict[str, Any]) -> float:
    if segment["kind"] == "cruise":
        speed_kt = case["mission"]["loaded_cruise_speed_kt"] if segment["state"] == "loaded" else case["mission"]["unloaded_cruise_speed_kt"]
        return segment["distance_nmi"] / speed_kt * 60.0
    return segment["time_min"]


def _segment_power_kw(
    case: dict[str, Any],
    segment: dict[str, Any],
    gross_weight_lb: float,
    geometry: dict[str, Any],
    aero: dict[str, Any],
    mechanical: dict[str, Any],
    fluid: dict[str, Any],
) -> float:
    if segment["kind"] == "cruise":
        base = aero["loaded_cruise_power_kw"] if segment["state"] == "loaded" else aero.get("unloaded_cruise_power_kw", aero["loaded_cruise_power_kw"] * 0.8)
        return base * segment.get("power_factor", 1.0)
    if case["branch"] == "blended":
        hover = induced_hover_power_kw(gross_weight_lb, geometry["total_disk_area_ft2"], case["propulsion"]["hover_efficiency"])
        return hover * segment.get("power_factor", 1.0)
    source_power = fluid.get("source_power_kw", case["fluid"]["fallback_source_power_kw"])
    return source_power * segment.get("power_factor", 1.0)


def _lift_margin(case: dict[str, Any], gross_weight_lb: float, geometry: dict[str, Any], mechanical: dict[str, Any], fluid: dict[str, Any]) -> float:
    if case["branch"] == "blended":
        thrust_available = mechanical["static_thrust_available_lbf"]
        return thrust_available / gross_weight_lb - 1.0
    static_lift = fluid.get("static_lift_proxy_lbf", gross_weight_lb + mechanical.get("static_lift_margin_lb", 0.0))
    return static_lift / gross_weight_lb - 1.0


def _moment_margin(case: dict[str, Any], mechanical: dict[str, Any]) -> float:
    if case["branch"] == "bwb":
        return mechanical["pitch_moment_margin_lbf_ft"]
    return mechanical["hover_control_arm_ft"]
