#!/usr/bin/env python3
"""Run AERO-0006 JetCat-backed BWB Coanda lift-benefit gate."""

from __future__ import annotations

import csv
import math
import sys
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parents[2]
if str(WORKSPACE) not in sys.path:
    sys.path.insert(0, str(WORKSPACE))

PARAMS = ROOT / "params_snapshot.csv"
CANDIDATES = ROOT / "candidates.csv"
BENEFIT_SCENARIOS = ROOT / "benefit_scenarios.csv"
JETCAT_CATALOG = WORKSPACE / "catalog" / "jetcat_pro_turbines.csv"
RESULTS = ROOT / "results.csv"
SUMMARY = ROOT / "summary.csv"
REPORT = ROOT / "report.md"

AIR_DENSITY_KG_M3 = 1.225
SPEED_OF_SOUND_MPS = 343.0
JET_A_DENSITY_KG_PER_ML = 0.0008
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
    aircraft_weight_lb: float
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
    fixed_installation_mass_lb: float
    reserve_fraction: float
    notes: str


@dataclass(frozen=True)
class BenefitScenario:
    id: str
    name: str
    powered_lift_speed_kt: float
    unblown_cl: float
    lift_gain_factor: float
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


@dataclass(frozen=True)
class Turbine:
    id: str
    manufacturer: str
    model: str
    source_url: str
    mass_flow_kg_s: float
    consumption_full_load_ml_min: float
    weight_g: float
    exhaust_power_kw: float
    thrust_max_n: float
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
        aircraft_weight_lb=float(row["aircraft_weight_lb"]),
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
        fixed_installation_mass_lb=float(row["fixed_installation_mass_lb"]),
        reserve_fraction=float(row["reserve_fraction"]),
        notes=row["notes"],
    )


def scenario_from_row(row: dict[str, str]) -> BenefitScenario:
    return BenefitScenario(
        id=row["id"],
        name=row["name"],
        powered_lift_speed_kt=float(row["powered_lift_speed_kt"]),
        unblown_cl=float(row["unblown_cl"]),
        lift_gain_factor=float(row["lift_gain_factor"]),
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


def turbine_from_row(row: dict[str, str]) -> Turbine:
    return Turbine(
        id=row["id"],
        manufacturer=row["manufacturer"],
        model=row["model"],
        source_url=row["source_url"],
        mass_flow_kg_s=float(row["mass_flow_kg_s"]),
        consumption_full_load_ml_min=float(row["consumption_full_load_ml_min"]),
        weight_g=float(row["weight_g"]),
        exhaust_power_kw=float(row["exhaust_power_kw"]),
        thrust_max_n=float(row["thrust_max_n"]),
        notes=row["notes"],
    )


def cruise_power_kw(weight_lb: float, speed_kt: float, candidate: Candidate) -> float:
    area_m2 = candidate.planform_area_ft2 * FT2_TO_M2
    speed_m_s = speed_kt * KT_TO_M_S
    weight_n = weight_lb * LBF_TO_N
    q = 0.5 * AIR_DENSITY_KG_M3 * speed_m_s**2
    cl = weight_n / (q * area_m2)
    cd = candidate.cd0 + cl**2 / (math.pi * candidate.oswald_efficiency * candidate.aspect_ratio)
    drag_n = q * area_m2 * cd
    return drag_n * speed_m_s / candidate.cruise_propulsive_efficiency / 1000.0


def lift_power(weight_lb: float, candidate: Candidate, scenario: BenefitScenario) -> dict[str, float]:
    area_m2 = candidate.planform_area_ft2 * FT2_TO_M2
    speed_m_s = scenario.powered_lift_speed_kt * KT_TO_M_S
    weight_n = weight_lb * LBF_TO_N
    q_inf = 0.5 * AIR_DENSITY_KG_M3 * speed_m_s**2
    cl_required = weight_n / (q_inf * area_m2)
    delta_cl = max(0.0, cl_required - scenario.unblown_cl)
    c_mu = delta_cl / scenario.lift_gain_factor
    jet_power_kw = delta_cl * scenario.slot_velocity_mps * q_inf * area_m2 / (2.0 * scenario.lift_gain_factor) / 1000.0
    pressure_coefficient = 1.0 / scenario.slot_discharge_coeff**2 + scenario.duct_loss_coefficient
    source_power_kw = jet_power_kw * pressure_coefficient / scenario.delivery_efficiency
    mass_flow_kg_s = 2.0 * jet_power_kw * 1000.0 / scenario.slot_velocity_mps**2 if jet_power_kw > 0 else 0.0
    volume_flow_m3_s = mass_flow_kg_s / AIR_DENSITY_KG_M3
    slot_area_m2 = volume_flow_m3_s / scenario.slot_velocity_mps if scenario.slot_velocity_mps > 0 else 0.0
    slot_height_in = slot_area_m2 / (scenario.slot_span_ft * FT_TO_M) * M_TO_IN
    slot_dynamic_pressure_kpa = 0.5 * AIR_DENSITY_KG_M3 * scenario.slot_velocity_mps**2 / 1000.0
    total_pressure_kpa = slot_dynamic_pressure_kpa * pressure_coefficient
    return {
        "cl_required": cl_required,
        "delta_cl": delta_cl,
        "c_mu": c_mu,
        "jet_power_kw": jet_power_kw,
        "source_power_kw": source_power_kw,
        "mass_flow_kg_s": mass_flow_kg_s,
        "slot_height_in": slot_height_in,
        "slot_mach": scenario.slot_velocity_mps / SPEED_OF_SOUND_MPS,
        "pressure_coefficient": pressure_coefficient,
        "total_pressure_kpa": total_pressure_kpa,
    }


def segment_energy_kwh(power_kw: float, minutes: float) -> float:
    return power_kw * minutes / 60.0


def duct_plenum_mass_lb(scenario: BenefitScenario, total_pressure_kpa: float) -> float:
    duct_mass = scenario.duct_length_ft * scenario.duct_wetted_perimeter_ft * scenario.duct_areal_density_lb_ft2
    pressure_multiplier = 1.0 + scenario.pressure_mass_factor * total_pressure_kpa / 50.0
    plenum_mass = scenario.plenum_area_ft2 * scenario.plenum_areal_density_lb_ft2 * pressure_multiplier
    return duct_mass + plenum_mass + scenario.slot_structure_mass_lb


def recommendation(
    speed_qualifies: bool,
    c_mu: float,
    cl_required: float,
    slot_mach: float,
    total_pressure_kpa: float,
    slot_height_in: float,
    engine_count: int,
    non_powertrain_budget_lb: float,
) -> str:
    if not speed_qualifies:
        return "fail"
    if c_mu > 0.30 or cl_required > 6.0:
        return "fail"
    if slot_mach >= 0.75 or total_pressure_kpa > 60.0 or slot_height_in < 0.03 or slot_height_in > 1.0:
        return "fail"
    if engine_count > 2 or non_powertrain_budget_lb < 20.0:
        return "fail"
    if c_mu <= 0.20 and cl_required <= 4.0 and non_powertrain_budget_lb >= 25.0:
        return "pass"
    return "defer"


def evaluate(candidate: Candidate, scenario: BenefitScenario, turbine: Turbine, params: list[dict[str, str]]) -> dict[str, str]:
    payload_lb = float(param_value(params, "stretch_payload_objective"))
    tracker_lb = float(param_value(params, "olympic_tracker_mass"))
    loaded_weight_lb = candidate.aircraft_weight_lb + payload_lb + tracker_lb
    unloaded_weight_lb = candidate.aircraft_weight_lb + tracker_lb
    loaded_lift = lift_power(loaded_weight_lb, candidate, scenario)
    unloaded_lift = lift_power(unloaded_weight_lb, candidate, scenario)
    loaded_ascent_speed_limit_kt = float(param_value(params, "loaded_ascent_distance_limit")) / candidate.loaded_ascent_time_min * 60.0
    speed_qualifies = scenario.powered_lift_speed_kt <= loaded_ascent_speed_limit_kt

    powered_source_energy_kwh = sum(
        [
            segment_energy_kwh(loaded_lift["source_power_kw"], candidate.loaded_ascent_time_min),
            segment_energy_kwh(loaded_lift["source_power_kw"] * 0.55, candidate.loaded_descent_time_min),
            segment_energy_kwh(loaded_lift["source_power_kw"] * 0.75, candidate.payload_deposit_time_min),
            segment_energy_kwh(unloaded_lift["source_power_kw"], candidate.unloaded_ascent_time_min),
            segment_energy_kwh(unloaded_lift["source_power_kw"] * 0.55, candidate.unloaded_descent_time_min),
            segment_energy_kwh(unloaded_lift["source_power_kw"] * 0.25, candidate.landing_shutdown_time_min),
        ]
    )
    loaded_cruise_power_kw = cruise_power_kw(loaded_weight_lb, candidate.loaded_cruise_speed_kt, candidate)
    unloaded_cruise_power_kw = cruise_power_kw(unloaded_weight_lb, candidate.unloaded_cruise_speed_kt, candidate)
    cruise_energy_kwh = sum(
        [
            segment_energy_kwh(loaded_cruise_power_kw, candidate.loaded_cruise_distance_nmi / candidate.loaded_cruise_speed_kt * 60.0),
            segment_energy_kwh(unloaded_cruise_power_kw, candidate.unloaded_cruise_distance_nmi / candidate.unloaded_cruise_speed_kt * 60.0),
        ]
    )
    total_source_energy_kwh = (powered_source_energy_kwh + cruise_energy_kwh) * (1.0 + candidate.reserve_fraction)
    fuel_kg_per_kwh = turbine.consumption_full_load_ml_min * JET_A_DENSITY_KG_PER_ML * 60.0 / turbine.exhaust_power_kw
    fuel_mass_lb = total_source_energy_kwh * fuel_kg_per_kwh * KG_TO_LB
    peak_source_power_kw = max(loaded_lift["source_power_kw"], loaded_cruise_power_kw)
    engine_count = max(1, math.ceil(peak_source_power_kw / turbine.exhaust_power_kw))
    engine_mass_lb = engine_count * turbine.weight_g / 1000.0 * KG_TO_LB
    duct_mass_lb = duct_plenum_mass_lb(scenario, loaded_lift["total_pressure_kpa"])
    thermal_mass_lb = max(0.0, loaded_lift["source_power_kw"] - loaded_lift["jet_power_kw"]) * scenario.thermal_mass_lb_per_kw_waste
    total_system_mass_lb = engine_mass_lb + fuel_mass_lb + duct_mass_lb + thermal_mass_lb + candidate.fixed_installation_mass_lb
    non_powertrain_budget_lb = candidate.aircraft_weight_lb - total_system_mass_lb
    rec = recommendation(
        speed_qualifies,
        loaded_lift["c_mu"],
        loaded_lift["cl_required"],
        loaded_lift["slot_mach"],
        loaded_lift["total_pressure_kpa"],
        loaded_lift["slot_height_in"],
        engine_count,
        non_powertrain_budget_lb,
    )
    return {
        "id": f"{candidate.id}-{scenario.id}-{turbine.id}",
        "candidate_id": candidate.id,
        "scenario_id": scenario.id,
        "turbine_id": turbine.id,
        "turbine_model": turbine.model,
        "powered_lift_speed_kt": f"{scenario.powered_lift_speed_kt:.1f}",
        "loaded_ascent_speed_limit_kt": f"{loaded_ascent_speed_limit_kt:.1f}",
        "speed_qualifies": str(speed_qualifies).lower(),
        "unblown_cl": f"{scenario.unblown_cl:.2f}",
        "lift_gain_factor": f"{scenario.lift_gain_factor:.1f}",
        "loaded_cl_required": f"{loaded_lift['cl_required']:.2f}",
        "loaded_delta_cl": f"{loaded_lift['delta_cl']:.2f}",
        "loaded_c_mu": f"{loaded_lift['c_mu']:.2f}",
        "loaded_jet_power_kw": f"{loaded_lift['jet_power_kw']:.2f}",
        "loaded_source_power_kw": f"{loaded_lift['source_power_kw']:.2f}",
        "peak_source_power_kw": f"{peak_source_power_kw:.2f}",
        "engine_count": str(engine_count),
        "engine_mass_lb": f"{engine_mass_lb:.2f}",
        "fuel_mass_lb": f"{fuel_mass_lb:.2f}",
        "duct_plenum_mass_lb": f"{duct_mass_lb:.2f}",
        "thermal_mass_lb": f"{thermal_mass_lb:.2f}",
        "fixed_installation_mass_lb": f"{candidate.fixed_installation_mass_lb:.2f}",
        "total_system_mass_lb": f"{total_system_mass_lb:.2f}",
        "non_powertrain_mass_budget_lb": f"{non_powertrain_budget_lb:.2f}",
        "slot_height_in": f"{loaded_lift['slot_height_in']:.3f}",
        "slot_mach": f"{loaded_lift['slot_mach']:.2f}",
        "total_pressure_kpa": f"{loaded_lift['total_pressure_kpa']:.1f}",
        "recommendation": rec,
        "notes": f"{candidate.notes} Scenario: {scenario.notes} Source: {turbine.source_url}",
    }


def summarize(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    output = []
    for candidate_id in sorted({row["candidate_id"] for row in rows}):
        candidate_rows = [row for row in rows if row["candidate_id"] == candidate_id]
        passed = [row for row in candidate_rows if row["recommendation"] == "pass"]
        deferred = [row for row in candidate_rows if row["recommendation"] == "defer"]
        best = max(candidate_rows, key=lambda row: (row["recommendation"] == "pass", row["recommendation"] == "defer", float(row["non_powertrain_mass_budget_lb"])))
        gate = "pass" if passed else "defer" if deferred else "fail"
        output.append(
            {
                "candidate_id": candidate_id,
                "scenario_turbine_points": str(len(candidate_rows)),
                "pass_count": str(len(passed)),
                "defer_count": str(len(deferred)),
                "fail_count": str(len(candidate_rows) - len(passed) - len(deferred)),
                "best_id": best["id"],
                "best_turbine_model": best["turbine_model"],
                "best_scenario_id": best["scenario_id"],
                "best_loaded_c_mu": best["loaded_c_mu"],
                "best_loaded_cl_required": best["loaded_cl_required"],
                "best_non_powertrain_mass_budget_lb": best["non_powertrain_mass_budget_lb"],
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
        "scenario_id",
        "turbine_model",
        "powered_lift_speed_kt",
        "speed_qualifies",
        "lift_gain_factor",
        "loaded_cl_required",
        "loaded_c_mu",
        "loaded_source_power_kw",
        "engine_count",
        "total_system_mass_lb",
        "non_powertrain_mass_budget_lb",
        "recommendation",
    ]
    summary_columns = [
        "candidate_id",
        "scenario_turbine_points",
        "pass_count",
        "defer_count",
        "fail_count",
        "best_turbine_model",
        "best_scenario_id",
        "best_loaded_c_mu",
        "best_loaded_cl_required",
        "best_non_powertrain_mass_budget_lb",
        "gate_decision",
    ]
    content = [
        "# AERO-0006 Report",
        "",
        "This experiment uses the reusable JetCat PRO turbine catalog and a lightweight Coanda lift-benefit model to test whether real turbine source characteristics rescue the BWB/Coanda branch.",
        "",
        "## Summary",
        "",
        markdown_table(summary_rows, summary_columns),
        "",
        "## Results",
        "",
        markdown_table(rows, result_columns),
        "",
        "## Interpretation",
        "",
        "JetCat turbine source power density is not the limiting factor in this gate. The limiting factor is the low-speed lift requirement imposed by the loaded ascent/deposit distance constraint.",
        "At mission-compatible powered-lift speeds, the BWB needs implausibly high total lift coefficient and momentum coefficient even under optimistic Coanda lift-gain assumptions.",
        "Scenarios that reduce the required coefficient by flying faster violate the loaded ascent distance gate, so they do not rescue the architecture for this mission.",
        "",
        "## Follow-On Work",
        "",
        "- Keep the JetCat catalog for future turbine-backed source modeling.",
        "- Treat BWB/Coanda as rejected for near-term branch-specific scaling unless new evidence shows attainable low-speed circulation-control coefficients under the mission distance gates.",
        "- Proceed to branch-specific power scaling for the compound/direct-shaft architecture.",
    ]
    REPORT.write_text("\n".join(content), encoding="utf-8")


def main() -> int:
    params = read_rows(PARAMS)
    candidates = [candidate_from_row(row) for row in read_rows(CANDIDATES)]
    scenarios = [scenario_from_row(row) for row in read_rows(BENEFIT_SCENARIOS)]
    turbines = [turbine_from_row(row) for row in read_rows(JETCAT_CATALOG)]
    rows = [evaluate(candidate, scenario, turbine, params) for candidate in candidates for scenario in scenarios for turbine in turbines]
    summary_rows = summarize(rows)
    write_rows(RESULTS, rows)
    write_rows(SUMMARY, summary_rows)
    write_report(rows, summary_rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
