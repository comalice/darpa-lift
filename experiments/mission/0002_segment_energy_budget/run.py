#!/usr/bin/env python3
"""Run MSN-0002 segment energy budget."""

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
KG_TO_LB = 2.20462262185


@dataclass(frozen=True)
class Candidate:
    id: str
    source_mission_candidate: str
    name: str
    aircraft_weight_lb: float
    loaded_ascent_time_min: float
    loaded_ascent_power_kw: float
    loaded_cruise_time_min: float
    loaded_cruise_power_kw: float
    loaded_descent_time_min: float
    loaded_descent_power_kw: float
    payload_deposit_time_min: float
    payload_deposit_power_kw: float
    unloaded_ascent_time_min: float
    unloaded_ascent_power_kw: float
    unloaded_cruise_time_min: float
    unloaded_cruise_power_kw: float
    unloaded_descent_time_min: float
    unloaded_descent_power_kw: float
    landing_shutdown_time_min: float
    landing_shutdown_power_kw: float
    reserve_fraction: float
    usable_specific_energy_wh_per_kg: float
    energy_system_risk: str
    notes: str


SEGMENTS = [
    ("loaded_ascent", "loaded_ascent_time_min", "loaded_ascent_power_kw"),
    ("loaded_cruise", "loaded_cruise_time_min", "loaded_cruise_power_kw"),
    ("loaded_descent", "loaded_descent_time_min", "loaded_descent_power_kw"),
    ("payload_deposit", "payload_deposit_time_min", "payload_deposit_power_kw"),
    ("unloaded_ascent", "unloaded_ascent_time_min", "unloaded_ascent_power_kw"),
    ("unloaded_cruise", "unloaded_cruise_time_min", "unloaded_cruise_power_kw"),
    ("unloaded_descent", "unloaded_descent_time_min", "unloaded_descent_power_kw"),
    ("landing_shutdown", "landing_shutdown_time_min", "landing_shutdown_power_kw"),
]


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
        source_mission_candidate=row["source_mission_candidate"],
        name=row["name"],
        aircraft_weight_lb=float(row["aircraft_weight_lb"]),
        loaded_ascent_time_min=float(row["loaded_ascent_time_min"]),
        loaded_ascent_power_kw=float(row["loaded_ascent_power_kw"]),
        loaded_cruise_time_min=float(row["loaded_cruise_time_min"]),
        loaded_cruise_power_kw=float(row["loaded_cruise_power_kw"]),
        loaded_descent_time_min=float(row["loaded_descent_time_min"]),
        loaded_descent_power_kw=float(row["loaded_descent_power_kw"]),
        payload_deposit_time_min=float(row["payload_deposit_time_min"]),
        payload_deposit_power_kw=float(row["payload_deposit_power_kw"]),
        unloaded_ascent_time_min=float(row["unloaded_ascent_time_min"]),
        unloaded_ascent_power_kw=float(row["unloaded_ascent_power_kw"]),
        unloaded_cruise_time_min=float(row["unloaded_cruise_time_min"]),
        unloaded_cruise_power_kw=float(row["unloaded_cruise_power_kw"]),
        unloaded_descent_time_min=float(row["unloaded_descent_time_min"]),
        unloaded_descent_power_kw=float(row["unloaded_descent_power_kw"]),
        landing_shutdown_time_min=float(row["landing_shutdown_time_min"]),
        landing_shutdown_power_kw=float(row["landing_shutdown_power_kw"]),
        reserve_fraction=float(row["reserve_fraction"]),
        usable_specific_energy_wh_per_kg=float(row["usable_specific_energy_wh_per_kg"]),
        energy_system_risk=row["energy_system_risk"],
        notes=row["notes"],
    )


def segment_energy(candidate: Candidate, time_attr: str, power_attr: str) -> float:
    time_min = getattr(candidate, time_attr)
    power_kw = getattr(candidate, power_attr)
    return power_kw * time_min / 60.0


def recommendation(energy_mass_lb: float, non_energy_mass_budget_lb: float, total_energy_kwh: float, risk: int) -> str:
    if non_energy_mass_budget_lb < 25:
        return "reject"
    if energy_mass_lb > 18 or total_energy_kwh > 1.8 or risk >= 3:
        return "defer"
    return "retain"


def evaluate(candidate: Candidate, params: list[dict[str, str]]) -> dict[str, str]:
    aircraft_weight_limit = float(param_value(params, "aircraft_weight_limit"))
    segment_energies = {
        name: segment_energy(candidate, time_attr, power_attr)
        for name, time_attr, power_attr in SEGMENTS
    }
    mission_energy_kwh = sum(segment_energies.values())
    reserve_energy_kwh = mission_energy_kwh * candidate.reserve_fraction
    total_required_energy_kwh = mission_energy_kwh + reserve_energy_kwh
    energy_mass_kg = total_required_energy_kwh * 1000.0 / candidate.usable_specific_energy_wh_per_kg
    energy_mass_lb = energy_mass_kg * KG_TO_LB
    non_energy_mass_budget_lb = candidate.aircraft_weight_lb - energy_mass_lb
    mass_margin_lb = aircraft_weight_limit - candidate.aircraft_weight_lb
    risk = RISK_ORDER[candidate.energy_system_risk]

    return {
        "id": candidate.id,
        "source_mission_candidate": candidate.source_mission_candidate,
        "name": candidate.name,
        "aircraft_weight_lb": f"{candidate.aircraft_weight_lb:.1f}",
        "mass_margin_lb": f"{mass_margin_lb:.1f}",
        "loaded_ascent_energy_kwh": f"{segment_energies['loaded_ascent']:.3f}",
        "loaded_cruise_energy_kwh": f"{segment_energies['loaded_cruise']:.3f}",
        "loaded_descent_energy_kwh": f"{segment_energies['loaded_descent']:.3f}",
        "payload_deposit_energy_kwh": f"{segment_energies['payload_deposit']:.3f}",
        "unloaded_ascent_energy_kwh": f"{segment_energies['unloaded_ascent']:.3f}",
        "unloaded_cruise_energy_kwh": f"{segment_energies['unloaded_cruise']:.3f}",
        "unloaded_descent_energy_kwh": f"{segment_energies['unloaded_descent']:.3f}",
        "landing_shutdown_energy_kwh": f"{segment_energies['landing_shutdown']:.3f}",
        "mission_energy_kwh": f"{mission_energy_kwh:.3f}",
        "reserve_energy_kwh": f"{reserve_energy_kwh:.3f}",
        "total_required_energy_kwh": f"{total_required_energy_kwh:.3f}",
        "usable_specific_energy_wh_per_kg": f"{candidate.usable_specific_energy_wh_per_kg:.0f}",
        "energy_mass_lb": f"{energy_mass_lb:.2f}",
        "non_energy_mass_budget_lb": f"{non_energy_mass_budget_lb:.2f}",
        "energy_system_risk": candidate.energy_system_risk,
        "recommendation": recommendation(energy_mass_lb, non_energy_mass_budget_lb, total_required_energy_kwh, risk),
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
        "mission_energy_kwh",
        "total_required_energy_kwh",
        "energy_mass_lb",
        "non_energy_mass_budget_lb",
        "energy_system_risk",
        "recommendation",
    ]
    content = [
        "# MSN-0002 Report",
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
        "Retained candidates have coarse energy and energy-storage mass inside the initial screen bands.",
        "Deferred candidates are not rejected; they need better propulsion, energy storage, or thermal evidence.",
        "Rejected candidates leave too little non-energy aircraft mass budget under the current assumptions.",
        "",
        "## Follow-On Work",
        "",
        "- Replace assumed segment powers with motor/prop/fan and cruise models.",
        "- Add battery, hybrid, and fuel-engine energy-system alternatives.",
        "- Add thermal/current limits for retained branches.",
        "- Feed energy mass estimates back into `docs/design_parameters.csv` after review.",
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
