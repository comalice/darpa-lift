#!/usr/bin/env python3
"""Run ARCH-0002 coarse architecture triage."""

from __future__ import annotations

import csv
import itertools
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
    mission_rules_from_params,
    powertrain_mass_models_from_rows,
    read_rows,
)


PARAMS = ROOT / "params_snapshot.csv"
CASES = ROOT / "cases.csv"
POWERTRAIN_CATALOG = ROOT / "powertrain_catalog.csv"
SWEEP_AXES = ROOT / "sweep_axes.csv"
EVIDENCE_GATES = ROOT / "evidence_gates.csv"
BASELINE_RESULTS = ROOT / "baseline_results.csv"
SWEEP_RESULTS = ROOT / "sweep_results.csv"
SWEEP_SUMMARY = ROOT / "sweep_summary.csv"
TRIAGE_DECISIONS = ROOT / "triage_decisions.csv"
REPORT = ROOT / "report.md"


def write_rows(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def sweep_grid() -> list[dict[str, str]]:
    axes = {row["axis"]: row["values"].split(";") for row in read_rows(SWEEP_AXES)}
    keys = ["payload_lb", "aircraft_weight_lb", "reserve_fraction", "cruise_speed_scale"]
    return [dict(zip(keys, values, strict=True)) for values in itertools.product(*(axes[key] for key in keys))]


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


def recommendation_rank(value: str) -> int:
    return {"reject": 0, "defer": 1, "retain": 2}[value]


def evaluate_sweeps(cases, rules, mass_models) -> list[dict[str, str]]:
    rows = []
    sweeps = sweep_grid()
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


def summarize_sweeps(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    summary = []
    for base_id in sorted({row["base_case_id"] for row in rows}):
        base_rows = [row for row in rows if row["base_case_id"] == base_id]
        retained = [row for row in base_rows if row["recommendation"] == "retain"]
        deferred = [row for row in base_rows if row["recommendation"] == "defer"]
        non_rejected = retained + deferred
        target_rows = [row for row in base_rows if float(row["sweep_payload_lb"]) == 200.0]
        best_target = max(
            target_rows,
            key=lambda row: (recommendation_rank(row["recommendation"]), float(row["non_energy_mass_budget_lb"])),
        )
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
            }
        )
    return summary


def triage_decision(
    baseline: dict[str, str], summary: dict[str, str], evidence_gates: dict[str, dict[str, str]]
) -> tuple[str, str, str]:
    evidence_gate = evidence_gates.get(baseline["architecture_ref"])
    if evidence_gate and evidence_gate["gate_decision"] == "fail":
        return ("reject", evidence_gate["next_action"], evidence_gate["rationale"])

    retain_count = int(summary["retain_count"])
    reject_count = int(summary["reject_count"])
    sweep_points = int(summary["sweep_points"])
    risk_score = int(baseline["risk_score"])
    if baseline["recommendation"] == "retain" and retain_count > 0:
        return (
            "advance",
            "branch_specific_power_scaling",
            "Baseline is retained and the sweep contains retained points, so this branch fits coarse mission needs.",
        )
    if baseline["recommendation"] == "reject" and retain_count == 0:
        return (
            "reject",
            "stop_architecture_work",
            "Baseline is rejected and no swept point is retained, so this branch does not fit current coarse needs.",
        )
    if retain_count == 0 and risk_score >= 7:
        return (
            "reject",
            "stop_architecture_work",
            "No swept point is retained and unresolved architecture risk remains high enough to reject for this triage round.",
        )
    if retain_count > 0 and risk_score >= 9:
        return (
            "defer",
            "resolve_branch_physics_before_selection",
            "Some swept points are retained, but retained evidence depends on optimistic/high-risk physics.",
        )
    if reject_count == sweep_points:
        return ("reject", "stop_architecture_work", "All swept points are rejected.")
    return (
        "defer",
        "collect_subsystem_evidence",
        "The branch is not eliminated, but the coarse screen is not strong enough to advance it.",
    )


def decide_triage(
    baseline_rows: list[dict[str, str]], summary_rows: list[dict[str, str]], evidence_gates: dict[str, dict[str, str]]
) -> list[dict[str, str]]:
    summaries = {row["base_case_id"]: row for row in summary_rows}
    decisions = []
    for baseline in baseline_rows:
        summary = summaries[baseline["id"]]
        evidence_gate = evidence_gates.get(baseline["architecture_ref"], {})
        decision, next_action, rationale = triage_decision(baseline, summary, evidence_gates)
        decisions.append(
            {
                "id": baseline["id"],
                "name": baseline["name"],
                "architecture_ref": baseline["architecture_ref"],
                "powertrain_model_id": baseline["powertrain_model_id"],
                "evidence_ref": evidence_gate.get("evidence_ref", ""),
                "evidence_gate": evidence_gate.get("gate_decision", ""),
                "baseline_recommendation": baseline["recommendation"],
                "baseline_non_powertrain_budget_lb": baseline["non_energy_mass_budget_lb"],
                "baseline_risk_score": baseline["risk_score"],
                "retain_count": summary["retain_count"],
                "defer_count": summary["defer_count"],
                "reject_count": summary["reject_count"],
                "max_payload_retained_lb": summary["max_payload_retained_lb"],
                "best_200lb_recommendation": summary["best_200lb_recommendation"],
                "triage_decision": decision,
                "next_action": next_action,
                "rationale": rationale,
            }
        )
    return decisions


def write_report(baseline_rows: list[dict[str, str]], summary_rows: list[dict[str, str]], decisions: list[dict[str, str]]) -> None:
    baseline_columns = [
        "id",
        "name",
        "score_payload_to_weight",
        "total_time_min",
        "peak_power_kw",
        "total_powertrain_mass_lb",
        "non_energy_mass_budget_lb",
        "risk_score",
        "recommendation",
    ]
    summary_columns = [
        "base_case_id",
        "retain_count",
        "defer_count",
        "reject_count",
        "max_payload_retained_lb",
        "max_payload_non_rejected_lb",
        "best_200lb_recommendation",
        "best_200lb_non_powertrain_budget_lb",
    ]
    decision_columns = [
        "id",
        "name",
        "evidence_ref",
        "evidence_gate",
        "baseline_recommendation",
        "retain_count",
        "reject_count",
        "triage_decision",
        "next_action",
    ]
    advance_count = len([row for row in decisions if row["triage_decision"] == "advance"])
    defer_count = len([row for row in decisions if row["triage_decision"] == "defer"])
    reject_count = len([row for row in decisions if row["triage_decision"] == "reject"])
    content = [
        "# ARCH-0002 Report",
        "",
        "Coarse architecture triage using the generic mission-profile harness, catalog-backed powertrain masses, and a payload/weight/reserve/speed sweep.",
        "",
        "## Triage Decisions",
        "",
        markdown_table(decisions, decision_columns),
        "",
        "## Baseline Mission Results",
        "",
        markdown_table(baseline_rows, baseline_columns),
        "",
        "## Sweep Summary",
        "",
        markdown_table(summary_rows, summary_columns),
        "",
        "## Decision Counts",
        "",
        f"- Advance: {advance_count}",
        f"- Defer: {defer_count}",
        f"- Reject: {reject_count}",
        "",
        "## Interpretation",
        "",
        "`advance` means the branch fits current coarse mission needs and should move to branch-specific power scaling.",
        "`defer` means the branch is not eliminated, but retained cases rely on optimistic or unresolved physics.",
        "`reject` means the branch does not fit current coarse needs at this granularity and should not receive branch-specific work now.",
        "",
        "At this point, direct-shaft compound advances. Advanced-battery lift-plus-cruise, the current tiltrotor reference, and BWB/Coanda Jet-A are rejected for this triage round. BWB/Coanda is rejected because AERO-0005 shows explicit slot/duct/plenum fluid-power losses collapse the assumed-power case, and AERO-0006 shows JetCat-backed source power does not rescue the branch under the mission-compatible low-speed lift gates.",
        "",
        "## Follow-On Work",
        "",
        "- Start branch-specific power scaling with the advanced direct-shaft compound branch.",
        "- Do not spend near-term branch-specific modeling effort on BWB/Coanda unless new evidence changes the attainable low-speed CL/C_mu, required slot jet kinetic power, source specific power, or flow-path losses.",
        "- Do not spend near-term branch-specific modeling effort on advanced-battery lift-plus-cruise or the current tiltrotor reference unless new catalog evidence changes the mass budget.",
    ]
    REPORT.write_text("\n".join(content), encoding="utf-8")


def main() -> int:
    rules = mission_rules_from_params(PARAMS)
    cases = [mission_case_from_row(row) for row in read_rows(CASES)]
    mass_models = powertrain_mass_models_from_rows(read_rows(POWERTRAIN_CATALOG))
    evidence_gates = {row["architecture_ref"]: row for row in read_rows(EVIDENCE_GATES)}
    baseline_rows = [evaluate_mission_case(case, rules, mass_models[case.powertrain_model_id]) for case in cases]
    sweep_rows = evaluate_sweeps(cases, rules, mass_models)
    summary_rows = summarize_sweeps(sweep_rows)
    decisions = decide_triage(baseline_rows, summary_rows, evidence_gates)
    write_rows(BASELINE_RESULTS, baseline_rows)
    write_rows(SWEEP_RESULTS, sweep_rows)
    write_rows(SWEEP_SUMMARY, summary_rows)
    write_rows(TRIAGE_DECISIONS, decisions)
    write_report(baseline_rows, summary_rows, decisions)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
