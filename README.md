# CsvGuard

Zero-dependency CSV/TSV schema, header, ragged-row, and required-column validator for CI/CD.

## Rules
- `CG001`: Checks non-empty CSV, non-blank headers, and no duplicate column names.
- `CG002`: Flags ragged rows (column count mismatch vs header) and UTF-8/quoting decode errors.
- `CG003`: Verifies required columns exist and contain non-empty values in every row.

## Quick Start

```bash
pip install -e .
csvguard check users.csv --required id,email --format text
csvguard check events.tsv --delimiter "\t" --format json
```
