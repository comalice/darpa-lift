#!/usr/bin/env python3
"""Run AERO-0001 wing cruise trade."""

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
NMI_TO_M = 1852.0


@dataclass(frozen=True)
class Candidate:
    id: str
    architecture_ref: str
    name: str
    aircraft_weight_with_wing_lb: float
    wing_mass_lb: float
    wing_area_ft2: float
    aspect_ratio: float
    oswald_efficiency: float
    cd0: float
    loaded_cruise_speed_kt: float
    unloaded_cruise_speed_kt: float
    propulsive_efficiency: float
    baseline_loaded_cruise_power_kw: float
    baseline_unloaded_cruise_power_kw: float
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
        aircraft_weight_with_wing_lb=float(row["aircraft_weight_with_wing_lb"]),
        wing_mass_lb=float(row["wing_mass_lb"]),
        wing_area_ft2=float(row["wing_area_ft2"]),
        aspect_ratio=float(row["aspect_ratio"]),
        oswald_efficiency=float(row["oswald_efficiency"]),
        cd0=float(row["cd0"]),
        loaded_cruise_speed_kt=float(row["loaded_cruise_speed_kt"]),
        unloaded_cruise_speed_kt=float(row["unloaded_cruise_speed_kt"]),
        propulsive_efficiency=float(row["propulsive_efficiency"]),
        baseline_loaded_cruise_power_kw=float(row["baseline_loaded_cruise_power_kw"]),
        baseline_unloaded_cruise_power_kw=float(row["baseline_unloaded_cruise_power_kw"]),
        notes=row["notes"],
    )


def cruise_power_kw(weight_lb: float, speed_kt: float, candidate: Candidate) -> tuple[float, float, float]:
    area_m2 = candidate.wing_area_ft2 * FT2_TO_M2
    speed_m_s = speed_kt * KT_TO_M_S
    weight_n = weight_lb * LBF_TO_N
    q = 0.5 * AIR_DENSITY_KG_M3 * speed_m_s**2
    cl = weight_n / (q * area_m2)
    induced = cl**2 / (math.pi * candidate.oswald_efficiency * candidate.aspect_ratio)
    cd = candidate.cd0 + induced
    drag_n = q * area_m2 * cd
    power_w = drag_n * speed_m_s / candidate.propulsive_efficiency
    return power_w / 1000.0, cl, cd


def recommendation(score_after_wing: float, net_energy_saved_kwh: float, loaded_cl: float, unloaded_cl: float, wing_mass_lb: float) -> str:
    if score_after_wing < 4.0:
        return "reject"
    if loaded_cl > 1.4 or unloaded_cl > 1.4:
        return "defer"
    if net_energy_saved_kwh > 1.0 and wing_mass_lb <= 10:
        return "retain"
    return "defer"


def evaluate(candidate: Candidate, params: list[dict[str, str]]) -> dict[str, str]:
    payload_lb = float(param_value(params, "stretch_payload_objective"))
    tracker_lb = float(param_value(params, "olympic_tracker_mass"))
    loaded_distance_nmi = float(param_value(params, "loaded_segment_distance"))
    unloaded_distance_nmi = float(param_value(params, "unloaded_segment_distance"))

    aircraft_weight_with_wing_lb = candidate.aircraft_weight_with_wing_lb
    non_wing_aircraft_mass_lb = aircraft_weight_with_wing_lb - candidate.wing_mass_lb
    loaded_weight_lb = aircraft_weight_with_wing_lb + payload_lb + tracker_lb
    unloaded_weight_lb = aircraft_weight_with_wing_lb + tracker_lb
    scoring_payload_lb = payload_lb + tracker_lb
    score_after_wing = scoring_payload_lb / aircraft_weight_with_wing_lb

    loaded_power_kw, loaded_cl, loaded_cd = cruise_power_kw(loaded_weight_lb, candidate.loaded_cruise_speed_kt, candidate)
    unloaded_power_kw, unloaded_cl, unloaded_cd = cruise_power_kw(unloaded_weight_lb, candidate.unloaded_cruise_speed_kt, candidate)

    loaded_time_hr = loaded_distance_nmi / candidate.loaded_cruise_speed_kt
    unloaded_time_hr = unloaded_distance_nmi / candidate.unloaded_cruise_speed_kt
    wing_energy_kwh = loaded_power_kw * loaded_time_hr + unloaded_power_kw * unloaded_time_hr
    baseline_energy_kwh = candidate.baseline_loaded_cruise_power_kw * loaded_time_hr + candidate.baseline_unloaded_cruise_power_kw * unloaded_time_hr
    net_energy_saved_kwh = baseline_energy_kwh - wing_energy_kwh
    loaded_wing_loading_lb_ft2 = loaded_weight_lb / candidate.wing_area_ft2
    unloaded_wing_loading_lb_ft2 = unloaded_weight_lb / candidate.wing_area_ft2

    return {
        "id": candidate.id,
        "architecture_ref": candidate.architecture_ref,
        "name": candidate.name,
        "wing_area_ft2": f"{candidate.wing_area_ft2:.1f}",
        "wing_mass_lb": f"{candidate.wing_mass_lb:.1f}",
        "aircraft_weight_with_wing_lb": f"{aircraft_weight_with_wing_lb:.1f}",
        "non_wing_aircraft_mass_lb": f"{non_wing_aircraft_mass_lb:.1f}",
        "score_after_wing": f"{score_after_wing:.2f}",
        "loaded_wing_loading_lb_ft2": f"{loaded_wing_loading_lb_ft2:.2f}",
        "unloaded_wing_loading_lb_ft2": f"{unloaded_wing_loading_lb_ft2:.2f}",
        "loaded_cl": f"{loaded_cl:.2f}",
        "unloaded_cl": f"{unloaded_cl:.2f}",
        "loaded_cd": f"{loaded_cd:.3f}",
        "unloaded_cd": f"{unloaded_cd:.3f}",
        "loaded_cruise_power_kw": f"{loaded_power_kw:.2f}",
        "unloaded_cruise_power_kw": f"{unloaded_power_kw:.2f}",
        "wing_cruise_energy_kwh": f"{wing_energy_kwh:.2f}",
        "baseline_cruise_energy_kwh": f"{baseline_energy_kwh:.2f}",
        "net_energy_saved_kwh": f"{net_energy_saved_kwh:.2f}",
        "recommendation": recommendation(score_after_wing, net_energy_saved_kwh, loaded_cl, unloaded_cl, candidate.wing_mass_lb),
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
        "wing_area_ft2",
        "wing_mass_lb",
        "non_wing_aircraft_mass_lb",
        "score_after_wing",
        "loaded_cl",
        "loaded_cruise_power_kw",
        "net_energy_saved_kwh",
        "recommendation",
    ]
    content = [
        "# AERO-0001 Report",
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
        "Retained candidates keep the scoring ratio at or above 4.0 while saving meaningful coarse cruise energy with acceptable lift coefficient assumptions.",
        "Deferred candidates may be plausible but need better aero, structure, or transition modeling.",
        "Rejected candidates fail the coarse score or lift coefficient screen.",
        "",
        "## Follow-On Work",
        "",
        "- Replace drag-polar assumptions with OpenVSP/VSPAERO or equivalent low-order analysis.",
        "- Add wing structural mass estimates tied to span, aspect ratio, and spar load cases.",
        "- Add transition and payload-drag penalties.",
        "- Feed retained wing envelopes into PicoGK structural generation experiments.",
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
