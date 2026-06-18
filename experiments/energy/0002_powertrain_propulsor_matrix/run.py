#!/usr/bin/env python3
"""Run ENERGY-0002 powertrain and propulsor matrix."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PARAMS = ROOT / "params_snapshot.csv"
DEMANDS = ROOT / "mission_demands.csv"
POWER_ARCHITECTURES = ROOT / "power_architectures.csv"
PROPULSORS = ROOT / "propulsor_architectures.csv"
COMPATIBILITY = ROOT / "compatibility.csv"
RESULTS = ROOT / "results.csv"
BRANCH_SUMMARY = ROOT / "branch_summary.csv"
REPORT = ROOT / "report.md"

KG_TO_LB = 2.20462262185
RISK_ORDER = {"low": 1, "medium": 2, "high": 3, "very_high": 4}
RISK_LABELS = {1: "low", 2: "medium", 3: "high", 4: "very_high"}


@dataclass(frozen=True)
class Demand:
    id: str
    source_energy_candidate: str
    name: str
    branch_class: str
    aircraft_weight_lb: float
    total_required_energy_kwh: float
    peak_power_kw: float
    source_recommendation: str
    notes: str


@dataclass(frozen=True)
class PowerArchitecture:
    id: str
    name: str
    energy_architecture: str
    carrier: str
    fuel_energy_wh_per_kg: float
    usable_battery_wh_per_kg: float
    conversion_efficiency: float
    converter_specific_power_kw_per_kg: float
    generator_specific_power_kw_per_kg: float
    generator_power_fraction: float
    generator_min_power_kw: float
    buffer_minutes_at_peak_deficit: float
    buffer_specific_energy_wh_per_kg: float
    fixed_converter_mass_lb: float
    fuel_system_mass_lb: float
    risk: str
    notes: str


@dataclass(frozen=True)
class Propulsor:
    id: str
    name: str
    propulsor_family: str
    requires_electric: bool
    requires_shaft: bool
    requires_jet_flow: bool
    propulsive_efficiency_factor: float
    motor_specific_power_kw_per_kg: float
    fixed_installation_mass_lb: float
    distribution_mass_lb_per_kw: float
    thermal_or_duct_mass_lb_per_kw: float
    risk: str
    notes: str


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def parse_bool(value: str) -> bool:
    return value.lower() == "true"


def param_value(params: list[dict[str, str]], name: str) -> str:
    for row in params:
        if row["name"] == name:
            return row["value"]
    raise KeyError(name)


def demand_from_row(row: dict[str, str]) -> Demand:
    return Demand(
        id=row["id"],
        source_energy_candidate=row["source_energy_candidate"],
        name=row["name"],
        branch_class=row["branch_class"],
        aircraft_weight_lb=float(row["aircraft_weight_lb"]),
        total_required_energy_kwh=float(row["total_required_energy_kwh"]),
        peak_power_kw=float(row["peak_power_kw"]),
        source_recommendation=row["source_recommendation"],
        notes=row["notes"],
    )


def power_from_row(row: dict[str, str]) -> PowerArchitecture:
    return PowerArchitecture(
        id=row["id"],
        name=row["name"],
        energy_architecture=row["energy_architecture"],
        carrier=row["carrier"],
        fuel_energy_wh_per_kg=float(row["fuel_energy_wh_per_kg"]),
        usable_battery_wh_per_kg=float(row["usable_battery_wh_per_kg"]),
        conversion_efficiency=float(row["conversion_efficiency"]),
        converter_specific_power_kw_per_kg=float(row["converter_specific_power_kw_per_kg"]),
        generator_specific_power_kw_per_kg=float(row["generator_specific_power_kw_per_kg"]),
        generator_power_fraction=float(row["generator_power_fraction"]),
        generator_min_power_kw=float(row["generator_min_power_kw"]),
        buffer_minutes_at_peak_deficit=float(row["buffer_minutes_at_peak_deficit"]),
        buffer_specific_energy_wh_per_kg=float(row["buffer_specific_energy_wh_per_kg"]),
        fixed_converter_mass_lb=float(row["fixed_converter_mass_lb"]),
        fuel_system_mass_lb=float(row["fuel_system_mass_lb"]),
        risk=row["risk"],
        notes=row["notes"],
    )


def propulsor_from_row(row: dict[str, str]) -> Propulsor:
    return Propulsor(
        id=row["id"],
        name=row["name"],
        propulsor_family=row["propulsor_family"],
        requires_electric=parse_bool(row["requires_electric"]),
        requires_shaft=parse_bool(row["requires_shaft"]),
        requires_jet_flow=parse_bool(row["requires_jet_flow"]),
        propulsive_efficiency_factor=float(row["propulsive_efficiency_factor"]),
        motor_specific_power_kw_per_kg=float(row["motor_specific_power_kw_per_kg"]),
        fixed_installation_mass_lb=float(row["fixed_installation_mass_lb"]),
        distribution_mass_lb_per_kw=float(row["distribution_mass_lb_per_kw"]),
        thermal_or_duct_mass_lb_per_kw=float(row["thermal_or_duct_mass_lb_per_kw"]),
        risk=row["risk"],
        notes=row["notes"],
    )


def compatibility_map(rows: list[dict[str, str]]) -> dict[tuple[str, str, str], dict[str, str]]:
    return {(row["branch_class"], row["power_architecture_id"], row["propulsor_id"]): row for row in rows}


def combined_risk(power: PowerArchitecture, propulsor: Propulsor, risk_modifier: int) -> str:
    risk = max(RISK_ORDER[power.risk], RISK_ORDER[propulsor.risk]) + risk_modifier
    return RISK_LABELS[min(4, risk)]


def powertrain_mass(demand: Demand, power: PowerArchitecture, propulsor: Propulsor) -> dict[str, float]:
    effective_energy_kwh = demand.total_required_energy_kwh / propulsor.propulsive_efficiency_factor
    effective_peak_kw = demand.peak_power_kw / propulsor.propulsive_efficiency_factor
    battery_mass_lb = 0.0
    fuel_mass_lb = 0.0
    converter_mass_lb = power.fixed_converter_mass_lb
    generator_mass_lb = 0.0
    buffer_battery_mass_lb = 0.0
    motor_mass_lb = 0.0

    if power.energy_architecture == "all_electric":
        energy_mass_kg = effective_energy_kwh * 1000.0 / power.usable_battery_wh_per_kg
        battery_mass_lb = energy_mass_kg * KG_TO_LB
    elif power.energy_architecture == "fuel_electric_hybrid":
        fuel_mass_kg = effective_energy_kwh * 1000.0 / (power.fuel_energy_wh_per_kg * power.conversion_efficiency)
        generator_power_kw = max(power.generator_min_power_kw, effective_peak_kw * power.generator_power_fraction)
        generator_mass_kg = generator_power_kw / power.generator_specific_power_kw_per_kg
        buffer_power_kw = max(0.0, effective_peak_kw - generator_power_kw)
        buffer_energy_kwh = buffer_power_kw * power.buffer_minutes_at_peak_deficit / 60.0
        buffer_battery_mass_kg = buffer_energy_kwh * 1000.0 / power.buffer_specific_energy_wh_per_kg
        fuel_mass_lb = fuel_mass_kg * KG_TO_LB
        generator_mass_lb = generator_mass_kg * KG_TO_LB
        buffer_battery_mass_lb = buffer_battery_mass_kg * KG_TO_LB
    elif power.energy_architecture == "fuel_only":
        fuel_mass_kg = effective_energy_kwh * 1000.0 / (power.fuel_energy_wh_per_kg * power.conversion_efficiency)
        converter_mass_kg = effective_peak_kw / power.converter_specific_power_kw_per_kg
        fuel_mass_lb = fuel_mass_kg * KG_TO_LB
        converter_mass_lb += converter_mass_kg * KG_TO_LB
    else:
        raise ValueError(f"Unsupported energy architecture: {power.energy_architecture}")

    if propulsor.requires_electric:
        if propulsor.motor_specific_power_kw_per_kg <= 0:
            raise ValueError(f"Electric propulsor missing motor specific power: {propulsor.id}")
        motor_mass_lb = effective_peak_kw / propulsor.motor_specific_power_kw_per_kg * KG_TO_LB

    fuel_system_mass_lb = power.fuel_system_mass_lb if power.carrier != "battery" else 0.0
    distribution_mass_lb = propulsor.fixed_installation_mass_lb + effective_peak_kw * propulsor.distribution_mass_lb_per_kw
    thermal_or_duct_mass_lb = effective_peak_kw * propulsor.thermal_or_duct_mass_lb_per_kw
    total_mass_lb = sum(
        [
            battery_mass_lb,
            fuel_mass_lb,
            converter_mass_lb,
            generator_mass_lb,
            buffer_battery_mass_lb,
            motor_mass_lb,
            fuel_system_mass_lb,
            distribution_mass_lb,
            thermal_or_duct_mass_lb,
        ]
    )
    return {
        "effective_energy_kwh": effective_energy_kwh,
        "effective_peak_kw": effective_peak_kw,
        "battery_mass_lb": battery_mass_lb,
        "fuel_mass_lb": fuel_mass_lb,
        "converter_mass_lb": converter_mass_lb,
        "generator_mass_lb": generator_mass_lb,
        "buffer_battery_mass_lb": buffer_battery_mass_lb,
        "motor_mass_lb": motor_mass_lb,
        "fuel_system_mass_lb": fuel_system_mass_lb,
        "distribution_mass_lb": distribution_mass_lb,
        "thermal_or_duct_mass_lb": thermal_or_duct_mass_lb,
        "total_powertrain_mass_lb": total_mass_lb,
    }


def recommendation(compatibility: str, total_mass_lb: float, non_powertrain_mass_lb: float, risk: str) -> str:
    if compatibility == "reject":
        return "reject"
    risk_level = RISK_ORDER[risk]
    if compatibility == "compatible" and total_mass_lb <= 25.0 and non_powertrain_mass_lb >= 25.0 and risk_level < 4:
        return "retain"
    if compatibility in {"compatible", "defer"} and total_mass_lb <= 36.0 and non_powertrain_mass_lb >= 14.0:
        return "defer"
    return "reject"


def reject_row(demand: Demand, power: PowerArchitecture, propulsor: Propulsor, aircraft_weight_limit: float, reason: str) -> dict[str, str]:
    return {
        "demand_id": demand.id,
        "branch_name": demand.name,
        "branch_class": demand.branch_class,
        "source_recommendation": demand.source_recommendation,
        "power_architecture_id": power.id,
        "power_architecture": power.name,
        "energy_architecture": power.energy_architecture,
        "carrier": power.carrier,
        "propulsor_id": propulsor.id,
        "propulsor": propulsor.name,
        "compatibility": "reject",
        "combined_risk": "very_high",
        "aircraft_weight_lb": f"{demand.aircraft_weight_lb:.1f}",
        "mass_margin_lb": f"{aircraft_weight_limit - demand.aircraft_weight_lb:.1f}",
        "total_required_energy_kwh": f"{demand.total_required_energy_kwh:.3f}",
        "peak_power_kw": f"{demand.peak_power_kw:.1f}",
        "effective_energy_kwh": "0.000",
        "effective_peak_kw": "0.0",
        "battery_mass_lb": "0.00",
        "fuel_mass_lb": "0.00",
        "converter_mass_lb": "0.00",
        "generator_mass_lb": "0.00",
        "buffer_battery_mass_lb": "0.00",
        "motor_mass_lb": "0.00",
        "fuel_system_mass_lb": "0.00",
        "distribution_mass_lb": "0.00",
        "thermal_or_duct_mass_lb": "0.00",
        "total_powertrain_mass_lb": "0.00",
        "non_powertrain_mass_budget_lb": f"{demand.aircraft_weight_lb:.2f}",
        "recommendation": "reject",
        "elimination_reason": reason,
        "notes": "Combination rejected before mass scoring.",
    }


def evaluate(
    demand: Demand,
    power: PowerArchitecture,
    propulsor: Propulsor,
    compatibility: dict[tuple[str, str, str], dict[str, str]],
    aircraft_weight_limit: float,
) -> dict[str, str]:
    compat = compatibility.get((demand.branch_class, power.id, propulsor.id))
    if compat is None:
        return reject_row(demand, power, propulsor, aircraft_weight_limit, "not_listed")

    if propulsor.requires_electric and power.energy_architecture == "fuel_only":
        return reject_row(demand, power, propulsor, aircraft_weight_limit, "electric_propulsor_with_fuel_only_power")
    if propulsor.requires_shaft and power.energy_architecture in {"all_electric", "fuel_electric_hybrid"}:
        return reject_row(demand, power, propulsor, aircraft_weight_limit, "shaft_propulsor_without_shaft_power")
    if propulsor.requires_jet_flow and power.carrier not in {"Jet-A"}:
        return reject_row(demand, power, propulsor, aircraft_weight_limit, "jet_flow_propulsor_without_jet_fuel_architecture")

    masses = powertrain_mass(demand, power, propulsor)
    non_powertrain_mass_lb = demand.aircraft_weight_lb - masses["total_powertrain_mass_lb"]
    risk = combined_risk(power, propulsor, int(compat["risk_modifier"]))
    rec = recommendation(compat["compatibility"], masses["total_powertrain_mass_lb"], non_powertrain_mass_lb, risk)
    if rec == "reject" and compat["compatibility"] != "reject":
        reason = "mass_or_risk_gate"
    elif compat["compatibility"] == "reject":
        reason = "compatibility_reject"
    else:
        reason = "none"

    return {
        "demand_id": demand.id,
        "branch_name": demand.name,
        "branch_class": demand.branch_class,
        "source_recommendation": demand.source_recommendation,
        "power_architecture_id": power.id,
        "power_architecture": power.name,
        "energy_architecture": power.energy_architecture,
        "carrier": power.carrier,
        "propulsor_id": propulsor.id,
        "propulsor": propulsor.name,
        "compatibility": compat["compatibility"],
        "combined_risk": risk,
        "aircraft_weight_lb": f"{demand.aircraft_weight_lb:.1f}",
        "mass_margin_lb": f"{aircraft_weight_limit - demand.aircraft_weight_lb:.1f}",
        "total_required_energy_kwh": f"{demand.total_required_energy_kwh:.3f}",
        "peak_power_kw": f"{demand.peak_power_kw:.1f}",
        "effective_energy_kwh": f"{masses['effective_energy_kwh']:.3f}",
        "effective_peak_kw": f"{masses['effective_peak_kw']:.1f}",
        "battery_mass_lb": f"{masses['battery_mass_lb']:.2f}",
        "fuel_mass_lb": f"{masses['fuel_mass_lb']:.2f}",
        "converter_mass_lb": f"{masses['converter_mass_lb']:.2f}",
        "generator_mass_lb": f"{masses['generator_mass_lb']:.2f}",
        "buffer_battery_mass_lb": f"{masses['buffer_battery_mass_lb']:.2f}",
        "motor_mass_lb": f"{masses['motor_mass_lb']:.2f}",
        "fuel_system_mass_lb": f"{masses['fuel_system_mass_lb']:.2f}",
        "distribution_mass_lb": f"{masses['distribution_mass_lb']:.2f}",
        "thermal_or_duct_mass_lb": f"{masses['thermal_or_duct_mass_lb']:.2f}",
        "total_powertrain_mass_lb": f"{masses['total_powertrain_mass_lb']:.2f}",
        "non_powertrain_mass_budget_lb": f"{non_powertrain_mass_lb:.2f}",
        "recommendation": rec,
        "elimination_reason": reason,
        "notes": compat["notes"],
    }


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def markdown_table(rows: list[dict[str, str]], columns: list[str]) -> str:
    lines = ["| " + " | ".join(columns) + " |", "| " + " | ".join("---" for _ in columns) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(row[column] for column in columns) + " |")
    return "\n".join(lines)


def best_by_branch(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    viable = [row for row in rows if row["recommendation"] != "reject"]
    scored = [row for row in rows if row["elimination_reason"] != "not_listed"]
    best_rows: list[dict[str, str]] = []
    for branch_name in sorted({row["branch_name"] for row in rows}):
        branch_rows = [row for row in viable if row["branch_name"] == branch_name]
        if branch_rows:
            best_rows.append(
                sorted(
                    branch_rows,
                    key=lambda row: (
                        0 if row["recommendation"] == "retain" else 1,
                        RISK_ORDER[row["combined_risk"]],
                        float(row["total_powertrain_mass_lb"]),
                    ),
                )[0]
            )
        else:
            rejected = [row for row in scored if row["branch_name"] == branch_name]
            best_rows.append(sorted(rejected, key=lambda row: float(row["total_powertrain_mass_lb"]))[0])
    return best_rows


def write_report(rows: list[dict[str, str]], summary_rows: list[dict[str, str]]) -> None:
    retained = [row for row in rows if row["recommendation"] == "retain"]
    deferred = [row for row in rows if row["recommendation"] == "defer"]
    rejected = [row for row in rows if row["recommendation"] == "reject"]
    scored_rows = [row for row in rows if row["elimination_reason"] != "not_listed"]
    top_rows = sorted(
        [row for row in scored_rows if row["recommendation"] != "reject"],
        key=lambda row: (RISK_ORDER[row["combined_risk"]], float(row["total_powertrain_mass_lb"])),
    )[:12]
    columns = [
        "branch_name",
        "power_architecture",
        "propulsor",
        "carrier",
        "fuel_mass_lb",
        "battery_mass_lb",
        "total_powertrain_mass_lb",
        "non_powertrain_mass_budget_lb",
        "combined_risk",
        "recommendation",
    ]
    content = [
        "# ENERGY-0002 Report",
        "",
        "This report was generated by `run.py` from the matrix input CSV files.",
        "",
        "## Recommendation Counts",
        "",
        f"- Retain: {len(retained)}",
        f"- Defer: {len(deferred)}",
        f"- Reject: {len(rejected)}",
        "",
        "## Best Non-Rejected Cases",
        "",
        markdown_table(top_rows, columns) if top_rows else "No non-rejected cases.",
        "",
        "## Best By Branch",
        "",
        markdown_table(summary_rows, columns),
        "",
        "## Interpretation",
        "",
        "Fuel mass is small compared with battery mass, but fuel-only and hybrid paths are often dominated by engine, generator, transmission, duct, and fixed installation mass.",
        "Direct fuel-only propeller paths are only provisionally attractive where a branch can tolerate shaft power without complex distributed mechanical lift.",
        "Direct jet and blown-slot paths avoid propeller gearboxes but remain deferred or rejected because low-speed efficiency, duct/thermal mass, and evidence risk dominate.",
        "Multirotor and BWB branches remain high-risk even when fuel is included; inclusion here is for robust elimination, not prioritization.",
        "",
        "## Follow-On Work",
        "",
        "- Build a small-engine and generator catalog for gasoline, diesel, Jet-A/turboshaft, and turbogenerator options.",
        "- Build a propulsor-specific peak-power model so direct prop, ducted fan, jet, and blown-slot paths stop sharing coarse segment power proxies.",
        "- Use this screen to eliminate paths before PicoGK geometry or detailed propulsion CAD work.",
    ]
    REPORT.write_text("\n".join(content), encoding="utf-8")


def main() -> int:
    params = read_rows(PARAMS)
    aircraft_weight_limit = float(param_value(params, "aircraft_weight_limit"))
    demands = [demand_from_row(row) for row in read_rows(DEMANDS)]
    power_architectures = [power_from_row(row) for row in read_rows(POWER_ARCHITECTURES)]
    propulsors = [propulsor_from_row(row) for row in read_rows(PROPULSORS)]
    compatibility = compatibility_map(read_rows(COMPATIBILITY))
    rows = [
        evaluate(demand, power, propulsor, compatibility, aircraft_weight_limit)
        for demand in demands
        for power in power_architectures
        for propulsor in propulsors
    ]
    summary_rows = best_by_branch(rows)
    write_csv(RESULTS, rows)
    write_csv(BRANCH_SUMMARY, summary_rows)
    write_report(rows, summary_rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
