#!/usr/bin/env python3
"""Run MSN-0003 generic mission-profile harness."""

from __future__ import annotations

import csv
import sys
from dataclasses import replace
from pathlib import Path


ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parents[2]
if str(WORKSPACE) not in sys.path:
    sys.path.insert(0, str(WORKSPACE))

from experiments.common.mission_profile import (
    evaluate_mission_case,
    markdown_table,
    mission_case_from_row,
    powertrain_mass_models_from_rows,
    mission_rules_from_params,
    read_rows,
)


PARAMS = ROOT / "params_snapshot.csv"
CASES = ROOT / "cases.csv"
POWERTRAIN_CATALOG = ROOT / "powertrain_catalog.csv"
SWEEP_CONFIG = ROOT / "sweep_config.csv"
RESULTS = ROOT / "results.csv"
SWEEP_RESULTS = ROOT / "sweep_results.csv"
SWEEP_SUMMARY = ROOT / "sweep_summary.csv"
REPORT = ROOT / "report.md"


def write_results(rows: list[dict[str, str]]) -> None:
    with RESULTS.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_rows(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def scaled_power(power_kw: float, gross_ratio: float, speed_ratio: float, segment: str) -> float:
    if "cruise" in segment:
        return power_kw * gross_ratio**0.6 * speed_ratio**3.0
    return power_kw * gross_ratio


def sweep_case(case, sweep: dict[str, str], sweep_number: int):
    payload_lb = float(sweep["payload_lb"])
    aircraft_weight_lb = float(sweep["aircraft_weight_lb"])
    reserve_fraction = float(sweep["reserve_fraction"])
    cruise_speed_scale = float(sweep["cruise_speed_scale"])
    base_loaded_gross = case.aircraft_weight_lb + case.payload_lb + case.tracker_lb
    base_unloaded_gross = case.aircraft_weight_lb + case.tracker_lb
    loaded_gross = aircraft_weight_lb + payload_lb + case.tracker_lb
    unloaded_gross = aircraft_weight_lb + case.tracker_lb
    loaded_ratio = loaded_gross / base_loaded_gross
    unloaded_ratio = unloaded_gross / base_unloaded_gross
    return replace(
        case,
        id=f"{case.id}-SW{sweep_number:03d}",
        name=f"{case.name}_sweep",
        aircraft_weight_lb=aircraft_weight_lb,
        payload_lb=payload_lb,
        reserve_fraction=reserve_fraction,
        loaded_ascent_power_kw=scaled_power(case.loaded_ascent_power_kw, loaded_ratio, 1.0, "loaded_ascent"),
        loaded_cruise_speed_kt=case.loaded_cruise_speed_kt * cruise_speed_scale,
        loaded_cruise_power_kw=scaled_power(case.loaded_cruise_power_kw, loaded_ratio, cruise_speed_scale, "loaded_cruise"),
        loaded_descent_power_kw=scaled_power(case.loaded_descent_power_kw, loaded_ratio, 1.0, "loaded_descent"),
        payload_deposit_power_kw=scaled_power(case.payload_deposit_power_kw, loaded_ratio, 1.0, "payload_deposit"),
        unloaded_ascent_power_kw=scaled_power(case.unloaded_ascent_power_kw, unloaded_ratio, 1.0, "unloaded_ascent"),
        unloaded_cruise_speed_kt=case.unloaded_cruise_speed_kt * cruise_speed_scale,
        unloaded_cruise_power_kw=scaled_power(case.unloaded_cruise_power_kw, unloaded_ratio, cruise_speed_scale, "unloaded_cruise"),
        unloaded_descent_power_kw=scaled_power(case.unloaded_descent_power_kw, unloaded_ratio, 1.0, "unloaded_descent"),
        landing_shutdown_power_kw=scaled_power(case.landing_shutdown_power_kw, unloaded_ratio, 1.0, "landing_shutdown"),
    )


def sweep_rows(cases, rules, mass_models) -> list[dict[str, str]]:
    rows = []
    sweeps = read_rows(SWEEP_CONFIG)
    for case in cases:
        for index, sweep in enumerate(sweeps, start=1):
            evaluated = evaluate_mission_case(sweep_case(case, sweep, index), rules, mass_models[case.powertrain_model_id])
            evaluated["base_case_id"] = case.id
            evaluated["sweep_payload_lb"] = sweep["payload_lb"]
            evaluated["sweep_aircraft_weight_lb"] = sweep["aircraft_weight_lb"]
            evaluated["sweep_reserve_fraction"] = sweep["reserve_fraction"]
            evaluated["sweep_cruise_speed_scale"] = sweep["cruise_speed_scale"]
            rows.append(evaluated)
    return rows


def recommendation_rank(value: str) -> int:
    return {"reject": 0, "defer": 1, "retain": 2}[value]


def summarize_sweeps(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    base_ids = sorted({row["base_case_id"] for row in rows})
    summary = []
    for base_id in base_ids:
        base_rows = [row for row in rows if row["base_case_id"] == base_id]
        retained = [row for row in base_rows if row["recommendation"] == "retain"]
        deferred = [row for row in base_rows if row["recommendation"] == "defer"]
        non_rejected = retained + deferred
        target_rows = [row for row in base_rows if float(row["sweep_payload_lb"]) == 200.0]
        best_target = max(
            target_rows,
            key=lambda row: (recommendation_rank(row["recommendation"]), float(row["non_energy_mass_budget_lb"])),
        )
        best_budget = max(base_rows, key=lambda row: float(row["non_energy_mass_budget_lb"]))
        summary.append(
            {
                "base_case_id": base_id,
                "case_name": base_rows[0]["name"].removesuffix("_sweep"),
                "sweep_points": str(len(base_rows)),
                "retain_count": str(len(retained)),
                "defer_count": str(len(deferred)),
                "reject_count": str(len(base_rows) - len(retained) - len(deferred)),
                "max_payload_retained_lb": f"{max([float(row['sweep_payload_lb']) for row in retained], default=0.0):.0f}",
                "max_payload_non_rejected_lb": f"{max([float(row['sweep_payload_lb']) for row in non_rejected], default=0.0):.0f}",
                "best_200lb_recommendation": best_target["recommendation"],
                "best_200lb_non_powertrain_budget_lb": best_target["non_energy_mass_budget_lb"],
                "best_200lb_aircraft_weight_lb": best_target["sweep_aircraft_weight_lb"],
                "best_200lb_reserve_fraction": best_target["sweep_reserve_fraction"],
                "best_200lb_cruise_speed_scale": best_target["sweep_cruise_speed_scale"],
                "best_budget_payload_lb": best_budget["sweep_payload_lb"],
                "best_budget_non_powertrain_budget_lb": best_budget["non_energy_mass_budget_lb"],
            }
        )
    return summary


def write_report(rows: list[dict[str, str]], sweep_summary_rows: list[dict[str, str]]) -> None:
    retained = [row for row in rows if row["recommendation"] == "retain"]
    deferred = [row for row in rows if row["recommendation"] == "defer"]
    rejected = [row for row in rows if row["recommendation"] == "reject"]
    summary_columns = [
        "id",
        "name",
        "powertrain_model_id",
        "score_payload_to_weight",
        "total_time_min",
        "time_margin_min",
        "peak_power_kw",
        "mission_energy_kwh",
        "total_required_energy_kwh",
        "energy_carrier_mass_lb",
        "source_mass_lb",
        "distribution_mass_lb",
        "total_powertrain_mass_lb",
        "non_energy_mass_budget_lb",
        "risk_score",
        "recommendation",
    ]
    qualification_columns = [
        "id",
        "qualifies_mass",
        "qualifies_payload",
        "qualifies_score_objective",
        "qualifies_time",
        "qualifies_objective_time",
        "qualifies_loaded_ascent",
        "qualifies_unloaded_ascent",
        "qualifies_loaded_descent",
        "qualifies_unloaded_descent",
    ]
    sweep_summary_columns = [
        "base_case_id",
        "retain_count",
        "defer_count",
        "reject_count",
        "max_payload_retained_lb",
        "max_payload_non_rejected_lb",
        "best_200lb_recommendation",
        "best_200lb_non_powertrain_budget_lb",
        "best_200lb_aircraft_weight_lb",
        "best_200lb_reserve_fraction",
        "best_200lb_cruise_speed_scale",
    ]
    content = [
        "# MSN-0003 Report",
        "",
        "This report was generated by `run.py` from `cases.csv` and `params_snapshot.csv` using `experiments.common.mission_profile`.",
        "",
        "## Summary",
        "",
        markdown_table(rows, summary_columns),
        "",
        "## Qualification Flags",
        "",
        markdown_table(rows, qualification_columns),
        "",
        "## Sweep Summary",
        "",
        markdown_table(sweep_summary_rows, sweep_summary_columns),
        "",
        "## Recommendation Counts",
        "",
        f"- Retain: {len(retained)}",
        f"- Defer: {len(deferred)}",
        f"- Reject: {len(rejected)}",
        "",
        "## Interpretation",
        "",
        "This harness applies the documented mission timing, distance, mass, payload, and scoring gates to pluggable cases.",
        "Candidate phase times, cruise speeds, powers, and reserve fraction remain case inputs; carrier/source/distribution mass terms come from `powertrain_catalog.csv`.",
        "Sweeps scale powered-lift segment powers linearly with gross weight and cruise powers with gross weight^0.6 and cruise speed^3.",
        "Rejected cases fail a hard mission gate or leave less than 20 lb non-powertrain aircraft budget in this coarse screen.",
        "Deferred cases satisfy hard mission gates but need better subsystem evidence or more remaining aircraft mass budget.",
        "At this granularity, the sweep is useful for ranking mass and energy sensitivity, but not for validating branch-specific aerodynamic or propulsion physics.",
        "",
        "## Follow-On Work",
        "",
        "- Replace sweep power-scaling exponents with branch-specific propulsion and drag models where needed.",
        "- Let subsystem experiments emit harness-compatible case and catalog rows.",
        "- Replace coarse catalog rows with vendor-backed motor, engine, fuel-system, distribution, and duct/thermal evidence.",
    ]
    REPORT.write_text("\n".join(content), encoding="utf-8")


def main() -> int:
    rules = mission_rules_from_params(PARAMS)
    cases = [mission_case_from_row(row) for row in read_rows(CASES)]
    mass_models = powertrain_mass_models_from_rows(read_rows(POWERTRAIN_CATALOG))
    rows = [evaluate_mission_case(case, rules, mass_models[case.powertrain_model_id]) for case in cases]
    sweep_result_rows = sweep_rows(cases, rules, mass_models)
    sweep_summary_rows = summarize_sweeps(sweep_result_rows)
    write_results(rows)
    write_rows(SWEEP_RESULTS, sweep_result_rows)
    write_rows(SWEEP_SUMMARY, sweep_summary_rows)
    write_report(rows, sweep_summary_rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
