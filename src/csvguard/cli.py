"""CLI entrypoint for CsvGuard."""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path

from .validator import validate_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="csvguard",
        description="Validate CSV/TSV headers, ragged rows, and required columns.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    check_p = sub.add_parser("check", help="Validate a CSV or TSV file.")
    check_p.add_argument("path", help="Path to CSV/TSV file.")
    check_p.add_argument("--delimiter", default=",", help="Field delimiter (default: ',').")
    check_p.add_argument("--required", default="", help="Comma-separated required column names.")
    check_p.add_argument("--format", choices=("text", "json"), default="text", help="Output format.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    req_cols = tuple(c.strip() for c in args.required.split(",") if c.strip())
    delim = "\t" if args.delimiter == "\\t" else args.delimiter
    report = validate_csv(Path(args.path).resolve(), delimiter=delim, required_columns=req_cols)

    if args.format == "json":
        payload = {
            "path": report.path,
            "headers": report.headers,
            "rows_count": report.rows_count,
            "findings": [asdict(f) for f in report.findings],
            "passed": report.passed,
        }
        print(json.dumps(payload, indent=2))
    else:
        print(f"CSV: {report.path} ({len(report.headers)} cols, {report.rows_count} data rows)")
        for f in report.findings:
            print(f"[{f.severity.upper()}] {f.rule_id} (row {f.row}): {f.message}")
        print(f"Result: {'PASS' if report.passed else 'FAIL'}")

    return 0 if report.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
