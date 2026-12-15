from pathlib import Path

from csvguard.validator import validate_csv


def test_valid_csv_with_required_columns(tmp_path: Path) -> None:
    csv_file = tmp_path / "users.csv"
    csv_file.write_text("id,email,role\n1,a@example.com,admin\n2,b@example.com,user\n", encoding="utf-8")

    report = validate_csv(csv_file, required_columns=("id", "email"))
    assert report.passed
    assert report.headers == ["id", "email", "role"]
    assert report.rows_count == 2
    assert report.findings == []


def test_flags_duplicate_header_ragged_row_and_empty_required_cell(tmp_path: Path) -> None:
    csv_file = tmp_path / "bad.csv"
    csv_file.write_text("id,email,email\n1,,admin\n2,x@example.com\n", encoding="utf-8")

    report = validate_csv(csv_file, required_columns=("id", "email"))
    rule_ids = {f.rule_id for f in report.findings}
    assert not report.passed
    assert "CG001" in rule_ids
    assert "CG002" in rule_ids
    assert "CG003" in rule_ids
