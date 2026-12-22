# 02_build - turn the snapshot into one interactive HTML page

One job: render `dashboard.html` (no server, no network, data embedded).

## Inputs
- Working: `../01_snapshot/output/*.csv`
- Reference: `_tools/coverage_dashboard.py` + `_tools/coverage_dashboard.html` (page template),
  tested by `uv run pytest -q tests/test_coverage_dashboard.py`.
- Previous snapshot folder for the trend (optional): `deliverables/coverage/` CSVs of the last run,
  copied into a folder named with their date.

## Process
1. `python3 -I _tools/coverage_dashboard.py <R>/01_snapshot/output <R>/02_build/output/dashboard.html [--previous <older_snapshot_dir>]`
2. Open it (`python3 -m http.server` in `output/`, or double-click). Click each tab once.

## Outputs
- `output/dashboard.html`

## Check
`check.md` `pass` when: the printed totals equal 01's totals; every tab renders with no console error;
example drill-down shows the same product total as `per-firm.csv`.
