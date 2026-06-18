#!/usr/bin/env python3
"""Run ENERGY-0001 energy storage trade."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PARAMS = ROOT / "params_snapshot.csv"
DEMANDS = ROOT / "mission_demands.csv"
SYSTEMS = ROOT / "energy_systems.csv"
RESULTS = ROOT / "results.csv"
REPORT = ROOT / "report.md"

KG_TO_LB = 2.20462262185
RISK_ORDER = {"low": 1, "medium": 2, "high": 3, "very_high": 4}


@dataclass(frozen=True)
class Demand:
    id: str
    source_energy_candidate: str
    name: str
    branch_class: str
    aircraft_weight_lb: float
    mission_energy_kwh: float
    total_required_energy_kwh: float
    peak_power_kw: float
    source_recommendation: str
    notes: str


@dataclass(frozen=True)
class EnergySystem:
    id: str
    name: str
    system_type: str
    usable_primary_energy_wh_per_kg: float
    fixed_mass_lb: float
    specific_power_kw_per_kg: float
    generator_power_fraction: float
    generator_min_power_kw: float
    buffer_minutes_at_peak_deficit: float
    buffer_specific_energy_wh_per_kg: float
    risk: str
    notes: str


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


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
        mission_energy_kwh=float(row["mission_energy_kwh"]),
        total_required_energy_kwh=float(row["total_required_energy_kwh"]),
        peak_power_kw=float(row["peak_power_kw"]),
        source_recommendation=row["source_recommendation"],
        notes=row["notes"],
    )


def system_from_row(row: dict[str, str]) -> EnergySystem:
    return EnergySystem(
        id=row["id"],
        name=row["name"],
        system_type=row["system_type"],
        usable_primary_energy_wh_per_kg=float(row["usable_primary_energy_wh_per_kg"]),
        fixed_mass_lb=float(row["fixed_mass_lb"]),
        specific_power_kw_per_kg=float(row["specific_power_kw_per_kg"]),
        generator_power_fraction=float(row["generator_power_fraction"]),
        generator_min_power_kw=float(row["generator_min_power_kw"]),
        buffer_minutes_at_peak_deficit=float(row["buffer_minutes_at_peak_deficit"]),
        buffer_specific_energy_wh_per_kg=float(row["buffer_specific_energy_wh_per_kg"]),
        risk=row["risk"],
        notes=row["notes"],
    )


def battery_mass_lb(demand: Demand, system: EnergySystem) -> tuple[float, float, float, float]:
    energy_mass_kg = demand.total_required_energy_kwh * 1000.0 / system.usable_primary_energy_wh_per_kg
    power_mass_kg = demand.peak_power_kw / system.specific_power_kw_per_kg
    pack_mass_lb = max(energy_mass_kg, power_mass_kg) * KG_TO_LB
    return pack_mass_lb + system.fixed_mass_lb, pack_mass_lb, 0.0, 0.0


def hybrid_mass_lb(demand: Demand, system: EnergySystem) -> tuple[float, float, float, float]:
    generator_power_kw = max(system.generator_min_power_kw, demand.peak_power_kw * system.generator_power_fraction)
    fuel_mass_kg = demand.total_required_energy_kwh * 1000.0 / system.usable_primary_energy_wh_per_kg
    generator_mass_kg = generator_power_kw / system.specific_power_kw_per_kg
    buffer_power_kw = max(0.0, demand.peak_power_kw - generator_power_kw)
    buffer_energy_kwh = buffer_power_kw * system.buffer_minutes_at_peak_deficit / 60.0
    buffer_mass_kg = buffer_energy_kwh * 1000.0 / system.buffer_specific_energy_wh_per_kg
    fuel_mass_lb = fuel_mass_kg * KG_TO_LB
    generator_mass_lb = generator_mass_kg * KG_TO_LB
    buffer_mass_lb = buffer_mass_kg * KG_TO_LB
    total_mass_lb = fuel_mass_lb + generator_mass_lb + buffer_mass_lb + system.fixed_mass_lb
    return total_mass_lb, fuel_mass_lb, generator_mass_lb, buffer_mass_lb


def recommendation(energy_system_mass_lb: float, non_energy_mass_budget_lb: float, risk: str) -> str:
    risk_level = RISK_ORDER[risk]
    if energy_system_mass_lb <= 25.0 and non_energy_mass_budget_lb >= 25.0 and risk_level < 4:
        return "retain"
    if energy_system_mass_lb <= 30.0 and non_energy_mass_budget_lb >= 20.0:
        return "defer"
    return "reject"


def evaluate(demand: Demand, system: EnergySystem, aircraft_weight_limit: float) -> dict[str, str]:
    if system.system_type == "battery":
        energy_system_mass_lb, storage_mass_lb, generator_mass_lb, buffer_mass_lb = battery_mass_lb(demand, system)
    elif system.system_type == "hybrid":
        energy_system_mass_lb, storage_mass_lb, generator_mass_lb, buffer_mass_lb = hybrid_mass_lb(demand, system)
    else:
        raise ValueError(f"Unsupported system type: {system.system_type}")

    non_energy_mass_budget_lb = demand.aircraft_weight_lb - energy_system_mass_lb
    mass_margin_lb = aircraft_weight_limit - demand.aircraft_weight_lb
    rec = recommendation(energy_system_mass_lb, non_energy_mass_budget_lb, system.risk)

    return {
        "demand_id": demand.id,
        "source_energy_candidate": demand.source_energy_candidate,
        "branch_name": demand.name,
        "branch_class": demand.branch_class,
        "system_id": system.id,
        "system_name": system.name,
        "system_type": system.system_type,
        "aircraft_weight_lb": f"{demand.aircraft_weight_lb:.1f}",
        "mass_margin_lb": f"{mass_margin_lb:.1f}",
        "total_required_energy_kwh": f"{demand.total_required_energy_kwh:.3f}",
        "peak_power_kw": f"{demand.peak_power_kw:.1f}",
        "usable_primary_energy_wh_per_kg": f"{system.usable_primary_energy_wh_per_kg:.0f}",
        "storage_or_fuel_mass_lb": f"{storage_mass_lb:.2f}",
        "generator_mass_lb": f"{generator_mass_lb:.2f}",
        "buffer_mass_lb": f"{buffer_mass_lb:.2f}",
        "fixed_mass_lb": f"{system.fixed_mass_lb:.2f}",
        "energy_system_mass_lb": f"{energy_system_mass_lb:.2f}",
        "non_energy_mass_budget_lb": f"{non_energy_mass_budget_lb:.2f}",
        "risk": system.risk,
        "recommendation": rec,
        "notes": system.notes,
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
    top_rows = sorted(rows, key=lambda row: (float(row["energy_system_mass_lb"]), RISK_ORDER[row["risk"]]))[:10]
    columns = [
        "branch_name",
        "system_name",
        "total_required_energy_kwh",
        "peak_power_kw",
        "energy_system_mass_lb",
        "non_energy_mass_budget_lb",
        "risk",
        "recommendation",
    ]
    content = [
        "# ENERGY-0001 Report",
        "",
        "This report was generated by `run.py` from `mission_demands.csv`, `energy_systems.csv`, and `params_snapshot.csv`.",
        "",
        "## Best Mass Cases",
        "",
        markdown_table(top_rows, columns),
        "",
        "## Recommendation Counts",
        "",
        f"- Retain: {len(retained)}",
        f"- Defer: {len(deferred)}",
        f"- Reject: {len(rejected)}",
        "",
        "## Retained Cases",
        "",
        markdown_table(retained, columns) if retained else "No cases retained.",
        "",
        "## Interpretation",
        "",
        "Current-pack battery-only systems remain mass-constrained, but aggressive 300 Wh/kg usable pack assumptions cross the coarse retain band.",
        "Aggressive series-hybrid assumptions also cross the retain band for selected branches, while conservative hybrid assumptions are generator-mass limited.",
        "Fuel-cell hybrid remains rejected here because specific power and fixed balance-of-plant mass are too constraining at this scale.",
        "",
        "## Follow-On Work",
        "",
        "- Build `propulsion/0002_motor_prop_catalog` to replace segment peak-power placeholders.",
        "- Build a hybrid-specific thermal, fuel, and generator transient experiment before selecting hybrid as baseline.",
        "- Feed reviewed energy-system mass bands back into `docs/design_parameters.csv` after a second pass.",
    ]
    REPORT.write_text("\n".join(content), encoding="utf-8")


def main() -> int:
    params = read_rows(PARAMS)
    aircraft_weight_limit = float(param_value(params, "aircraft_weight_limit"))
    demands = [demand_from_row(row) for row in read_rows(DEMANDS)]
    systems = [system_from_row(row) for row in read_rows(SYSTEMS)]
    rows = [evaluate(demand, system, aircraft_weight_limit) for demand in demands for system in systems]
    write_results(rows)
    write_report(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
