#!/usr/bin/env python3
"""Run AERO-0004 BWB Coanda capability-envelope screen."""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PARAMS = ROOT / "params_snapshot.csv"
CANDIDATES = ROOT / "candidates.csv"
RESULTS = ROOT / "results.csv"
REPORT = ROOT / "report.md"

AIR_DENSITY_KG_M3 = 1.225
LBF_TO_N = 4.4482216152605
FT2_TO_M2 = 0.09290304
KT_TO_M_S = 0.514444
KG_TO_LB = 2.20462262185
RISK_ORDER = {"low": 1, "medium": 2, "high": 3, "very_high": 4}


@dataclass(frozen=True)
class Candidate:
    id: str
    name: str
    powertrain_type: str
    risk: str
    aircraft_weight_lb: float
    powered_lift_loading_lb_per_kw: float
    lift_margin_fraction: float
    descent_power_fraction: float
    deposit_power_fraction: float
    landing_power_fraction: float
    loaded_ascent_time_min: float
    loaded_descent_time_min: float
    payload_deposit_time_min: float
    unloaded_ascent_time_min: float
    unloaded_descent_time_min: float
    landing_shutdown_time_min: float
    loaded_cruise_distance_nmi: float
    unloaded_cruise_distance_nmi: float
    loaded_cruise_speed_kt: float
    unloaded_cruise_speed_kt: float
    planform_area_ft2: float
    aspect_ratio: float
    oswald_efficiency: float
    cd0: float
    cruise_propulsive_efficiency: float
    usable_battery_wh_per_kg: float
    battery_to_useful_efficiency: float
    fuel_energy_wh_per_kg: float
    fuel_to_useful_efficiency: float
    source_specific_power_kw_per_kg: float
    fixed_powertrain_mass_lb: float
    notes: str


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def param_value(params: list[dict[str, str]], name: str) -> str:
    for row in params:
        if row["name"] == name:
            return row["value"]
    raise KeyError(name)


def candidate_from_row(row: dict[str, str]) -> Candidate:
    return Candidate(
        id=row["id"],
        name=row["name"],
        powertrain_type=row["powertrain_type"],
        risk=row["risk"],
        aircraft_weight_lb=float(row["aircraft_weight_lb"]),
        powered_lift_loading_lb_per_kw=float(row["powered_lift_loading_lb_per_kw"]),
        lift_margin_fraction=float(row["lift_margin_fraction"]),
        descent_power_fraction=float(row["descent_power_fraction"]),
        deposit_power_fraction=float(row["deposit_power_fraction"]),
        landing_power_fraction=float(row["landing_power_fraction"]),
        loaded_ascent_time_min=float(row["loaded_ascent_time_min"]),
        loaded_descent_time_min=float(row["loaded_descent_time_min"]),
        payload_deposit_time_min=float(row["payload_deposit_time_min"]),
        unloaded_ascent_time_min=float(row["unloaded_ascent_time_min"]),
        unloaded_descent_time_min=float(row["unloaded_descent_time_min"]),
        landing_shutdown_time_min=float(row["landing_shutdown_time_min"]),
        loaded_cruise_distance_nmi=float(row["loaded_cruise_distance_nmi"]),
        unloaded_cruise_distance_nmi=float(row["unloaded_cruise_distance_nmi"]),
        loaded_cruise_speed_kt=float(row["loaded_cruise_speed_kt"]),
        unloaded_cruise_speed_kt=float(row["unloaded_cruise_speed_kt"]),
        planform_area_ft2=float(row["planform_area_ft2"]),
        aspect_ratio=float(row["aspect_ratio"]),
        oswald_efficiency=float(row["oswald_efficiency"]),
        cd0=float(row["cd0"]),
        cruise_propulsive_efficiency=float(row["cruise_propulsive_efficiency"]),
        usable_battery_wh_per_kg=float(row["usable_battery_wh_per_kg"]),
        battery_to_useful_efficiency=float(row["battery_to_useful_efficiency"]),
        fuel_energy_wh_per_kg=float(row["fuel_energy_wh_per_kg"]),
        fuel_to_useful_efficiency=float(row["fuel_to_useful_efficiency"]),
        source_specific_power_kw_per_kg=float(row["source_specific_power_kw_per_kg"]),
        fixed_powertrain_mass_lb=float(row["fixed_powertrain_mass_lb"]),
        notes=row["notes"],
    )


def cruise_power_kw(weight_lb: float, speed_kt: float, candidate: Candidate) -> tuple[float, float, float]:
    area_m2 = candidate.planform_area_ft2 * FT2_TO_M2
    speed_m_s = speed_kt * KT_TO_M_S
    weight_n = weight_lb * LBF_TO_N
    q = 0.5 * AIR_DENSITY_KG_M3 * speed_m_s**2
    cl = weight_n / (q * area_m2)
    cd = candidate.cd0 + cl**2 / (math.pi * candidate.oswald_efficiency * candidate.aspect_ratio)
    drag_n = q * area_m2 * cd
    power_kw = drag_n * speed_m_s / candidate.cruise_propulsive_efficiency / 1000.0
    return power_kw, cl, cd


def segment_energy_kwh(power_kw: float, minutes: float) -> float:
    return power_kw * minutes / 60.0


def storage_mass_lb(candidate: Candidate, required_useful_energy_kwh: float) -> tuple[float, float]:
    if candidate.powertrain_type == "edf":
        stored_energy_kwh = required_useful_energy_kwh / candidate.battery_to_useful_efficiency
        mass_kg = stored_energy_kwh * 1000.0 / candidate.usable_battery_wh_per_kg
        return stored_energy_kwh, mass_kg * KG_TO_LB
    if candidate.powertrain_type == "jet_a":
        stored_energy_kwh = required_useful_energy_kwh / candidate.fuel_to_useful_efficiency
        mass_kg = stored_energy_kwh * 1000.0 / candidate.fuel_energy_wh_per_kg
        return stored_energy_kwh, mass_kg * KG_TO_LB
    raise ValueError(f"Unsupported powertrain type: {candidate.powertrain_type}")


def recommendation(score: float, total_powertrain_mass_lb: float, non_powertrain_budget_lb: float, risk: str) -> str:
    if score < 4.0:
        return "reject"
    risk_level = RISK_ORDER[risk]
    if total_powertrain_mass_lb <= 25.0 and non_powertrain_budget_lb >= 25.0 and risk_level <= 3:
        return "retain"
    if total_powertrain_mass_lb <= 36.0 and non_powertrain_budget_lb >= 14.0:
        return "defer"
    return "reject"


def evaluate(candidate: Candidate, params: list[dict[str, str]]) -> dict[str, str]:
    aircraft_weight_limit = float(param_value(params, "aircraft_weight_limit"))
    payload_lb = float(param_value(params, "stretch_payload_objective"))
    tracker_lb = float(param_value(params, "olympic_tracker_mass"))
    loaded_weight_lb = candidate.aircraft_weight_lb + payload_lb + tracker_lb
    unloaded_weight_lb = candidate.aircraft_weight_lb + tracker_lb
    scoring_payload_lb = payload_lb + tracker_lb
    score = scoring_payload_lb / candidate.aircraft_weight_lb

    loaded_peak_flow_kw = loaded_weight_lb * candidate.lift_margin_fraction / candidate.powered_lift_loading_lb_per_kw
    unloaded_peak_flow_kw = unloaded_weight_lb * candidate.lift_margin_fraction / candidate.powered_lift_loading_lb_per_kw
    loaded_descent_flow_kw = loaded_peak_flow_kw * candidate.descent_power_fraction
    unloaded_descent_flow_kw = unloaded_peak_flow_kw * candidate.descent_power_fraction
    deposit_flow_kw = loaded_peak_flow_kw * candidate.deposit_power_fraction
    landing_flow_kw = unloaded_peak_flow_kw * candidate.landing_power_fraction

    loaded_cruise_power_kw, loaded_cruise_cl, loaded_cruise_cd = cruise_power_kw(
        loaded_weight_lb, candidate.loaded_cruise_speed_kt, candidate
    )
    unloaded_cruise_power_kw, unloaded_cruise_cl, unloaded_cruise_cd = cruise_power_kw(
        unloaded_weight_lb, candidate.unloaded_cruise_speed_kt, candidate
    )
    peak_useful_power_kw = max(loaded_peak_flow_kw, loaded_cruise_power_kw)
    source_mass_lb = peak_useful_power_kw / candidate.source_specific_power_kw_per_kg * KG_TO_LB

    loaded_cruise_time_min = candidate.loaded_cruise_distance_nmi / candidate.loaded_cruise_speed_kt * 60.0
    unloaded_cruise_time_min = candidate.unloaded_cruise_distance_nmi / candidate.unloaded_cruise_speed_kt * 60.0
    powered_lift_energy_kwh = sum(
        [
            segment_energy_kwh(loaded_peak_flow_kw, candidate.loaded_ascent_time_min),
            segment_energy_kwh(loaded_descent_flow_kw, candidate.loaded_descent_time_min),
            segment_energy_kwh(deposit_flow_kw, candidate.payload_deposit_time_min),
            segment_energy_kwh(unloaded_peak_flow_kw, candidate.unloaded_ascent_time_min),
            segment_energy_kwh(unloaded_descent_flow_kw, candidate.unloaded_descent_time_min),
            segment_energy_kwh(landing_flow_kw, candidate.landing_shutdown_time_min),
        ]
    )
    cruise_energy_kwh = sum(
        [
            segment_energy_kwh(loaded_cruise_power_kw, loaded_cruise_time_min),
            segment_energy_kwh(unloaded_cruise_power_kw, unloaded_cruise_time_min),
        ]
    )
    useful_mission_energy_kwh = powered_lift_energy_kwh + cruise_energy_kwh
    useful_required_energy_kwh = useful_mission_energy_kwh * 1.20
    stored_energy_kwh, storage_or_fuel_mass_lb = storage_mass_lb(candidate, useful_required_energy_kwh)
    total_powertrain_mass_lb = source_mass_lb + storage_or_fuel_mass_lb + candidate.fixed_powertrain_mass_lb
    non_powertrain_budget_lb = candidate.aircraft_weight_lb - total_powertrain_mass_lb
    mass_margin_lb = aircraft_weight_limit - candidate.aircraft_weight_lb
    powered_lift_energy_fraction = powered_lift_energy_kwh / useful_mission_energy_kwh

    rec = recommendation(score, total_powertrain_mass_lb, non_powertrain_budget_lb, candidate.risk)

    return {
        "id": candidate.id,
        "name": candidate.name,
        "powertrain_type": candidate.powertrain_type,
        "score_payload_to_weight": f"{score:.2f}",
        "aircraft_weight_lb": f"{candidate.aircraft_weight_lb:.1f}",
        "mass_margin_lb": f"{mass_margin_lb:.1f}",
        "loaded_gross_weight_lb": f"{loaded_weight_lb:.2f}",
        "powered_lift_loading_lb_per_kw": f"{candidate.powered_lift_loading_lb_per_kw:.1f}",
        "loaded_peak_flow_kw": f"{loaded_peak_flow_kw:.1f}",
        "loaded_cruise_power_kw": f"{loaded_cruise_power_kw:.2f}",
        "unloaded_cruise_power_kw": f"{unloaded_cruise_power_kw:.2f}",
        "loaded_cruise_cl": f"{loaded_cruise_cl:.2f}",
        "loaded_cruise_cd": f"{loaded_cruise_cd:.3f}",
        "powered_lift_energy_kwh": f"{powered_lift_energy_kwh:.3f}",
        "cruise_energy_kwh": f"{cruise_energy_kwh:.3f}",
        "powered_lift_energy_fraction": f"{powered_lift_energy_fraction:.2f}",
        "useful_required_energy_kwh": f"{useful_required_energy_kwh:.3f}",
        "stored_energy_kwh": f"{stored_energy_kwh:.3f}",
        "source_mass_lb": f"{source_mass_lb:.2f}",
        "storage_or_fuel_mass_lb": f"{storage_or_fuel_mass_lb:.2f}",
        "fixed_powertrain_mass_lb": f"{candidate.fixed_powertrain_mass_lb:.2f}",
        "total_powertrain_mass_lb": f"{total_powertrain_mass_lb:.2f}",
        "non_powertrain_mass_budget_lb": f"{non_powertrain_budget_lb:.2f}",
        "risk": candidate.risk,
        "recommendation": rec,
        "notes": candidate.notes,
    }


def write_results(rows: list[dict[str, str]]) -> None:
    with RESULTS.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def markdown_table(rows: list[dict[str, str]], columns: list[str]) -> str:
    lines = ["| " + " | ".join(columns) + " |", "| " + " | ".join("---" for _ in columns) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(row[column] for column in columns) + " |")
    return "\n".join(lines)


def write_report(rows: list[dict[str, str]]) -> None:
    retained = [row for row in rows if row["recommendation"] == "retain"]
    deferred = [row for row in rows if row["recommendation"] == "defer"]
    rejected = [row for row in rows if row["recommendation"] == "reject"]
    summary_columns = [
        "id",
        "name",
        "powertrain_type",
        "powered_lift_loading_lb_per_kw",
        "loaded_peak_flow_kw",
        "loaded_cruise_power_kw",
        "useful_required_energy_kwh",
        "total_powertrain_mass_lb",
        "non_powertrain_mass_budget_lb",
        "risk",
        "recommendation",
    ]
    energy_columns = [
        "id",
        "powered_lift_energy_kwh",
        "cruise_energy_kwh",
        "powered_lift_energy_fraction",
        "stored_energy_kwh",
        "source_mass_lb",
        "storage_or_fuel_mass_lb",
    ]
    content = [
        "# AERO-0004 Report",
        "",
        "This report was generated by `run.py` from `candidates.csv` and `params_snapshot.csv`.",
        "",
        "## Summary",
        "",
        markdown_table(rows, summary_columns),
        "",
        "## Energy Breakdown",
        "",
        markdown_table(rows, energy_columns),
        "",
        "## Recommendation Counts",
        "",
        f"- Retain: {len(retained)}",
        f"- Defer: {len(deferred)}",
        f"- Reject: {len(rejected)}",
        "",
        "## Interpretation",
        "",
        "Split-mode BWB cruise lowers mission energy relative to treating powered lift as continuous, but peak Coanda flow still sizes the source mass.",
        "EDF cases are mostly storage-mass limited under full-mission battery assumptions.",
        "Jet-A cases are source-mass and useful-conversion-efficiency limited in this coarse screen; heat, plenum, and duct penalties are intentionally excluded.",
        "Retained or deferred cases are not validated designs. They identify where component catalog and flow-path evidence could change the architecture decision.",
        "",
        "## Follow-On Work",
        "",
        "- Replace useful source specific power with actual EDF and small turbine catalog data.",
        "- Add duct, plenum, slot, attachment, and thermal penalties after the source/capability screen.",
        "- Sweep payload and powered-lift loading to identify the payload limit of each powertrain branch.",
        "- Compare retained Jet-A cases against compound/direct-shaft branches at the same mission reserve policy.",
    ]
    REPORT.write_text("\n".join(content), encoding="utf-8")


def main() -> int:
    params = read_rows(PARAMS)
    candidates = [candidate_from_row(row) for row in read_rows(CANDIDATES)]
    rows = [evaluate(candidate, params) for candidate in candidates]
    write_results(rows)
    write_report(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
