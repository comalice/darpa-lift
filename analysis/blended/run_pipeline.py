"""Run the blended VTOL low-fidelity pipeline."""

from __future__ import annotations

import argparse
from pathlib import Path

from analysis.blended.generate_candidates import generate_candidates
from analysis.common.io import load_json, write_csv, write_json
from analysis.common.reports import markdown_report
from analysis.common.sweep import evaluate_candidate, public_rows, rank_results


ROOT = Path(__file__).resolve().parent


def run(case_path: Path, run_id: str) -> Path:
    case = load_json(case_path)
    out_dir = ROOT / "runs" / run_id
    candidates = generate_candidates(case)
    results = [evaluate_candidate(case, candidate) for candidate in candidates]
    best = rank_results(results)[:5]
    write_json(out_dir / "resolved_case.json", case)
    write_csv(out_dir / "candidates.csv", candidates)
    write_csv(out_dir / "results.csv", public_rows(results))
    write_csv(out_dir / "best_cases.csv", public_rows(best))
    (out_dir / "report.md").write_text(markdown_report(case, run_id, public_rows(results), public_rows(best)), encoding="utf-8")
    return out_dir


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", type=Path, default=ROOT / "cases" / "baseline.json")
    parser.add_argument("--run-id", default="smoke")
    args = parser.parse_args()
    out_dir = run(args.case, args.run_id)
    print(f"wrote {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
