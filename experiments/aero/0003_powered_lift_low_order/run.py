#!/usr/bin/env python3
"""Run AERO-0003 low-order powered-lift screen."""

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
RISK_ORDER = {"low": 1, "medium": 2, "high": 3, "very_high": 4}


@dataclass(frozen=True)
class Candidate:
    id: str
    source_candidate: str
    name: str
    aircraft_weight_lb: float
    flow_system_mass_lb: float
    flow_power_kw: float
    fan_efficiency: float
    jet_velocity_m_s: float
    flap_deflection_deg: float
    turning_efficiency: float
    blown_area_ft2: float
    circulation_lift_coefficient: float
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
        source_candidate=row["source_candidate"],
        name=row["name"],
        aircraft_weight_lb=float(row["aircraft_weight_lb"]),
        flow_system_mass_lb=float(row["flow_system_mass_lb"]),
        flow_power_kw=float(row["flow_power_kw"]),
        fan_efficiency=float(row["fan_efficiency"]),
        jet_velocity_m_s=float(row["jet_velocity_m_s"]),
        flap_deflection_deg=float(row["flap_deflection_deg"]),
        turning_efficiency=float(row["turning_efficiency"]),
        blown_area_ft2=float(row["blown_area_ft2"]),
        circulation_lift_coefficient=float(row["circulation_lift_coefficient"]),
        gate_complexity_risk=row["gate_complexity_risk"],
        transition_risk=row["transition_risk"],
        notes=row["notes"],
    )


def recommendation(score: float, lift_margin_lb: float, flow_power_kw: float, risk_score: int) -> str:
    if score < 4.0 or lift_margin_lb < 0:
        return "reject"
    if flow_power_kw > 55 or risk_score >= 7:
        return "defer"
    return "retain"


def evaluate(candidate: Candidate, params: list[dict[str, str]]) -> dict[str, str]:
    aircraft_weight_limit = float(param_value(params, "aircraft_weight_limit"))
    payload_lb = float(param_value(params, "stretch_payload_objective"))
    tracker_lb = float(param_value(params, "olympic_tracker_mass"))
    loaded_weight_lb = candidate.aircraft_weight_lb + payload_lb + tracker_lb
    scoring_payload_lb = payload_lb + tracker_lb
    score = scoring_payload_lb / candidate.aircraft_weight_lb

    jet_power_w = candidate.flow_power_kw * 1000.0
    mass_flow_kg_s = 2.0 * candidate.fan_efficiency * jet_power_w / candidate.jet_velocity_m_s**2
    jet_momentum_n = mass_flow_kg_s * candidate.jet_velocity_m_s
    deflection_rad = math.radians(candidate.flap_deflection_deg)
    vertical_momentum_lift_lb = jet_momentum_n * math.sin(deflection_rad) * candidate.turning_efficiency / LBF_TO_N

    blown_area_m2 = candidate.blown_area_ft2 * FT2_TO_M2
    blown_dynamic_lift_n = 0.5 * AIR_DENSITY_KG_M3 * candidate.jet_velocity_m_s**2 * blown_area_m2 * candidate.circulation_lift_coefficient
    blown_circulation_lift_lb = blown_dynamic_lift_n / LBF_TO_N
    total_powered_lift_lb = vertical_momentum_lift_lb + blown_circulation_lift_lb
    lift_margin_lb = total_powered_lift_lb - loaded_weight_lb
    mass_margin_lb = aircraft_weight_limit - candidate.aircraft_weight_lb
    non_flow_mass_budget_lb = candidate.aircraft_weight_lb - candidate.flow_system_mass_lb
    power_loading_lb_per_kw = loaded_weight_lb / candidate.flow_power_kw
    risk_score = RISK_ORDER[candidate.gate_complexity_risk] + RISK_ORDER[candidate.transition_risk]

    return {
        "id": candidate.id,
        "source_candidate": candidate.source_candidate,
        "name": candidate.name,
        "score_payload_to_weight": f"{score:.2f}",
        "loaded_gross_weight_lb": f"{loaded_weight_lb:.2f}",
        "aircraft_weight_lb": f"{candidate.aircraft_weight_lb:.1f}",
        "flow_system_mass_lb": f"{candidate.flow_system_mass_lb:.1f}",
        "non_flow_mass_budget_lb": f"{non_flow_mass_budget_lb:.1f}",
        "mass_margin_lb": f"{mass_margin_lb:.1f}",
        "flow_power_kw": f"{candidate.flow_power_kw:.1f}",
        "jet_velocity_m_s": f"{candidate.jet_velocity_m_s:.1f}",
        "mass_flow_kg_s": f"{mass_flow_kg_s:.2f}",
        "vertical_momentum_lift_lb": f"{vertical_momentum_lift_lb:.1f}",
        "blown_circulation_lift_lb": f"{blown_circulation_lift_lb:.1f}",
        "total_powered_lift_lb": f"{total_powered_lift_lb:.1f}",
        "powered_lift_margin_lb": f"{lift_margin_lb:.1f}",
        "power_loading_lb_per_kw": f"{power_loading_lb_per_kw:.2f}",
        "risk_score": str(risk_score),
        "recommendation": recommendation(score, lift_margin_lb, candidate.flow_power_kw, risk_score),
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
        "source_candidate",
        "flow_power_kw",
        "vertical_momentum_lift_lb",
        "blown_circulation_lift_lb",
        "powered_lift_margin_lb",
        "power_loading_lb_per_kw",
        "risk_score",
        "recommendation",
    ]
    content = [
        "# AERO-0003 Report",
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
        "This is still a coarse model. Retained candidates only indicate that the idea is not eliminated by this low-order powered-lift sanity check.",
        "Deferred candidates are assumption-sensitive or too risky for immediate focus.",
        "Rejected candidates fail score or powered-lift margin under the chosen assumptions.",
        "",
        "## Follow-On Work",
        "",
        "- Do not give this branch special priority unless system-level mission analysis favors it.",
        "- If revisited, add duct/fan pressure losses and transition dynamics before geometry work.",
        "- Compare any retained BWB branch directly against rotor/wing concepts in a mission segment model.",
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
