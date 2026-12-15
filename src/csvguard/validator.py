"""Core CSV/TSV header, ragged-row, and required-column validator."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str
    row: int
    message: str


@dataclass
class Report:
    path: str
    headers: list[str] = field(default_factory=list)
    rows_count: int = 0
    findings: list[Finding] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not any(f.severity == "error" for f in self.findings)


def validate_csv(
    path: Path,
    delimiter: str = ",",
    required_columns: tuple[str, ...] = (),
) -> Report:
    if not path.is_file():
        return Report(
            path=str(path),
            findings=[Finding("CG000", "error", 0, f"CSV file not found: {path}")],
        )

    findings: list[Finding] = []
    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.reader(handle, delimiter=delimiter)
            rows = list(reader)
    except (UnicodeDecodeError, csv.Error) as exc:
        return Report(
            path=str(path),
            findings=[Finding("CG002", "error", 0, f"CSV decode/parse error: {exc}")],
        )

    if not rows:
        return Report(
            path=str(path),
            findings=[Finding("CG001", "error", 1, "CSV file is empty.")],
        )

    headers = [h.strip() for h in rows[0]]
    seen: set[str] = set()
    for idx, col in enumerate(headers):
        if not col:
            findings.append(Finding("CG001", "error", 1, f"Blank column header at index {idx}."))
        elif col in seen:
            findings.append(Finding("CG001", "error", 1, f"Duplicate column header '{col}'."))
        seen.add(col)

    for req in required_columns:
        if req not in seen:
            findings.append(Finding("CG003", "error", 1, f"Missing required column '{req}'."))

    req_indices = [(req, headers.index(req)) for req in required_columns if req in headers]
    expected_len = len(headers)

    for row_num, row in enumerate(rows[1:], start=2):
        if len(row) != expected_len:
            findings.append(
                Finding(
                    "CG002",
                    "error",
                    row_num,
                    f"Ragged row: expected {expected_len} columns, got {len(row)}.",
                )
            )
            continue
        for req_name, col_idx in req_indices:
            if not row[col_idx].strip():
                findings.append(
                    Finding("CG003", "error", row_num, f"Empty value in required column '{req_name}'.")
                )

    return Report(path=str(path), headers=headers, rows_count=max(0, len(rows) - 1), findings=findings)
