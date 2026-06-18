"""Whole-mission aggregation for segment outputs."""

from __future__ import annotations

from typing import Any


def aggregate_mission(case: dict[str, Any], mass: dict[str, Any], segments: list[dict[str, Any]], status: str, reasons: list[str]) -> dict[str, Any]:
    total_time = sum(row["time_min"] for row in segments)
    total_distance = sum(row["distance_nmi"] for row in segments)
    total_fuel = sum(row["fuel_used_lb"] for row in segments)
    reserve_fuel = max(0.0, mass["fuel_lb"] - total_fuel)
    segment_failures = [row["segment_id"] for row in segments if not row["pass"]]
    hard_failures = [] if status == "retain" else list(reasons)
    if total_time > case["mission"]["mission_time_limit_min"]:
        hard_failures.append("mission_time_limit_exceeded")
    if reserve_fuel < mass["reserve_fuel_lb"]:
        hard_failures.append("fuel_reserve_below_policy")
    if segment_failures:
        hard_failures.append("segment_failures")
    mission_status = "reject" if hard_failures and status == "reject" else status
    if not hard_failures and status == "retain":
        mission_status = "retain"
    elif hard_failures and status != "reject":
        mission_status = "defer"
    return {
        "mission_status": mission_status,
        "total_time_min": total_time,
        "total_distance_nmi": total_distance,
        "total_fuel_used_lb": total_fuel,
        "fuel_remaining_lb": max(0.0, mass["fuel_lb"] - total_fuel),
        "reserve_fuel_lb": reserve_fuel,
        "payload_attached_final": False,
        "tracker_retained_final": True,
        "aircraft_mass_initial_lb": mass["aircraft_weight_lb"],
        "payload_mass_lb": mass["payload_lb"],
        "loaded_cg_x_ft": mass["loaded_cg_x_ft"],
        "unloaded_cg_x_ft": mass["unloaded_cg_x_ft"],
        "payload_to_aircraft_weight_score": (mass["payload_lb"] + mass["tracker_lb"]) / mass["aircraft_weight_lb"],
        "peak_power_kw": max(row["peak_power_kw"] for row in segments),
        "minimum_lift_or_thrust_margin_fraction": min(row["lift_or_thrust_margin_fraction"] for row in segments),
        "segment_failures": segment_failures,
        "hard_mission_gate_failures": hard_failures,
    }
