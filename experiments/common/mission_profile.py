"""Generic DARPA LIFT mission-profile harness.

The harness keeps the documented mission rules separate from candidate-specific
phase allocations and power assumptions. Experiments can plug cases into this
module without copying timing, scoring, and energy math.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


KG_TO_LB = 2.20462262185
RISK_ORDER = {"low": 1, "medium": 2, "high": 3, "very_high": 4}


@dataclass(frozen=True)
class MissionRules:
    aircraft_weight_limit_lb: float
    minimum_payload_lb: float
    payload_to_weight_ratio_objective: float
    loaded_segment_distance_nmi: float
    unloaded_segment_distance_nmi: float
    mission_time_limit_min: float
    mission_time_objective_min: float
    loaded_ascent_distance_limit_nmi: float
    unloaded_ascent_distance_limit_nmi: float
    loaded_descent_distance_limit_nmi: float
    unloaded_descent_distance_limit_nmi: float


@dataclass(frozen=True)
class MissionCase:
    id: str
    name: str
    architecture_ref: str
    powertrain_ref: str
    powertrain_model_id: str
    aero_ref: str
    aircraft_weight_lb: float
    payload_lb: float
    tracker_lb: float
    loaded_ascent_time_min: float
    loaded_ascent_distance_nmi: float
    loaded_ascent_power_kw: float
    loaded_cruise_speed_kt: float
    loaded_cruise_power_kw: float
    loaded_descent_time_min: float
    loaded_descent_distance_nmi: float
    loaded_descent_power_kw: float
    payload_deposit_time_min: float
    payload_deposit_power_kw: float
    unloaded_ascent_time_min: float
    unloaded_ascent_distance_nmi: float
    unloaded_ascent_power_kw: float
    unloaded_cruise_speed_kt: float
    unloaded_cruise_power_kw: float
    unloaded_descent_time_min: float
    unloaded_descent_distance_nmi: float
    unloaded_descent_power_kw: float
    landing_shutdown_time_min: float
    landing_shutdown_power_kw: float
    reserve_fraction: float
    payload_deposit_risk: str
    transition_risk: str
    energy_risk: str
    notes: str


@dataclass(frozen=True)
class PowertrainMassModel:
    id: str
    name: str
    carrier: str
    usable_specific_energy_wh_per_kg: float
    source_specific_power_kw_per_kg: float
    fixed_source_mass_lb: float
    fixed_distribution_mass_lb: float
    distribution_mass_lb_per_kw: float
    thermal_or_duct_mass_lb_per_kw: float
    notes: str


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def parameter_map(path: Path) -> dict[str, float | str]:
    params: dict[str, float | str] = {}
    for row in read_rows(path):
        value = row["value"]
        try:
            params[row["name"]] = float(value)
        except ValueError:
            params[row["name"]] = value
    return params


def mission_rules_from_params(path: Path) -> MissionRules:
    params = parameter_map(path)
    return MissionRules(
        aircraft_weight_limit_lb=float(params["aircraft_weight_limit"]),
        minimum_payload_lb=float(params["minimum_qualifying_payload"]),
        payload_to_weight_ratio_objective=float(params["payload_to_weight_ratio_objective"]),
        loaded_segment_distance_nmi=float(params["loaded_segment_distance"]),
        unloaded_segment_distance_nmi=float(params["unloaded_segment_distance"]),
        mission_time_limit_min=float(params["mission_time_limit"]),
        mission_time_objective_min=float(params["mission_time_objective"]),
        loaded_ascent_distance_limit_nmi=float(params["loaded_ascent_distance_limit"]),
        unloaded_ascent_distance_limit_nmi=float(params["unloaded_ascent_distance_limit"]),
        loaded_descent_distance_limit_nmi=float(params["loaded_descent_distance_limit"]),
        unloaded_descent_distance_limit_nmi=float(params["unloaded_descent_distance_limit"]),
    )


def mission_case_from_row(row: dict[str, str]) -> MissionCase:
    return MissionCase(
        id=row["id"],
        name=row["name"],
        architecture_ref=row["architecture_ref"],
        powertrain_ref=row["powertrain_ref"],
        powertrain_model_id=row["powertrain_model_id"],
        aero_ref=row["aero_ref"],
        aircraft_weight_lb=float(row["aircraft_weight_lb"]),
        payload_lb=float(row["payload_lb"]),
        tracker_lb=float(row["tracker_lb"]),
        loaded_ascent_time_min=float(row["loaded_ascent_time_min"]),
        loaded_ascent_distance_nmi=float(row["loaded_ascent_distance_nmi"]),
        loaded_ascent_power_kw=float(row["loaded_ascent_power_kw"]),
        loaded_cruise_speed_kt=float(row["loaded_cruise_speed_kt"]),
        loaded_cruise_power_kw=float(row["loaded_cruise_power_kw"]),
        loaded_descent_time_min=float(row["loaded_descent_time_min"]),
        loaded_descent_distance_nmi=float(row["loaded_descent_distance_nmi"]),
        loaded_descent_power_kw=float(row["loaded_descent_power_kw"]),
        payload_deposit_time_min=float(row["payload_deposit_time_min"]),
        payload_deposit_power_kw=float(row["payload_deposit_power_kw"]),
        unloaded_ascent_time_min=float(row["unloaded_ascent_time_min"]),
        unloaded_ascent_distance_nmi=float(row["unloaded_ascent_distance_nmi"]),
        unloaded_ascent_power_kw=float(row["unloaded_ascent_power_kw"]),
        unloaded_cruise_speed_kt=float(row["unloaded_cruise_speed_kt"]),
        unloaded_cruise_power_kw=float(row["unloaded_cruise_power_kw"]),
        unloaded_descent_time_min=float(row["unloaded_descent_time_min"]),
        unloaded_descent_distance_nmi=float(row["unloaded_descent_distance_nmi"]),
        unloaded_descent_power_kw=float(row["unloaded_descent_power_kw"]),
        landing_shutdown_time_min=float(row["landing_shutdown_time_min"]),
        landing_shutdown_power_kw=float(row["landing_shutdown_power_kw"]),
        reserve_fraction=float(row["reserve_fraction"]),
        payload_deposit_risk=row["payload_deposit_risk"],
        transition_risk=row["transition_risk"],
        energy_risk=row["energy_risk"],
        notes=row["notes"],
    )


def powertrain_mass_model_from_row(row: dict[str, str]) -> PowertrainMassModel:
    return PowertrainMassModel(
        id=row["id"],
        name=row["name"],
        carrier=row["carrier"],
        usable_specific_energy_wh_per_kg=float(row["usable_specific_energy_wh_per_kg"]),
        source_specific_power_kw_per_kg=float(row["source_specific_power_kw_per_kg"]),
        fixed_source_mass_lb=float(row["fixed_source_mass_lb"]),
        fixed_distribution_mass_lb=float(row["fixed_distribution_mass_lb"]),
        distribution_mass_lb_per_kw=float(row["distribution_mass_lb_per_kw"]),
        thermal_or_duct_mass_lb_per_kw=float(row["thermal_or_duct_mass_lb_per_kw"]),
        notes=row["notes"],
    )


def powertrain_mass_models_from_rows(rows: list[dict[str, str]]) -> dict[str, PowertrainMassModel]:
    return {model.id: model for model in [powertrain_mass_model_from_row(row) for row in rows]}


def segment_energy_kwh(power_kw: float, time_min: float) -> float:
    return power_kw * time_min / 60.0


def risk_score(case: MissionCase) -> int:
    return sum(RISK_ORDER[value] for value in [case.payload_deposit_risk, case.transition_risk, case.energy_risk])


def recommendation(qualifies: bool, time_margin_min: float, score: float, risk: int, non_energy_mass_budget_lb: float) -> str:
    if not qualifies:
        return "reject"
    if non_energy_mass_budget_lb < 20.0:
        return "reject"
    if risk >= 10 or time_margin_min < 5.0 or score < 4.0 or non_energy_mass_budget_lb < 25.0:
        return "defer"
    return "retain"


def evaluate_mission_case(case: MissionCase, rules: MissionRules, mass_model: PowertrainMassModel) -> dict[str, str]:
    loaded_cruise_time_min = rules.loaded_segment_distance_nmi / case.loaded_cruise_speed_kt * 60.0
    unloaded_cruise_time_min = rules.unloaded_segment_distance_nmi / case.unloaded_cruise_speed_kt * 60.0
    total_time_min = sum(
        [
            case.loaded_ascent_time_min,
            loaded_cruise_time_min,
            case.loaded_descent_time_min,
            case.payload_deposit_time_min,
            case.unloaded_ascent_time_min,
            unloaded_cruise_time_min,
            case.unloaded_descent_time_min,
            case.landing_shutdown_time_min,
        ]
    )
    segment_energies = {
        "loaded_ascent": segment_energy_kwh(case.loaded_ascent_power_kw, case.loaded_ascent_time_min),
        "loaded_cruise": segment_energy_kwh(case.loaded_cruise_power_kw, loaded_cruise_time_min),
        "loaded_descent": segment_energy_kwh(case.loaded_descent_power_kw, case.loaded_descent_time_min),
        "payload_deposit": segment_energy_kwh(case.payload_deposit_power_kw, case.payload_deposit_time_min),
        "unloaded_ascent": segment_energy_kwh(case.unloaded_ascent_power_kw, case.unloaded_ascent_time_min),
        "unloaded_cruise": segment_energy_kwh(case.unloaded_cruise_power_kw, unloaded_cruise_time_min),
        "unloaded_descent": segment_energy_kwh(case.unloaded_descent_power_kw, case.unloaded_descent_time_min),
        "landing_shutdown": segment_energy_kwh(case.landing_shutdown_power_kw, case.landing_shutdown_time_min),
    }
    mission_energy_kwh = sum(segment_energies.values())
    reserve_energy_kwh = mission_energy_kwh * case.reserve_fraction
    total_required_energy_kwh = mission_energy_kwh + reserve_energy_kwh
    peak_power_kw = max(
        [
            case.loaded_ascent_power_kw,
            case.loaded_cruise_power_kw,
            case.loaded_descent_power_kw,
            case.payload_deposit_power_kw,
            case.unloaded_ascent_power_kw,
            case.unloaded_cruise_power_kw,
            case.unloaded_descent_power_kw,
            case.landing_shutdown_power_kw,
        ]
    )
    energy_carrier_mass_lb = total_required_energy_kwh * 1000.0 / mass_model.usable_specific_energy_wh_per_kg * KG_TO_LB
    source_mass_lb = mass_model.fixed_source_mass_lb
    if mass_model.source_specific_power_kw_per_kg > 0:
        source_mass_lb += peak_power_kw / mass_model.source_specific_power_kw_per_kg * KG_TO_LB
    distribution_mass_lb = mass_model.fixed_distribution_mass_lb + peak_power_kw * mass_model.distribution_mass_lb_per_kw
    thermal_or_duct_mass_lb = peak_power_kw * mass_model.thermal_or_duct_mass_lb_per_kw
    total_powertrain_mass_lb = sum(
        [
            energy_carrier_mass_lb,
            source_mass_lb,
            distribution_mass_lb,
            thermal_or_duct_mass_lb,
        ]
    )
    non_energy_mass_budget_lb = case.aircraft_weight_lb - total_powertrain_mass_lb
    scoring_payload_lb = case.payload_lb + case.tracker_lb
    score = scoring_payload_lb / case.aircraft_weight_lb
    loaded_gross_weight_lb = case.aircraft_weight_lb + scoring_payload_lb
    unloaded_gross_weight_lb = case.aircraft_weight_lb + case.tracker_lb
    qualifies_mass = case.aircraft_weight_lb < rules.aircraft_weight_limit_lb
    qualifies_payload = case.payload_lb >= rules.minimum_payload_lb
    qualifies_score = score >= rules.payload_to_weight_ratio_objective
    qualifies_time = total_time_min <= rules.mission_time_limit_min
    qualifies_objective_time = total_time_min <= rules.mission_time_objective_min
    qualifies_loaded_ascent = case.loaded_ascent_distance_nmi <= rules.loaded_ascent_distance_limit_nmi
    qualifies_unloaded_ascent = case.unloaded_ascent_distance_nmi <= rules.unloaded_ascent_distance_limit_nmi
    qualifies_loaded_descent = case.loaded_descent_distance_nmi <= rules.loaded_descent_distance_limit_nmi
    qualifies_unloaded_descent = case.unloaded_descent_distance_nmi <= rules.unloaded_descent_distance_limit_nmi
    qualifies = all(
        [
            qualifies_mass,
            qualifies_payload,
            qualifies_time,
            qualifies_loaded_ascent,
            qualifies_unloaded_ascent,
            qualifies_loaded_descent,
            qualifies_unloaded_descent,
        ]
    )
    risk = risk_score(case)
    time_margin_min = rules.mission_time_limit_min - total_time_min
    objective_time_margin_min = rules.mission_time_objective_min - total_time_min

    return {
        "id": case.id,
        "name": case.name,
        "architecture_ref": case.architecture_ref,
        "powertrain_ref": case.powertrain_ref,
        "powertrain_model_id": case.powertrain_model_id,
        "powertrain_model": mass_model.name,
        "carrier": mass_model.carrier,
        "aero_ref": case.aero_ref,
        "aircraft_weight_lb": f"{case.aircraft_weight_lb:.1f}",
        "payload_lb": f"{case.payload_lb:.1f}",
        "tracker_lb": f"{case.tracker_lb:.2f}",
        "score_payload_to_weight": f"{score:.2f}",
        "loaded_gross_weight_lb": f"{loaded_gross_weight_lb:.2f}",
        "unloaded_gross_weight_lb": f"{unloaded_gross_weight_lb:.2f}",
        "loaded_cruise_time_min": f"{loaded_cruise_time_min:.2f}",
        "unloaded_cruise_time_min": f"{unloaded_cruise_time_min:.2f}",
        "total_time_min": f"{total_time_min:.2f}",
        "time_margin_min": f"{time_margin_min:.2f}",
        "objective_time_margin_min": f"{objective_time_margin_min:.2f}",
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
        "peak_power_kw": f"{peak_power_kw:.1f}",
        "usable_specific_energy_wh_per_kg": f"{mass_model.usable_specific_energy_wh_per_kg:.0f}",
        "energy_carrier_mass_lb": f"{energy_carrier_mass_lb:.2f}",
        "source_mass_lb": f"{source_mass_lb:.2f}",
        "distribution_mass_lb": f"{distribution_mass_lb:.2f}",
        "thermal_or_duct_mass_lb": f"{thermal_or_duct_mass_lb:.2f}",
        "total_powertrain_mass_lb": f"{total_powertrain_mass_lb:.2f}",
        "energy_mass_lb": f"{total_powertrain_mass_lb:.2f}",
        "non_energy_mass_budget_lb": f"{non_energy_mass_budget_lb:.2f}",
        "qualifies_mass": str(qualifies_mass).lower(),
        "qualifies_payload": str(qualifies_payload).lower(),
        "qualifies_score_objective": str(qualifies_score).lower(),
        "qualifies_time": str(qualifies_time).lower(),
        "qualifies_objective_time": str(qualifies_objective_time).lower(),
        "qualifies_loaded_ascent": str(qualifies_loaded_ascent).lower(),
        "qualifies_unloaded_ascent": str(qualifies_unloaded_ascent).lower(),
        "qualifies_loaded_descent": str(qualifies_loaded_descent).lower(),
        "qualifies_unloaded_descent": str(qualifies_unloaded_descent).lower(),
        "risk_score": str(risk),
        "recommendation": recommendation(qualifies, time_margin_min, score, risk, non_energy_mass_budget_lb),
        "notes": case.notes,
    }


def markdown_table(rows: list[dict[str, str]], columns: list[str]) -> str:
    lines = ["| " + " | ".join(columns) + " |", "| " + " | ".join("---" for _ in columns) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(row[column] for column in columns) + " |")
    return "\n".join(lines)
