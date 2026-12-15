#!/usr/bin/env bash
set -euo pipefail
echo 'Running CsvGuard checks'
pytest -q
