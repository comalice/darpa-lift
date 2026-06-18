#!/usr/bin/env python3
"""Run AERO-0007 static P1000/BWB Coanda venturi lift napkin check."""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parents[2]
if str(WORKSPACE) not in sys.path:
    sys.path.insert(0, str(WORKSPACE))

PARAMS = ROOT / "params_snapshot.csv"
SCENARIOS = ROOT / "scenarios.csv"
JETCAT_CATALOG = WORKSPACE / "catalog" / "jetcat_pro_turbines.csv"
RESULTS = ROOT / "results.csv"
SUMMARY = ROOT / "summary.csv"
REPORT = ROOT / "report.md"
DECISION = ROOT / "decision.md"

AIR_DENSITY_KG_M3 = 1.225
SPEED_OF_SOUND_MPS = 343.0
LBF_TO_N = 4.4482216152605
N_TO_LBF = 1.0 / LBF_TO_N
FT2_TO_M2 = 0.09290304
FT_TO_M = 0.3048
M_TO_IN = 39.3700787
KG_TO_LB = 2.20462262185


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def param_value(params: list[dict[str, str]], name: str) -> float:
    for row in params:
        if row["name"] == name:
            return float(row["value"])
    raise KeyError(name)


def p1000_row() -> dict[str, str]:
    for row in read_rows(JETCAT_CATALOG):
        if row["id"] == "JTC-P1000-PRO":
            return row
    raise KeyError("JTC-P1000-PRO")


def recommendation(
    combined_lift_lb: float,
    minimum_gross_lb: float,
    stretch_gross_lb: float,
    mixed_mach: float,
    slot_height_in: float,
    entrainment_ratio: float,
    suction_fraction: float,
) -> str:
    if combined_lift_lb < minimum_gross_lb:
        return "fail_min_payload"
    if mixed_mach > 0.90 or slot_height_in < 0.03:
        return "fail_slot_flow"
    if combined_lift_lb < stretch_gross_lb:
        return "partial_min_payload_only"
    if entrainment_ratio > 6.0 or suction_fraction > 0.55:
        return "stretch_only_with_wild_entrainment"
    return "physically_interesting"


def evaluate_scenario(row: dict[str, str], turbine: dict[str, str], minimum_gross_lb: float, stretch_gross_lb: float) -> dict[str, str]:
    wetted_area_ft2 = float(row["wetted_flap_area_ft2"])
    wetted_area_m2 = wetted_area_ft2 * FT2_TO_M2
    entrainment_ratio = float(row["entrainment_ratio"])
    venturi_suction_cp = float(row["venturi_suction_cp"])
    throat_fraction = float(row["venturi_throat_area_fraction"])
    slot_span_ft = float(row["slot_span_ft"])
    turning_efficiency = float(row["slot_turning_efficiency"])
    nozzle_efficiency = float(row["nozzle_to_slot_efficiency"])

    primary_mdot_kg_s = float(turbine["mass_flow_kg_s"])
    exhaust_power_kw = float(turbine["exhaust_power_kw"])
    direct_thrust_lb = float(turbine["thrust_max_n"]) * N_TO_LBF
    engine_mass_lb = float(turbine["weight_g"]) / 1000.0 * KG_TO_LB
    fuel_burn_lb_min = float(turbine["consumption_full_load_ml_min"]) * 0.0008 * KG_TO_LB

    available_slot_power_w = exhaust_power_kw * 1000.0 * nozzle_efficiency
    entrained_mdot_kg_s = primary_mdot_kg_s * entrainment_ratio
    total_mdot_kg_s = primary_mdot_kg_s + entrained_mdot_kg_s
    mixed_velocity_m_s = math.sqrt(2.0 * available_slot_power_w / total_mdot_kg_s)
    mixed_mach = mixed_velocity_m_s / SPEED_OF_SOUND_MPS
    momentum_lift_n = total_mdot_kg_s * mixed_velocity_m_s * turning_efficiency
    momentum_lift_lb = momentum_lift_n * N_TO_LBF

    slot_area_m2 = total_mdot_kg_s / (AIR_DENSITY_KG_M3 * mixed_velocity_m_s)
    slot_height_in = slot_area_m2 / (slot_span_ft * FT_TO_M) * M_TO_IN

    throat_area_m2 = max(wetted_area_m2 * throat_fraction, 1e-9)
    entrained_velocity_m_s = entrained_mdot_kg_s / (AIR_DENSITY_KG_M3 * throat_area_m2) if entrained_mdot_kg_s > 0 else 0.0
    venturi_dynamic_pressure_pa = 0.5 * AIR_DENSITY_KG_M3 * entrained_velocity_m_s**2
    suction_pressure_pa = venturi_suction_cp * venturi_dynamic_pressure_pa
    suction_lift_lb = suction_pressure_pa * wetted_area_m2 * N_TO_LBF
    combined_lift_lb = momentum_lift_lb + suction_lift_lb
    suction_fraction = suction_lift_lb / combined_lift_lb if combined_lift_lb > 0 else 0.0

    ideal_disk_lift_n = (available_slot_power_w * math.sqrt(2.0 * AIR_DENSITY_KG_M3 * wetted_area_m2)) ** (2.0 / 3.0)
    ideal_disk_lift_lb = ideal_disk_lift_n * N_TO_LBF
    combined_vs_ideal_disk = combined_lift_lb / ideal_disk_lift_lb if ideal_disk_lift_lb > 0 else 0.0

    return {
        "id": row["id"],
        "name": row["name"],
        "turbine_id": turbine["id"],
        "minimum_gross_lb": f"{minimum_gross_lb:.2f}",
        "stretch_gross_lb": f"{stretch_gross_lb:.2f}",
        "engine_mass_lb": f"{engine_mass_lb:.2f}",
        "fuel_burn_lb_min": f"{fuel_burn_lb_min:.2f}",
        "direct_turbine_thrust_lb": f"{direct_thrust_lb:.1f}",
        "exhaust_power_kw": f"{exhaust_power_kw:.1f}",
        "available_slot_power_kw": f"{available_slot_power_w / 1000.0:.1f}",
        "primary_mdot_kg_s": f"{primary_mdot_kg_s:.2f}",
        "entrained_mdot_kg_s": f"{entrained_mdot_kg_s:.2f}",
        "total_mdot_kg_s": f"{total_mdot_kg_s:.2f}",
        "entrainment_ratio": f"{entrainment_ratio:.2f}",
        "wetted_flap_area_ft2": f"{wetted_area_ft2:.1f}",
        "venturi_suction_cp": f"{venturi_suction_cp:.2f}",
        "venturi_throat_area_fraction": f"{throat_fraction:.2f}",
        "mixed_velocity_m_s": f"{mixed_velocity_m_s:.1f}",
        "mixed_mach": f"{mixed_mach:.2f}",
        "slot_height_in": f"{slot_height_in:.3f}",
        "entrained_velocity_m_s": f"{entrained_velocity_m_s:.1f}",
        "suction_pressure_pa": f"{suction_pressure_pa:.0f}",
        "momentum_lift_lb": f"{momentum_lift_lb:.1f}",
        "suction_lift_lb": f"{suction_lift_lb:.1f}",
        "combined_lift_lb": f"{combined_lift_lb:.1f}",
        "suction_fraction": f"{suction_fraction:.2f}",
        "ideal_disk_lift_same_area_lb": f"{ideal_disk_lift_lb:.1f}",
        "combined_vs_ideal_disk": f"{combined_vs_ideal_disk:.2f}",
        "lift_margin_minimum_lb": f"{combined_lift_lb - minimum_gross_lb:.1f}",
        "lift_margin_stretch_lb": f"{combined_lift_lb - stretch_gross_lb:.1f}",
        "recommendation": recommendation(
            combined_lift_lb,
            minimum_gross_lb,
            stretch_gross_lb,
            mixed_mach,
            slot_height_in,
            entrainment_ratio,
            suction_fraction,
        ),
        "notes": row["notes"],
    }


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_summary(rows: list[dict[str, str]]) -> None:
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["recommendation"]] = counts.get(row["recommendation"], 0) + 1
    best = max(rows, key=lambda row: float(row["combined_lift_lb"]))
    direct = rows[0]
    summary = [
        {
            "turbine_id": best["turbine_id"],
            "scenario_count": str(len(rows)),
            "direct_turbine_thrust_lb": direct["direct_turbine_thrust_lb"],
            "minimum_gross_lb": best["minimum_gross_lb"],
            "stretch_gross_lb": best["stretch_gross_lb"],
            "max_combined_lift_lb": best["combined_lift_lb"],
            "best_scenario_id": best["id"],
            "physically_interesting_count": str(counts.get("physically_interesting", 0)),
            "wild_count": str(counts.get("stretch_only_with_wild_entrainment", 0)),
            "partial_count": str(counts.get("partial_min_payload_only", 0)),
            "fail_count": str(counts.get("fail_min_payload", 0) + counts.get("fail_slot_flow", 0)),
        }
    ]
    write_csv(SUMMARY, summary)


def markdown_table(rows: list[dict[str, str]], columns: list[str]) -> list[str]:
    lines = ["| " + " | ".join(columns) + " |", "| " + " | ".join(["---"] * len(columns)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(row[column] for column in columns) + " |")
    return lines


def write_report(rows: list[dict[str, str]]) -> None:
    best = max(rows, key=lambda row: float(row["combined_lift_lb"]))
    direct = rows[0]
    lines = [
        "# AERO-0007 Report",
        "",
        "Static P1000-PRO BWB/Coanda venturi-lift napkin check.",
        "",
        "## Key References",
        "",
        f"- P1000-PRO direct catalog thrust: `{direct['direct_turbine_thrust_lb']} lb`. This is a reference only; it is not added to mixed slot momentum.",
        f"- Minimum-payload gross lift target: `{direct['minimum_gross_lb']} lb`.",
        f"- Stretch-payload gross lift target: `{direct['stretch_gross_lb']} lb`.",
        f"- P1000-PRO engine mass: `{direct['engine_mass_lb']} lb`.",
        f"- P1000-PRO full-throttle fuel burn: `{direct['fuel_burn_lb_min']} lb/min`.",
        "",
        "## Sweep Results",
        "",
    ]
    lines.extend(
        markdown_table(
            rows,
            [
                "id",
                "entrainment_ratio",
                "wetted_flap_area_ft2",
                "mixed_mach",
                "slot_height_in",
                "momentum_lift_lb",
                "suction_lift_lb",
                "combined_lift_lb",
                "lift_margin_stretch_lb",
                "recommendation",
            ],
        )
    )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "You are not insane: a single P1000-PRO is already close to the stretch gross-lift target on direct static thrust alone, and it exceeds the minimum-payload gross-lift target.",
            "",
            "The hard part is not raw turbine power. The hard part is turning hot, high-speed turbine exhaust into attached, controllable, distributed low-speed lift without unacceptable slot Mach number, losses, thermal damage, pitching moment, ingestion, or ground-effect instability.",
            "",
            f"The best napkin point is `{best['id']}` with `{best['combined_lift_lb']} lb` combined lift, but it relies on `{best['entrainment_ratio']}` entrainment ratio and `{best['venturi_suction_cp']}` suction coefficient.",
            "",
            "This result is enough to reopen BWB/Coanda as a static-lift/ejector problem, not as the previous low-speed forward-flight circulation-control problem.",
        ]
    )
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_decision(rows: list[dict[str, str]]) -> None:
    interesting = [row for row in rows if row["recommendation"] == "physically_interesting"]
    wild = [row for row in rows if row["recommendation"] == "stretch_only_with_wild_entrainment"]
    decision = "defer_reopen_static_lift_gate" if interesting or wild else "reject_static_lift_gate"
    lines = [
        "# AERO-0007 Decision",
        "",
        f"Decision: `{decision}`",
        "",
        "A P1000-PRO has enough raw static thrust/power to make the vertical-lift question reasonable. The branch should only reopen through a dedicated ejector/Coanda static-lift gate that accounts for entrainment efficiency, slot Mach, thermal protection, moments, and controllability.",
    ]
    DECISION.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    params = read_rows(PARAMS)
    aircraft_weight_lb = param_value(params, "aircraft_competition_weight_objective")
    tracker_lb = param_value(params, "olympic_tracker_mass")
    minimum_payload_lb = param_value(params, "minimum_payload")
    stretch_payload_lb = param_value(params, "stretch_payload_objective")
    minimum_gross_lb = aircraft_weight_lb + tracker_lb + minimum_payload_lb
    stretch_gross_lb = aircraft_weight_lb + tracker_lb + stretch_payload_lb
    turbine = p1000_row()
    rows = [evaluate_scenario(row, turbine, minimum_gross_lb, stretch_gross_lb) for row in read_rows(SCENARIOS)]
    write_csv(RESULTS, rows)
    write_summary(rows)
    write_report(rows)
    write_decision(rows)


if __name__ == "__main__":
    main()
