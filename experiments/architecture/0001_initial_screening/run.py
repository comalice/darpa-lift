#!/usr/bin/env python3
"""Run ARCH-0001 initial architecture screening."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PARAMS = ROOT / "params_snapshot.csv"
CANDIDATES = ROOT / "candidates.csv"
RESULTS = ROOT / "results.csv"
REPORT = ROOT / "report.md"

RISK_ORDER = {
    "low": 1,
    "medium": 2,
    "high": 3,
    "very_high": 4,
}


@dataclass(frozen=True)
class Candidate:
    id: str
    name: str
    description: str
    aircraft_weight_lb: float
    payload_lb: float
    tracker_lb: float
    loaded_cruise_speed_kt: float
    unloaded_cruise_speed_kt: float
    loaded_noncruise_time_min: float
    unloaded_noncruise_time_min: float
    vtol_capable: str
    payload_deposit_risk: str
    tracker_retention_risk: str
    mechanical_complexity: str
    controls_complexity: str
    integration_risk: str
    test_risk: str
    notes: str


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def param_value(params: list[dict[str, str]], name: str) -> str:
    for row in params:
        if row["name"] == name:
            return row["value"]
    raise KeyError(name)


def as_bool(value: str) -> bool:
    return value.strip().lower() == "true"


def candidate_from_row(row: dict[str, str]) -> Candidate:
    return Candidate(
        id=row["id"],
        name=row["name"],
        description=row["description"],
        aircraft_weight_lb=float(row["aircraft_weight_lb"]),
        payload_lb=float(row["payload_lb"]),
        tracker_lb=float(row["tracker_lb"]),
        loaded_cruise_speed_kt=float(row["loaded_cruise_speed_kt"]),
        unloaded_cruise_speed_kt=float(row["unloaded_cruise_speed_kt"]),
        loaded_noncruise_time_min=float(row["loaded_noncruise_time_min"]),
        unloaded_noncruise_time_min=float(row["unloaded_noncruise_time_min"]),
        vtol_capable=row["vtol_capable"],
        payload_deposit_risk=row["payload_deposit_risk"],
        tracker_retention_risk=row["tracker_retention_risk"],
        mechanical_complexity=row["mechanical_complexity"],
        controls_complexity=row["controls_complexity"],
        integration_risk=row["integration_risk"],
        test_risk=row["test_risk"],
        notes=row["notes"],
    )


def risk_score(candidate: Candidate) -> int:
    fields = [
        candidate.mechanical_complexity,
        candidate.controls_complexity,
        candidate.integration_risk,
        candidate.test_risk,
    ]
    if candidate.payload_deposit_risk == "high":
        fields.append("high")
    elif candidate.payload_deposit_risk == "medium":
        fields.append("medium")
    elif candidate.payload_deposit_risk == "low":
        fields.append("low")
    fields.append(candidate.tracker_retention_risk)
    return sum(RISK_ORDER.get(value, 0) for value in fields)


def recommendation(qualifies: bool, score: float, risk: int) -> str:
    if not qualifies:
        return "reject"
    if risk >= 18:
        return "reject"
    if risk >= 15:
        return "defer"
    if score >= 4.0:
        return "retain"
    return "defer"


def evaluate(candidate: Candidate, params: list[dict[str, str]]) -> dict[str, str]:
    aircraft_weight_limit = float(param_value(params, "aircraft_weight_limit"))
    minimum_payload = float(param_value(params, "minimum_qualifying_payload"))
    loaded_distance = float(param_value(params, "loaded_segment_distance"))
    unloaded_distance = float(param_value(params, "unloaded_segment_distance"))
    mission_time_limit = float(param_value(params, "mission_time_limit"))

    loaded_cruise_time = loaded_distance / candidate.loaded_cruise_speed_kt * 60.0
    unloaded_cruise_time = unloaded_distance / candidate.unloaded_cruise_speed_kt * 60.0
    total_time = loaded_cruise_time + unloaded_cruise_time + candidate.loaded_noncruise_time_min + candidate.unloaded_noncruise_time_min
    scoring_payload = candidate.payload_lb + candidate.tracker_lb
    score = scoring_payload / candidate.aircraft_weight_lb
    loaded_gross_weight = candidate.aircraft_weight_lb + candidate.payload_lb + candidate.tracker_lb
    unloaded_gross_weight = candidate.aircraft_weight_lb + candidate.tracker_lb
    mass_margin = aircraft_weight_limit - candidate.aircraft_weight_lb
    time_margin = mission_time_limit - total_time
    risk = risk_score(candidate)

    qualifies_mass = candidate.aircraft_weight_lb < aircraft_weight_limit
    qualifies_payload = candidate.payload_lb >= minimum_payload
    qualifies_time = total_time <= mission_time_limit
    qualifies_vtol = as_bool(candidate.vtol_capable)
    qualifies = all([
        qualifies_mass,
        qualifies_payload,
        qualifies_time,
        qualifies_vtol,
    ])

    return {
        "id": candidate.id,
        "name": candidate.name,
        "score_payload_to_weight": f"{score:.2f}",
        "loaded_gross_weight_lb": f"{loaded_gross_weight:.2f}",
        "unloaded_gross_weight_lb": f"{unloaded_gross_weight:.2f}",
        "total_time_min": f"{total_time:.2f}",
        "time_margin_min": f"{time_margin:.2f}",
        "mass_margin_lb": f"{mass_margin:.2f}",
        "qualifies_mass": str(qualifies_mass).lower(),
        "qualifies_payload": str(qualifies_payload).lower(),
        "qualifies_time": str(qualifies_time).lower(),
        "qualifies_vtol": str(qualifies_vtol).lower(),
        "payload_deposit_risk": candidate.payload_deposit_risk,
        "tracker_retention_risk": candidate.tracker_retention_risk,
        "risk_score": str(risk),
        "recommendation": recommendation(qualifies, score, risk),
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
        "mass_margin_lb",
        "risk_score",
        "recommendation",
    ]
    content = [
        "# ARCH-0001 Report",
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
        "Retained concepts pass the coarse mass, payload, timing, VTOL, tracker, and payload-deposit checks with acceptable qualitative risk.",
        "Deferred concepts may be technically interesting but need focused analysis before deeper commitment.",
        "Rejected concepts fail at least one coarse hard screen in this model.",
        "",
        "## Follow-On Work",
        "",
        "- Run bulk lift and hover power sizing for retained or deferred VTOL-capable concepts.",
        "- Run wing/cruise trade for winged or compound concepts.",
        "- Run payload deposit feasibility analysis for concepts with medium/high payload-deposit risk.",
        "- Replace qualitative risk fields with evidence from subsystem experiments.",
    ]
    REPORT.write_text("\n".join(content), encoding="utf-8")


def main() -> int:
    params = read_rows(PARAMS)
    candidates = [candidate_from_row(row) for row in read_rows(CANDIDATES)]
    results = [evaluate(candidate, params) for candidate in candidates]
    write_results(results)
    write_report(results)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
