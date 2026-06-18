#!/usr/bin/env python3
"""Generate rollup summaries for DARPA LIFT requirement CSVs."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


SOURCE_FIELDS = {
    "id",
    "parent_ids",
    "category",
    "subsystem",
    "requirement",
    "design_parameter",
    "threshold",
    "objective",
    "unit",
    "verification_method",
    "rationale",
    "status",
    "notes",
}


@dataclass(frozen=True)
class ClassSummary:
    file: str
    requirements: int
    unique_ids: int
    duplicate_ids: str
    missing_parent_refs: str
    draft: int
    active: int
    needs_review: int
    other_status: int
    tbd_thresholds: int
    tbd_objectives: int
    categories: str
    subsystems: str


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return list(reader)


def write_csv(path: Path, rows: list[ClassSummary]) -> None:
    fieldnames = [field.name for field in ClassSummary.__dataclass_fields__.values()]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row.__dict__)


def design_csv_files(design_dir: Path, output_paths: Iterable[Path]) -> list[Path]:
    outputs = {path.resolve() for path in output_paths}
    files = []
    for path in sorted(design_dir.glob("*.csv")):
        if path.resolve() in outputs:
            continue
        files.append(path)
    return files


def duplicate_values(values: list[str]) -> list[str]:
    counts = Counter(values)
    return sorted(value for value, count in counts.items() if count > 1)


def split_semicolon(value: str) -> list[str]:
    return [item.strip() for item in value.split(";") if item.strip()]


def top_counts(counter: Counter[str], limit: int = 8) -> str:
    if not counter:
        return ""
    return "; ".join(f"{name}:{count}" for name, count in counter.most_common(limit))


def summarize_class(path: Path, rows: list[dict[str, str]], competition_ids: set[str]) -> ClassSummary:
    ids = [row.get("id", "") for row in rows]
    statuses = Counter(row.get("status", "").strip().lower() for row in rows)
    categories = Counter(row.get("category", "").strip() for row in rows if row.get("category", "").strip())
    subsystems = Counter(row.get("subsystem", "").strip() for row in rows if row.get("subsystem", "").strip())
    missing_parent_refs: list[str] = []

    for row in rows:
        row_id = row.get("id", "")
        for parent_id in split_semicolon(row.get("parent_ids", "")):
            if parent_id not in competition_ids:
                missing_parent_refs.append(f"{row_id}->{parent_id}")

    other_status = sum(count for status, count in statuses.items() if status not in {"draft", "active", "needs-review"})

    return ClassSummary(
        file=path.name,
        requirements=len(rows),
        unique_ids=len(set(ids)),
        duplicate_ids="; ".join(duplicate_values(ids)),
        missing_parent_refs="; ".join(missing_parent_refs),
        draft=statuses["draft"],
        active=statuses["active"],
        needs_review=statuses["needs-review"],
        other_status=other_status,
        tbd_thresholds=sum(1 for row in rows if row.get("threshold", "").strip().upper() == "TBD"),
        tbd_objectives=sum(1 for row in rows if row.get("objective", "").strip().upper() == "TBD"),
        categories=top_counts(categories),
        subsystems=top_counts(subsystems),
    )


def markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def write_markdown(
    path: Path,
    competition_count: int,
    summaries: list[ClassSummary],
    status_counts: Counter[str],
    verification_counts: Counter[str],
    all_duplicate_ids: list[str],
    missing_parent_refs: list[str],
) -> None:
    total = sum(summary.requirements for summary in summaries)
    tbd_objectives = sum(summary.tbd_objectives for summary in summaries)
    tbd_thresholds = sum(summary.tbd_thresholds for summary in summaries)

    class_rows = [
        [
            summary.file,
            str(summary.requirements),
            str(summary.draft),
            str(summary.active),
            str(summary.needs_review),
            str(summary.tbd_thresholds),
            str(summary.tbd_objectives),
            "yes" if summary.duplicate_ids else "no",
            "yes" if summary.missing_parent_refs else "no",
        ]
        for summary in summaries
    ]
    status_rows = [[status or "blank", str(count)] for status, count in sorted(status_counts.items())]
    verification_rows = [[method, str(count)] for method, count in verification_counts.most_common()]

    content = [
        "# Requirements Rollup",
        "",
        "Generated from `docs/competition_requirements.csv` and `docs/design_requirements/*.csv`.",
        "",
        "## Totals",
        "",
        f"- Competition requirements: {competition_count}",
        f"- Derived design requirements: {total}",
        f"- Design requirement classes: {len(summaries)}",
        f"- Derived requirements with `TBD` thresholds: {tbd_thresholds}",
        f"- Derived requirements with `TBD` objectives: {tbd_objectives}",
        f"- Duplicate derived IDs: {len(all_duplicate_ids)}",
        f"- Missing parent references: {len(missing_parent_refs)}",
        "",
        "## Requirement Classes",
        "",
        markdown_table(
            ["file", "requirements", "draft", "active", "needs-review", "TBD threshold", "TBD objective", "duplicates", "missing parents"],
            class_rows,
        ),
        "",
        "## Status Counts",
        "",
        markdown_table(["status", "count"], status_rows),
        "",
        "## Verification Method Counts",
        "",
        markdown_table(["method", "count"], verification_rows),
        "",
    ]

    if all_duplicate_ids:
        content.extend(["## Duplicate Derived IDs", "", "- " + "\n- ".join(all_duplicate_ids), ""])
    if missing_parent_refs:
        content.extend(["## Missing Parent References", "", "- " + "\n- ".join(missing_parent_refs), ""])

    path.write_text("\n".join(content), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--competition", type=Path, default=Path("docs/competition_requirements.csv"))
    parser.add_argument("--design-dir", type=Path, default=Path("docs/design_requirements"))
    parser.add_argument("--csv-out", type=Path, default=Path("docs/design_requirements/rollup_summary.csv"))
    parser.add_argument("--md-out", type=Path, default=Path("docs/design_requirements/rollup_summary.md"))
    args = parser.parse_args()

    competition_rows = read_csv(args.competition)
    competition_ids = {row["id"] for row in competition_rows}
    output_paths = [args.csv_out, args.md_out]
    source_files = design_csv_files(args.design_dir, output_paths)

    summaries: list[ClassSummary] = []
    all_ids: list[str] = []
    all_missing_refs: list[str] = []
    status_counts: Counter[str] = Counter()
    verification_counts: Counter[str] = Counter()

    for path in source_files:
        rows = read_csv(path)
        if rows:
            missing_fields = SOURCE_FIELDS - set(rows[0].keys())
            if missing_fields:
                raise SystemExit(f"{path} is missing fields: {sorted(missing_fields)}")

        summary = summarize_class(path, rows, competition_ids)
        summaries.append(summary)
        all_ids.extend(row.get("id", "") for row in rows)
        all_missing_refs.extend(split_semicolon(summary.missing_parent_refs))
        status_counts.update(row.get("status", "").strip().lower() for row in rows)
        for row in rows:
            verification_counts.update(split_semicolon(row.get("verification_method", "")))

    all_duplicate_ids = duplicate_values(all_ids)
    args.csv_out.parent.mkdir(parents=True, exist_ok=True)
    write_csv(args.csv_out, summaries)
    write_markdown(
        args.md_out,
        competition_count=len(competition_rows),
        summaries=summaries,
        status_counts=status_counts,
        verification_counts=verification_counts,
        all_duplicate_ids=all_duplicate_ids,
        missing_parent_refs=all_missing_refs,
    )

    if all_duplicate_ids or all_missing_refs:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
