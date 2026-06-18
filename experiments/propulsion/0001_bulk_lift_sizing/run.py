#!/usr/bin/env python3
"""Run PROP-0001 bulk lift sizing."""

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
FT_TO_M = 0.3048
IN_TO_M = 0.0254
W_TO_HP = 1.0 / 745.699872


@dataclass(frozen=True)
class Candidate:
    id: str
    architecture_ref: str
    name: str
    rotor_count: int
    rotor_diameter_in: float
    target_thrust_to_weight: float
    figure_of_merit: float
    loaded_climb_rate_fpm: float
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
        name=row["name"],
        rotor_count=int(row["rotor_count"]),
        rotor_diameter_in=float(row["rotor_diameter_in"]),
        target_thrust_to_weight=float(row["target_thrust_to_weight"]),
        figure_of_merit=float(row["figure_of_merit"]),
        loaded_climb_rate_fpm=float(row["loaded_climb_rate_fpm"]),
        notes=row["notes"],
    )


def recommendation(disk_loading_lb_ft2: float, per_rotor_thrust_lb: float, climb_power_kw: float) -> str:
    if disk_loading_lb_ft2 > 18 or per_rotor_thrust_lb > 45 or climb_power_kw > 70:
        return "defer"
    if disk_loading_lb_ft2 <= 14 and per_rotor_thrust_lb <= 35 and climb_power_kw <= 55:
        return "retain"
    return "defer"


def evaluate(candidate: Candidate, params: list[dict[str, str]]) -> dict[str, str]:
    aircraft_weight_lb = float(param_value(params, "aircraft_competition_weight_objective"))
    payload_lb = float(param_value(params, "stretch_payload_objective"))
    tracker_lb = float(param_value(params, "olympic_tracker_mass"))
    loaded_gross_weight_lb = aircraft_weight_lb + payload_lb + tracker_lb
    unloaded_gross_weight_lb = aircraft_weight_lb + tracker_lb

    diameter_m = candidate.rotor_diameter_in * IN_TO_M
    disk_area_each_m2 = math.pi * (diameter_m / 2.0) ** 2
    total_disk_area_m2 = disk_area_each_m2 * candidate.rotor_count
    total_disk_area_ft2 = total_disk_area_m2 / (FT_TO_M**2)
    weight_n = loaded_gross_weight_lb * LBF_TO_N
    required_thrust_lb = loaded_gross_weight_lb * candidate.target_thrust_to_weight
    per_rotor_thrust_lb = required_thrust_lb / candidate.rotor_count
    disk_loading_lb_ft2 = loaded_gross_weight_lb / total_disk_area_ft2

    ideal_hover_power_w = weight_n**1.5 / math.sqrt(2.0 * AIR_DENSITY_KG_M3 * total_disk_area_m2)
    hover_power_w = ideal_hover_power_w / candidate.figure_of_merit
    climb_rate_m_s = candidate.loaded_climb_rate_fpm * FT_TO_M / 60.0
    climb_power_w = hover_power_w + (weight_n * climb_rate_m_s)
    hover_power_kw = hover_power_w / 1000.0
    climb_power_kw = climb_power_w / 1000.0
    climb_power_hp = climb_power_w * W_TO_HP
    unloaded_hover_power_w = (unloaded_gross_weight_lb * LBF_TO_N) ** 1.5 / math.sqrt(2.0 * AIR_DENSITY_KG_M3 * total_disk_area_m2) / candidate.figure_of_merit

    return {
        "id": candidate.id,
        "architecture_ref": candidate.architecture_ref,
        "name": candidate.name,
        "rotor_count": str(candidate.rotor_count),
        "rotor_diameter_in": f"{candidate.rotor_diameter_in:.1f}",
        "loaded_gross_weight_lb": f"{loaded_gross_weight_lb:.2f}",
        "required_total_thrust_lb": f"{required_thrust_lb:.2f}",
        "per_rotor_thrust_lb": f"{per_rotor_thrust_lb:.2f}",
        "total_disk_area_ft2": f"{total_disk_area_ft2:.2f}",
        "disk_loading_lb_ft2": f"{disk_loading_lb_ft2:.2f}",
        "hover_power_kw": f"{hover_power_kw:.2f}",
        "climb_power_kw": f"{climb_power_kw:.2f}",
        "climb_power_hp": f"{climb_power_hp:.2f}",
        "unloaded_hover_power_kw": f"{unloaded_hover_power_w / 1000.0:.2f}",
        "recommendation": recommendation(disk_loading_lb_ft2, per_rotor_thrust_lb, climb_power_kw),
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
    columns = [
        "id",
        "name",
        "rotor_count",
        "rotor_diameter_in",
        "per_rotor_thrust_lb",
        "disk_loading_lb_ft2",
        "hover_power_kw",
        "climb_power_kw",
        "recommendation",
    ]
    content = [
        "# PROP-0001 Report",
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
        "",
        "## Interpretation",
        "",
        "Retained candidates have coarse disk loading, per-rotor thrust, and climb-power estimates inside the initial screening bands.",
        "Deferred candidates are not rejected; they need propeller/motor catalog data, structural packaging, or revised assumptions before commitment.",
        "",
        "## Follow-On Work",
        "",
        "- Add motor, ESC, propeller, and energy-storage catalog data.",
        "- Replace actuator-disk estimates with propeller-specific static thrust curves.",
        "- Add rotor interaction, tip-speed, thermal, and current limits.",
        "- Feed retained rotor envelopes into airframe and landing-gear geometry constraints.",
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
