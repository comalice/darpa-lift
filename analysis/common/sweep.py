"""Candidate evaluation and ranking helpers."""

from __future__ import annotations

from typing import Any

from analysis.common.geometry import compute_geometry
from analysis.common.io import flatten
from analysis.common.mass_properties import compute_mass_properties
from analysis.common.mission_segments import run_segments
from analysis.common.static_aero import solve_aero, solve_bwb_fluid
from analysis.common.static_mech import gate_status, solve_mechanics
from analysis.common.whole_mission import aggregate_mission


def evaluate_candidate(case: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    geometry = compute_geometry(case, candidate)
    mass = compute_mass_properties(case, candidate)
    fluid = solve_bwb_fluid(case, candidate, geometry, mass) if case["branch"] == "bwb" else {}
    aero = solve_aero(case, candidate, geometry, mass)
    mechanical = solve_mechanics(case, candidate, geometry, mass, aero, fluid)
    static_status, reasons = gate_status(case, mass, geometry, aero, mechanical, fluid)
    segments = run_segments(case, candidate, geometry, mass, aero, mechanical, fluid)
    mission = aggregate_mission(case, mass, segments, static_status, reasons)
    status = mission["mission_status"]
    result = {
        "candidate_id": candidate["candidate_id"],
        "branch": case["branch"],
        "status": status,
        "reasons": ";".join(mission["hard_mission_gate_failures"] or reasons),
        **flatten("candidate", candidate),
        **flatten("geometry", geometry),
        **flatten("mass", mass),
        **flatten("aero", aero),
        **flatten("fluid", fluid),
        **flatten("mechanical", mechanical),
        **flatten("mission", mission),
    }
    result["_detail"] = {
        "candidate": candidate,
        "geometry": geometry,
        "mass": mass,
        "aero": aero,
        "fluid": fluid,
        "mechanical": mechanical,
        "segments": segments,
        "mission": mission,
    }
    return result


def rank_results(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rank = {"retain": 2, "defer": 1, "reject": 0}
    return sorted(
        rows,
        key=lambda row: (
            rank.get(row["status"], 0),
            float(row["mission_payload_to_aircraft_weight_score"]),
            -float(row["mission_total_fuel_used_lb"]),
            float(row["mission_minimum_lift_or_thrust_margin_fraction"]),
        ),
        reverse=True,
    )


def public_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{key: value for key, value in row.items() if key != "_detail"} for row in rows]
