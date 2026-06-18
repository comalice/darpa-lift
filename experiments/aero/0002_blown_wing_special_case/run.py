#!/usr/bin/env python3
"""Run AERO-0002 blown wing special-case screening."""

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
W_TO_KW = 0.001
RISK_ORDER = {"low": 1, "medium": 2, "high": 3, "very_high": 4}


@dataclass(frozen=True)
class Candidate:
    id: str
    name: str
    aircraft_weight_lb: float
    flow_system_mass_lb: float
    planform_area_ft2: float
    aspect_ratio: float
    oswald_efficiency: float
    cd0_forward: float
    blown_effective_cl: float
    effective_blowing_speed_kt: float
    direct_jet_lift_fraction: float
    jet_power_loading_lb_per_kw: float
    loaded_forward_speed_kt: float
    unloaded_forward_speed_kt: float
    propulsive_efficiency_forward: float
    gate_complexity_risk: str
    transition_risk: str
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
        aircraft_weight_lb=float(row["aircraft_weight_lb"]),
        flow_system_mass_lb=float(row["flow_system_mass_lb"]),
        planform_area_ft2=float(row["planform_area_ft2"]),
        aspect_ratio=float(row["aspect_ratio"]),
        oswald_efficiency=float(row["oswald_efficiency"]),
        cd0_forward=float(row["cd0_forward"]),
        blown_effective_cl=float(row["blown_effective_cl"]),
        effective_blowing_speed_kt=float(row["effective_blowing_speed_kt"]),
        direct_jet_lift_fraction=float(row["direct_jet_lift_fraction"]),
        jet_power_loading_lb_per_kw=float(row["jet_power_loading_lb_per_kw"]),
        loaded_forward_speed_kt=float(row["loaded_forward_speed_kt"]),
        unloaded_forward_speed_kt=float(row["unloaded_forward_speed_kt"]),
        propulsive_efficiency_forward=float(row["propulsive_efficiency_forward"]),
        gate_complexity_risk=row["gate_complexity_risk"],
        transition_risk=row["transition_risk"],
        notes=row["notes"],
    )


def wing_lift_lb(area_ft2: float, speed_kt: float, cl: float) -> float:
    area_m2 = area_ft2 * FT2_TO_M2
    speed_m_s = speed_kt * KT_TO_M_S
    lift_n = 0.5 * AIR_DENSITY_KG_M3 * speed_m_s**2 * area_m2 * cl
    return lift_n / LBF_TO_N


def cruise_power_kw(weight_lb: float, speed_kt: float, candidate: Candidate) -> tuple[float, float, float]:
    area_m2 = candidate.planform_area_ft2 * FT2_TO_M2
    speed_m_s = speed_kt * KT_TO_M_S
    weight_n = weight_lb * LBF_TO_N
    q = 0.5 * AIR_DENSITY_KG_M3 * speed_m_s**2
    cl = weight_n / (q * area_m2)
    cd = candidate.cd0_forward + cl**2 / (math.pi * candidate.oswald_efficiency * candidate.aspect_ratio)
    drag_n = q * area_m2 * cd
    power_kw = drag_n * speed_m_s / candidate.propulsive_efficiency_forward * W_TO_KW
    return power_kw, cl, cd


def recommendation(score: float, lift_margin_lb: float, jet_power_kw: float, cruise_power_kw_loaded: float, risk_score: int) -> str:
    if score < 4.0 or lift_margin_lb < 0:
        return "reject"
    if jet_power_kw > 70 or cruise_power_kw_loaded > 10:
        return "defer"
    if risk_score >= 7:
        return "defer"
    return "retain"


def evaluate(candidate: Candidate, params: list[dict[str, str]]) -> dict[str, str]:
    aircraft_weight_limit = float(param_value(params, "aircraft_weight_limit"))
    payload_lb = float(param_value(params, "stretch_payload_objective"))
    tracker_lb = float(param_value(params, "olympic_tracker_mass"))
    loaded_weight_lb = candidate.aircraft_weight_lb + payload_lb + tracker_lb
    unloaded_weight_lb = candidate.aircraft_weight_lb + tracker_lb
    scoring_payload_lb = payload_lb + tracker_lb
    score = scoring_payload_lb / candidate.aircraft_weight_lb

    wing_supported_required_lb = loaded_weight_lb * (1.0 - candidate.direct_jet_lift_fraction)
    blown_wing_lift_lb = wing_lift_lb(candidate.planform_area_ft2, candidate.effective_blowing_speed_kt, candidate.blown_effective_cl)
    lift_margin_lb = blown_wing_lift_lb - wing_supported_required_lb
    direct_jet_lift_lb = loaded_weight_lb * candidate.direct_jet_lift_fraction
    jet_power_kw = direct_jet_lift_lb / candidate.jet_power_loading_lb_per_kw
    loaded_cruise_power_kw, loaded_cl, loaded_cd = cruise_power_kw(loaded_weight_lb, candidate.loaded_forward_speed_kt, candidate)
    unloaded_cruise_power_kw, unloaded_cl, unloaded_cd = cruise_power_kw(unloaded_weight_lb, candidate.unloaded_forward_speed_kt, candidate)
    non_flow_mass_budget_lb = candidate.aircraft_weight_lb - candidate.flow_system_mass_lb
    mass_margin_lb = aircraft_weight_limit - candidate.aircraft_weight_lb
    risk_score = RISK_ORDER[candidate.gate_complexity_risk] + RISK_ORDER[candidate.transition_risk]

    return {
        "id": candidate.id,
        "name": candidate.name,
        "score_payload_to_weight": f"{score:.2f}",
        "aircraft_weight_lb": f"{candidate.aircraft_weight_lb:.1f}",
        "flow_system_mass_lb": f"{candidate.flow_system_mass_lb:.1f}",
        "non_flow_mass_budget_lb": f"{non_flow_mass_budget_lb:.1f}",
        "mass_margin_lb": f"{mass_margin_lb:.1f}",
        "loaded_gross_weight_lb": f"{loaded_weight_lb:.2f}",
        "planform_area_ft2": f"{candidate.planform_area_ft2:.1f}",
        "blown_effective_cl": f"{candidate.blown_effective_cl:.2f}",
        "effective_blowing_speed_kt": f"{candidate.effective_blowing_speed_kt:.1f}",
        "direct_jet_lift_fraction": f"{candidate.direct_jet_lift_fraction:.2f}",
        "blown_wing_lift_lb": f"{blown_wing_lift_lb:.1f}",
        "wing_supported_required_lb": f"{wing_supported_required_lb:.1f}",
        "powered_lift_margin_lb": f"{lift_margin_lb:.1f}",
        "direct_jet_lift_lb": f"{direct_jet_lift_lb:.1f}",
        "direct_jet_power_kw": f"{jet_power_kw:.1f}",
        "loaded_forward_power_kw": f"{loaded_cruise_power_kw:.2f}",
        "loaded_forward_cl": f"{loaded_cl:.2f}",
        "loaded_forward_cd": f"{loaded_cd:.3f}",
        "unloaded_forward_power_kw": f"{unloaded_cruise_power_kw:.2f}",
        "unloaded_forward_cl": f"{unloaded_cl:.2f}",
        "risk_score": str(risk_score),
        "recommendation": recommendation(score, lift_margin_lb, jet_power_kw, loaded_cruise_power_kw, risk_score),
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
    columns = [
        "id",
        "name",
        "score_payload_to_weight",
        "planform_area_ft2",
        "blown_effective_cl",
        "powered_lift_margin_lb",
        "direct_jet_power_kw",
        "loaded_forward_power_kw",
        "risk_score",
        "recommendation",
    ]
    content = [
        "# AERO-0002 Report",
        "",
        "This report was generated by `run.py` from `candidates.csv` and `params_snapshot.csv`.",
        "",
        "## Summary",
        "",
        markdown_table(rows, columns),
        "",
        "## Recommendation Counts",
        "",
        f"- Retain: {len(retained)}",
        f"- Defer: {len(deferred)}",
        f"- Reject: {len(rejected)}",
        "",
        "## Interpretation",
        "",
        "This model keeps BWB blown-wing assumptions separate from rotor-disk assumptions. Retained or deferred candidates are not validated designs; they are candidates for better powered-lift modeling.",
        "Rejected candidates fail the coarse payload-to-weight or powered-lift margin screen under the provided assumptions.",
        "",
        "## Follow-On Work",
        "",
        "- Replace effective blown CL assumptions with low-order powered-lift or CFD analysis.",
        "- Model duct, fan, gate, and flap losses explicitly.",
        "- Add transition dynamics from VTOL blown-flap mode to forward-flight open-gate mode.",
        "- Evaluate BWB internal volume and structural mass pressure with PicoGK geometry studies.",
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
