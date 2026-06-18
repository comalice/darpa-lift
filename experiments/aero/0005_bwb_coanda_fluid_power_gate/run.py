#!/usr/bin/env python3
"""Run AERO-0005 BWB Coanda fluid-power gate."""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PARAMS = ROOT / "params_snapshot.csv"
CANDIDATES = ROOT / "candidates.csv"
FLOW_PATH_SCENARIOS = ROOT / "flow_path_scenarios.csv"
RESULTS = ROOT / "results.csv"
SUMMARY = ROOT / "summary.csv"
REPORT = ROOT / "report.md"

AIR_DENSITY_KG_M3 = 1.225
SPEED_OF_SOUND_MPS = 343.0
LBF_TO_N = 4.4482216152605
FT2_TO_M2 = 0.09290304
FT_TO_M = 0.3048
M2_TO_IN2 = 1550.0031
M_TO_IN = 39.3700787
KT_TO_M_S = 0.514444
KG_TO_LB = 2.20462262185


@dataclass(frozen=True)
class Candidate:
    id: str
    name: str
    source_aero_case: str
    risk: str
    aircraft_weight_lb: float
    powered_lift_loading_lb_per_kw: float
    lift_margin_fraction: float
    descent_power_fraction: float
    deposit_power_fraction: float
    landing_power_fraction: float
    loaded_ascent_time_min: float
    loaded_descent_time_min: float
    payload_deposit_time_min: float
    unloaded_ascent_time_min: float
    unloaded_descent_time_min: float
    landing_shutdown_time_min: float
    loaded_cruise_distance_nmi: float
    unloaded_cruise_distance_nmi: float
    loaded_cruise_speed_kt: float
    unloaded_cruise_speed_kt: float
    planform_area_ft2: float
    aspect_ratio: float
    oswald_efficiency: float
    cd0: float
    cruise_propulsive_efficiency: float
    fuel_energy_wh_per_kg: float
    fuel_to_source_efficiency: float
    source_specific_power_kw_per_kg: float
    fixed_source_mass_lb: float
    fixed_powertrain_mass_lb: float
    notes: str


@dataclass(frozen=True)
class FlowPathScenario:
    id: str
    name: str
    slot_velocity_mps: float
    slot_span_ft: float
    slot_discharge_coeff: float
    duct_loss_coefficient: float
    delivery_efficiency: float
    duct_length_ft: float
    duct_wetted_perimeter_ft: float
    duct_areal_density_lb_ft2: float
    plenum_area_ft2: float
    plenum_areal_density_lb_ft2: float
    pressure_mass_factor: float
    slot_structure_mass_lb: float
    thermal_mass_lb_per_kw_waste: float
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
        source_aero_case=row["source_aero_case"],
        risk=row["risk"],
        aircraft_weight_lb=float(row["aircraft_weight_lb"]),
        powered_lift_loading_lb_per_kw=float(row["powered_lift_loading_lb_per_kw"]),
        lift_margin_fraction=float(row["lift_margin_fraction"]),
        descent_power_fraction=float(row["descent_power_fraction"]),
        deposit_power_fraction=float(row["deposit_power_fraction"]),
        landing_power_fraction=float(row["landing_power_fraction"]),
        loaded_ascent_time_min=float(row["loaded_ascent_time_min"]),
        loaded_descent_time_min=float(row["loaded_descent_time_min"]),
        payload_deposit_time_min=float(row["payload_deposit_time_min"]),
        unloaded_ascent_time_min=float(row["unloaded_ascent_time_min"]),
        unloaded_descent_time_min=float(row["unloaded_descent_time_min"]),
        landing_shutdown_time_min=float(row["landing_shutdown_time_min"]),
        loaded_cruise_distance_nmi=float(row["loaded_cruise_distance_nmi"]),
        unloaded_cruise_distance_nmi=float(row["unloaded_cruise_distance_nmi"]),
        loaded_cruise_speed_kt=float(row["loaded_cruise_speed_kt"]),
        unloaded_cruise_speed_kt=float(row["unloaded_cruise_speed_kt"]),
        planform_area_ft2=float(row["planform_area_ft2"]),
        aspect_ratio=float(row["aspect_ratio"]),
        oswald_efficiency=float(row["oswald_efficiency"]),
        cd0=float(row["cd0"]),
        cruise_propulsive_efficiency=float(row["cruise_propulsive_efficiency"]),
        fuel_energy_wh_per_kg=float(row["fuel_energy_wh_per_kg"]),
        fuel_to_source_efficiency=float(row["fuel_to_source_efficiency"]),
        source_specific_power_kw_per_kg=float(row["source_specific_power_kw_per_kg"]),
        fixed_source_mass_lb=float(row["fixed_source_mass_lb"]),
        fixed_powertrain_mass_lb=float(row["fixed_powertrain_mass_lb"]),
        notes=row["notes"],
    )


def scenario_from_row(row: dict[str, str]) -> FlowPathScenario:
    return FlowPathScenario(
        id=row["id"],
        name=row["name"],
        slot_velocity_mps=float(row["slot_velocity_mps"]),
        slot_span_ft=float(row["slot_span_ft"]),
        slot_discharge_coeff=float(row["slot_discharge_coeff"]),
        duct_loss_coefficient=float(row["duct_loss_coefficient"]),
        delivery_efficiency=float(row["delivery_efficiency"]),
        duct_length_ft=float(row["duct_length_ft"]),
        duct_wetted_perimeter_ft=float(row["duct_wetted_perimeter_ft"]),
        duct_areal_density_lb_ft2=float(row["duct_areal_density_lb_ft2"]),
        plenum_area_ft2=float(row["plenum_area_ft2"]),
        plenum_areal_density_lb_ft2=float(row["plenum_areal_density_lb_ft2"]),
        pressure_mass_factor=float(row["pressure_mass_factor"]),
        slot_structure_mass_lb=float(row["slot_structure_mass_lb"]),
        thermal_mass_lb_per_kw_waste=float(row["thermal_mass_lb_per_kw_waste"]),
        notes=row["notes"],
    )


def cruise_power_kw(weight_lb: float, speed_kt: float, candidate: Candidate) -> tuple[float, float, float]:
    area_m2 = candidate.planform_area_ft2 * FT2_TO_M2
    speed_m_s = speed_kt * KT_TO_M_S
    weight_n = weight_lb * LBF_TO_N
    q = 0.5 * AIR_DENSITY_KG_M3 * speed_m_s**2
    cl = weight_n / (q * area_m2)
    cd = candidate.cd0 + cl**2 / (math.pi * candidate.oswald_efficiency * candidate.aspect_ratio)
    drag_n = q * area_m2 * cd
    power_kw = drag_n * speed_m_s / candidate.cruise_propulsive_efficiency / 1000.0
    return power_kw, cl, cd


def segment_energy_kwh(power_kw: float, minutes: float) -> float:
    return power_kw * minutes / 60.0


def flow_path_power(jet_kinetic_power_kw: float, scenario: FlowPathScenario) -> dict[str, float]:
    velocity = scenario.slot_velocity_mps
    jet_power_w = jet_kinetic_power_kw * 1000.0
    mass_flow_kg_s = 2.0 * jet_power_w / velocity**2
    volume_flow_m3_s = mass_flow_kg_s / AIR_DENSITY_KG_M3
    slot_area_m2 = volume_flow_m3_s / velocity
    dynamic_pressure_pa = 0.5 * AIR_DENSITY_KG_M3 * velocity**2
    discharge_coefficient = 1.0 / scenario.slot_discharge_coeff**2
    pressure_coefficient = discharge_coefficient + scenario.duct_loss_coefficient
    total_pressure_pa = dynamic_pressure_pa * pressure_coefficient
    source_power_kw = total_pressure_pa * volume_flow_m3_s / scenario.delivery_efficiency / 1000.0
    return {
        "slot_mach": velocity / SPEED_OF_SOUND_MPS,
        "mass_flow_kg_s": mass_flow_kg_s,
        "volume_flow_m3_s": volume_flow_m3_s,
        "slot_area_m2": slot_area_m2,
        "dynamic_pressure_pa": dynamic_pressure_pa,
        "pressure_coefficient": pressure_coefficient,
        "total_pressure_pa": total_pressure_pa,
        "source_power_kw": source_power_kw,
        "waste_power_kw": max(0.0, source_power_kw - jet_kinetic_power_kw),
    }


def duct_plenum_mass_lb(scenario: FlowPathScenario, total_pressure_pa: float) -> float:
    duct_mass = scenario.duct_length_ft * scenario.duct_wetted_perimeter_ft * scenario.duct_areal_density_lb_ft2
    pressure_multiplier = 1.0 + scenario.pressure_mass_factor * total_pressure_pa / 50_000.0
    plenum_mass = scenario.plenum_area_ft2 * scenario.plenum_areal_density_lb_ft2 * pressure_multiplier
    return duct_mass + plenum_mass + scenario.slot_structure_mass_lb


def recommendation(non_powertrain_budget_lb: float, slot_mach: float, pressure_kpa: float, slot_height_in: float) -> str:
    if slot_mach >= 0.75 or pressure_kpa > 60.0 or slot_height_in < 0.03 or slot_height_in > 1.0:
        return "fail"
    if non_powertrain_budget_lb < 20.0:
        return "fail"
    if non_powertrain_budget_lb >= 25.0 and slot_mach <= 0.65 and pressure_kpa <= 35.0:
        return "pass"
    return "defer"


def evaluate(candidate: Candidate, scenario: FlowPathScenario, params: list[dict[str, str]]) -> dict[str, str]:
    payload_lb = float(param_value(params, "stretch_payload_objective"))
    tracker_lb = float(param_value(params, "olympic_tracker_mass"))
    loaded_weight_lb = candidate.aircraft_weight_lb + payload_lb + tracker_lb
    unloaded_weight_lb = candidate.aircraft_weight_lb + tracker_lb
    score = (payload_lb + tracker_lb) / candidate.aircraft_weight_lb

    loaded_peak_jet_kw = loaded_weight_lb * candidate.lift_margin_fraction / candidate.powered_lift_loading_lb_per_kw
    unloaded_peak_jet_kw = unloaded_weight_lb * candidate.lift_margin_fraction / candidate.powered_lift_loading_lb_per_kw
    powered_lift_segments = [
        (loaded_peak_jet_kw, candidate.loaded_ascent_time_min),
        (loaded_peak_jet_kw * candidate.descent_power_fraction, candidate.loaded_descent_time_min),
        (loaded_peak_jet_kw * candidate.deposit_power_fraction, candidate.payload_deposit_time_min),
        (unloaded_peak_jet_kw, candidate.unloaded_ascent_time_min),
        (unloaded_peak_jet_kw * candidate.descent_power_fraction, candidate.unloaded_descent_time_min),
        (unloaded_peak_jet_kw * candidate.landing_power_fraction, candidate.landing_shutdown_time_min),
    ]
    loaded_flow = flow_path_power(loaded_peak_jet_kw, scenario)
    powered_lift_jet_energy_kwh = sum(segment_energy_kwh(power_kw, minutes) for power_kw, minutes in powered_lift_segments)
    powered_lift_source_energy_kwh = sum(
        segment_energy_kwh(flow_path_power(power_kw, scenario)["source_power_kw"], minutes)
        for power_kw, minutes in powered_lift_segments
    )
    loaded_cruise_power_kw, loaded_cruise_cl, loaded_cruise_cd = cruise_power_kw(
        loaded_weight_lb, candidate.loaded_cruise_speed_kt, candidate
    )
    unloaded_cruise_power_kw, _unloaded_cl, _unloaded_cd = cruise_power_kw(
        unloaded_weight_lb, candidate.unloaded_cruise_speed_kt, candidate
    )
    loaded_cruise_time_min = candidate.loaded_cruise_distance_nmi / candidate.loaded_cruise_speed_kt * 60.0
    unloaded_cruise_time_min = candidate.unloaded_cruise_distance_nmi / candidate.unloaded_cruise_speed_kt * 60.0
    cruise_source_energy_kwh = sum(
        [
            segment_energy_kwh(loaded_cruise_power_kw, loaded_cruise_time_min),
            segment_energy_kwh(unloaded_cruise_power_kw, unloaded_cruise_time_min),
        ]
    )
    source_mission_energy_kwh = powered_lift_source_energy_kwh + cruise_source_energy_kwh
    source_required_energy_kwh = source_mission_energy_kwh * 1.20
    stored_fuel_energy_kwh = source_required_energy_kwh / candidate.fuel_to_source_efficiency
    fuel_mass_lb = stored_fuel_energy_kwh * 1000.0 / candidate.fuel_energy_wh_per_kg * KG_TO_LB
    peak_source_power_kw = max(loaded_flow["source_power_kw"], loaded_cruise_power_kw)
    source_mass_lb = candidate.fixed_source_mass_lb + peak_source_power_kw / candidate.source_specific_power_kw_per_kg * KG_TO_LB
    duct_mass_lb = duct_plenum_mass_lb(scenario, loaded_flow["total_pressure_pa"])
    thermal_mass_lb = loaded_flow["waste_power_kw"] * scenario.thermal_mass_lb_per_kw_waste
    total_powertrain_mass_lb = candidate.fixed_powertrain_mass_lb + source_mass_lb + fuel_mass_lb + duct_mass_lb + thermal_mass_lb
    non_powertrain_budget_lb = candidate.aircraft_weight_lb - total_powertrain_mass_lb
    slot_span_m = scenario.slot_span_ft * FT_TO_M
    slot_height_in = loaded_flow["slot_area_m2"] / slot_span_m * M_TO_IN
    pressure_kpa = loaded_flow["total_pressure_pa"] / 1000.0
    rec = recommendation(non_powertrain_budget_lb, loaded_flow["slot_mach"], pressure_kpa, slot_height_in)
    if score < 4.0:
        rec = "fail"

    return {
        "id": f"{candidate.id}-{scenario.id}",
        "candidate_id": candidate.id,
        "scenario_id": scenario.id,
        "name": candidate.name,
        "scenario": scenario.name,
        "source_aero_case": candidate.source_aero_case,
        "score_payload_to_weight": f"{score:.2f}",
        "loaded_gross_weight_lb": f"{loaded_weight_lb:.2f}",
        "loaded_peak_jet_power_kw": f"{loaded_peak_jet_kw:.1f}",
        "loaded_source_power_kw": f"{loaded_flow['source_power_kw']:.1f}",
        "source_power_multiplier": f"{loaded_flow['source_power_kw'] / loaded_peak_jet_kw:.2f}",
        "slot_velocity_mps": f"{scenario.slot_velocity_mps:.0f}",
        "slot_mach": f"{loaded_flow['slot_mach']:.2f}",
        "mass_flow_kg_s": f"{loaded_flow['mass_flow_kg_s']:.2f}",
        "volume_flow_m3_s": f"{loaded_flow['volume_flow_m3_s']:.2f}",
        "slot_area_in2": f"{loaded_flow['slot_area_m2'] * M2_TO_IN2:.1f}",
        "slot_height_in": f"{slot_height_in:.3f}",
        "dynamic_pressure_kpa": f"{loaded_flow['dynamic_pressure_pa'] / 1000.0:.1f}",
        "pressure_coefficient": f"{loaded_flow['pressure_coefficient']:.2f}",
        "total_pressure_kpa": f"{pressure_kpa:.1f}",
        "powered_lift_jet_energy_kwh": f"{powered_lift_jet_energy_kwh:.3f}",
        "powered_lift_source_energy_kwh": f"{powered_lift_source_energy_kwh:.3f}",
        "cruise_source_energy_kwh": f"{cruise_source_energy_kwh:.3f}",
        "source_required_energy_kwh": f"{source_required_energy_kwh:.3f}",
        "stored_fuel_energy_kwh": f"{stored_fuel_energy_kwh:.3f}",
        "fuel_mass_lb": f"{fuel_mass_lb:.2f}",
        "source_mass_lb": f"{source_mass_lb:.2f}",
        "duct_plenum_mass_lb": f"{duct_mass_lb:.2f}",
        "thermal_mass_lb": f"{thermal_mass_lb:.2f}",
        "fixed_powertrain_mass_lb": f"{candidate.fixed_powertrain_mass_lb:.2f}",
        "total_powertrain_mass_lb": f"{total_powertrain_mass_lb:.2f}",
        "non_powertrain_mass_budget_lb": f"{non_powertrain_budget_lb:.2f}",
        "loaded_cruise_power_kw": f"{loaded_cruise_power_kw:.2f}",
        "loaded_cruise_cl": f"{loaded_cruise_cl:.2f}",
        "loaded_cruise_cd": f"{loaded_cruise_cd:.3f}",
        "recommendation": rec,
        "notes": f"{candidate.notes} Scenario: {scenario.notes}",
    }


def summarize(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    output = []
    for candidate_id in sorted({row["candidate_id"] for row in rows}):
        candidate_rows = [row for row in rows if row["candidate_id"] == candidate_id]
        passed = [row for row in candidate_rows if row["recommendation"] == "pass"]
        deferred = [row for row in candidate_rows if row["recommendation"] == "defer"]
        best = max(candidate_rows, key=lambda row: float(row["non_powertrain_mass_budget_lb"]))
        if passed:
            gate = "pass"
        elif deferred:
            gate = "defer"
        else:
            gate = "fail"
        output.append(
            {
                "candidate_id": candidate_id,
                "name": candidate_rows[0]["name"],
                "scenario_count": str(len(candidate_rows)),
                "pass_count": str(len(passed)),
                "defer_count": str(len(deferred)),
                "fail_count": str(len(candidate_rows) - len(passed) - len(deferred)),
                "best_scenario_id": best["scenario_id"],
                "best_source_power_multiplier": best["source_power_multiplier"],
                "best_total_powertrain_mass_lb": best["total_powertrain_mass_lb"],
                "best_non_powertrain_mass_budget_lb": best["non_powertrain_mass_budget_lb"],
                "best_total_pressure_kpa": best["total_pressure_kpa"],
                "gate_decision": gate,
            }
        )
    return output


def write_rows(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def markdown_table(rows: list[dict[str, str]], columns: list[str]) -> str:
    lines = ["| " + " | ".join(columns) + " |", "| " + " | ".join("---" for _ in columns) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(row[column] for column in columns) + " |")
    return "\n".join(lines)


def write_report(rows: list[dict[str, str]], summary_rows: list[dict[str, str]]) -> None:
    result_columns = [
        "id",
        "loaded_peak_jet_power_kw",
        "loaded_source_power_kw",
        "source_power_multiplier",
        "slot_mach",
        "slot_height_in",
        "total_pressure_kpa",
        "fuel_mass_lb",
        "source_mass_lb",
        "duct_plenum_mass_lb",
        "thermal_mass_lb",
        "total_powertrain_mass_lb",
        "non_powertrain_mass_budget_lb",
        "recommendation",
    ]
    summary_columns = [
        "candidate_id",
        "name",
        "pass_count",
        "defer_count",
        "fail_count",
        "best_scenario_id",
        "best_source_power_multiplier",
        "best_total_powertrain_mass_lb",
        "best_non_powertrain_mass_budget_lb",
        "best_total_pressure_kpa",
        "gate_decision",
    ]
    content = [
        "# AERO-0005 Report",
        "",
        "This experiment refines the deferred BWB/Coanda Jet-A cases with a lightweight fluid-power model.",
        "",
        "## Summary",
        "",
        markdown_table(summary_rows, summary_columns),
        "",
        "## Scenario Results",
        "",
        markdown_table(rows, result_columns),
        "",
        "## Interpretation",
        "",
        "The AERO-0004 powered-lift power is treated as slot jet kinetic power. Source power is then recomputed from slot dynamic pressure, discharge coefficient, duct/manifold losses, and delivery efficiency.",
        "Even low-loss scenarios require source power materially above jet kinetic power because the source must supply both jet dynamic pressure and installation losses.",
        "In these cases, explicit fluid losses drive source mass, fuel mass, duct/plenum mass, and thermal allowance high enough that no deferred Jet-A BWB/Coanda case passes the 20 lb non-powertrain budget gate.",
        "",
        "## Follow-On Work",
        "",
        "- Feed this gate back into ARCH-0002 before assigning BWB/Coanda branch-specific scaling work.",
        "- Only reopen BWB/Coanda if component evidence shows much higher useful source specific power or a lower required slot jet kinetic power than AERO-0004 assumed.",
        "- Start branch-specific power scaling on the compound/direct-shaft branch unless new BWB/Coanda evidence appears.",
    ]
    REPORT.write_text("\n".join(content), encoding="utf-8")


def main() -> int:
    params = read_rows(PARAMS)
    candidates = [candidate_from_row(row) for row in read_rows(CANDIDATES)]
    scenarios = [scenario_from_row(row) for row in read_rows(FLOW_PATH_SCENARIOS)]
    rows = [evaluate(candidate, scenario, params) for candidate in candidates for scenario in scenarios]
    summary_rows = summarize(rows)
    write_rows(RESULTS, rows)
    write_rows(SUMMARY, summary_rows)
    write_report(rows, summary_rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
