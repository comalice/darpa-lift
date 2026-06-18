#!/usr/bin/env python3
"""Run MSN-0001 segment time budget."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PARAMS = ROOT / "params_snapshot.csv"
CANDIDATES = ROOT / "candidates.csv"
RESULTS = ROOT / "results.csv"
REPORT = ROOT / "report.md"

RISK_ORDER = {"low": 1, "medium": 2, "high": 3, "very_high": 4}


@dataclass(frozen=True)
class Candidate:
    id: str
    architecture_ref: str
    propulsion_ref: str
    aero_ref: str
    name: str
    aircraft_weight_lb: float
    payload_lb: float
    tracker_lb: float
    loaded_ascent_time_min: float
    loaded_ascent_distance_nmi: float
    loaded_cruise_speed_kt: float
    loaded_descent_time_min: float
    loaded_descent_distance_nmi: float
    payload_deposit_time_min: float
    unloaded_ascent_time_min: float
    unloaded_ascent_distance_nmi: float
    unloaded_cruise_speed_kt: float
    unloaded_descent_time_min: float
    unloaded_descent_distance_nmi: float
    landing_shutdown_time_min: float
    payload_deposit_risk: str
    transition_risk: str
    energy_risk: str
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
        architecture_ref=row["architecture_ref"],
        propulsion_ref=row["propulsion_ref"],
        aero_ref=row["aero_ref"],
        name=row["name"],
        aircraft_weight_lb=float(row["aircraft_weight_lb"]),
        payload_lb=float(row["payload_lb"]),
        tracker_lb=float(row["tracker_lb"]),
        loaded_ascent_time_min=float(row["loaded_ascent_time_min"]),
        loaded_ascent_distance_nmi=float(row["loaded_ascent_distance_nmi"]),
        loaded_cruise_speed_kt=float(row["loaded_cruise_speed_kt"]),
        loaded_descent_time_min=float(row["loaded_descent_time_min"]),
        loaded_descent_distance_nmi=float(row["loaded_descent_distance_nmi"]),
        payload_deposit_time_min=float(row["payload_deposit_time_min"]),
        unloaded_ascent_time_min=float(row["unloaded_ascent_time_min"]),
        unloaded_ascent_distance_nmi=float(row["unloaded_ascent_distance_nmi"]),
        unloaded_cruise_speed_kt=float(row["unloaded_cruise_speed_kt"]),
        unloaded_descent_time_min=float(row["unloaded_descent_time_min"]),
        unloaded_descent_distance_nmi=float(row["unloaded_descent_distance_nmi"]),
        landing_shutdown_time_min=float(row["landing_shutdown_time_min"]),
        payload_deposit_risk=row["payload_deposit_risk"],
        transition_risk=row["transition_risk"],
        energy_risk=row["energy_risk"],
        notes=row["notes"],
    )


def risk_score(candidate: Candidate) -> int:
    return sum(RISK_ORDER[value] for value in [candidate.payload_deposit_risk, candidate.transition_risk, candidate.energy_risk])


def recommendation(qualifies: bool, time_margin: float, score: float, risk: int) -> str:
    if not qualifies:
        return "reject"
    if risk >= 10:
        return "defer"
    if score >= 4.0 and time_margin >= 5.0:
        return "retain"
    return "defer"


def evaluate(candidate: Candidate, params: list[dict[str, str]]) -> dict[str, str]:
    aircraft_weight_limit = float(param_value(params, "aircraft_weight_limit"))
    minimum_payload = float(param_value(params, "minimum_qualifying_payload"))
    loaded_distance = float(param_value(params, "loaded_segment_distance"))
    unloaded_distance = float(param_value(params, "unloaded_segment_distance"))
    mission_time_limit = float(param_value(params, "mission_time_limit"))
    mission_time_objective = float(param_value(params, "mission_time_objective"))
    loaded_ascent_distance_limit = float(param_value(params, "loaded_ascent_distance_limit"))
    unloaded_ascent_distance_limit = float(param_value(params, "unloaded_ascent_distance_limit"))
    loaded_descent_distance_limit = float(param_value(params, "loaded_descent_distance_limit"))
    unloaded_descent_distance_limit = float(param_value(params, "unloaded_descent_distance_limit"))

    loaded_cruise_time_min = loaded_distance / candidate.loaded_cruise_speed_kt * 60.0
    unloaded_cruise_time_min = unloaded_distance / candidate.unloaded_cruise_speed_kt * 60.0
    total_time_min = sum([
        candidate.loaded_ascent_time_min,
        loaded_cruise_time_min,
        candidate.loaded_descent_time_min,
        candidate.payload_deposit_time_min,
        candidate.unloaded_ascent_time_min,
        unloaded_cruise_time_min,
        candidate.unloaded_descent_time_min,
        candidate.landing_shutdown_time_min,
    ])
    scoring_payload_lb = candidate.payload_lb + candidate.tracker_lb
    score = scoring_payload_lb / candidate.aircraft_weight_lb
    loaded_gross_weight_lb = candidate.aircraft_weight_lb + scoring_payload_lb
    unloaded_gross_weight_lb = candidate.aircraft_weight_lb + candidate.tracker_lb
    risk = risk_score(candidate)
    qualifies_mass = candidate.aircraft_weight_lb < aircraft_weight_limit
    qualifies_payload = candidate.payload_lb >= minimum_payload
    qualifies_time = total_time_min <= mission_time_limit
    qualifies_objective_time = total_time_min <= mission_time_objective
    qualifies_loaded_ascent = candidate.loaded_ascent_distance_nmi <= loaded_ascent_distance_limit
    qualifies_unloaded_ascent = candidate.unloaded_ascent_distance_nmi <= unloaded_ascent_distance_limit
    qualifies_loaded_descent = candidate.loaded_descent_distance_nmi <= loaded_descent_distance_limit
    qualifies_unloaded_descent = candidate.unloaded_descent_distance_nmi <= unloaded_descent_distance_limit
    qualifies = all([
        qualifies_mass,
        qualifies_payload,
        qualifies_time,
        qualifies_loaded_ascent,
        qualifies_unloaded_ascent,
        qualifies_loaded_descent,
        qualifies_unloaded_descent,
    ])
    time_margin_min = mission_time_limit - total_time_min
    objective_time_margin_min = mission_time_objective - total_time_min

    return {
        "id": candidate.id,
        "name": candidate.name,
        "architecture_ref": candidate.architecture_ref,
        "propulsion_ref": candidate.propulsion_ref,
        "aero_ref": candidate.aero_ref,
        "score_payload_to_weight": f"{score:.2f}",
        "aircraft_weight_lb": f"{candidate.aircraft_weight_lb:.1f}",
        "loaded_gross_weight_lb": f"{loaded_gross_weight_lb:.2f}",
        "unloaded_gross_weight_lb": f"{unloaded_gross_weight_lb:.2f}",
        "loaded_cruise_time_min": f"{loaded_cruise_time_min:.2f}",
        "unloaded_cruise_time_min": f"{unloaded_cruise_time_min:.2f}",
        "total_time_min": f"{total_time_min:.2f}",
        "time_margin_min": f"{time_margin_min:.2f}",
        "objective_time_margin_min": f"{objective_time_margin_min:.2f}",
        "qualifies_mass": str(qualifies_mass).lower(),
        "qualifies_payload": str(qualifies_payload).lower(),
        "qualifies_time": str(qualifies_time).lower(),
        "qualifies_objective_time": str(qualifies_objective_time).lower(),
        "qualifies_loaded_ascent": str(qualifies_loaded_ascent).lower(),
        "qualifies_unloaded_ascent": str(qualifies_unloaded_ascent).lower(),
        "qualifies_loaded_descent": str(qualifies_loaded_descent).lower(),
        "qualifies_unloaded_descent": str(qualifies_unloaded_descent).lower(),
        "risk_score": str(risk),
        "recommendation": recommendation(qualifies, time_margin_min, score, risk),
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
        "total_time_min",
        "time_margin_min",
        "objective_time_margin_min",
        "risk_score",
        "recommendation",
    ]
    content = [
        "# MSN-0001 Report",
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
        "Retained candidates satisfy coarse mission timing, mass, payload, ascent/descent distance, score, and risk screens.",
        "Deferred candidates need better evidence or subsystem refinement before deeper commitment.",
        "Rejected candidates fail a hard coarse mission constraint.",
        "",
        "## Follow-On Work",
        "",
        "- Add an energy model per segment for retained and deferred candidates.",
        "- Replace estimated climb/descent times and distances with propulsion and control simulations.",
        "- Add payload deposit sequence timing and risk evidence.",
        "- Use this mission screen to update architecture decision records.",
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
