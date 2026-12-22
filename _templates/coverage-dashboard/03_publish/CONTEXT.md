# 03_publish - file the dashboard and snapshot as deliverables

One job: make this run the latest entry in `deliverables/coverage/`, locally.

## Inputs
- Working: `../01_snapshot/output/*.csv`, `../01_snapshot/output/REPORT.md`, `../02_build/output/dashboard.html`
- Reference: `deliverables/AGENTS.md`

## Process
1. Copy with the snapshot date: `deliverables/coverage/<date>-dashboard.html`, `<date>-per-firm.csv`,
   `<date>-per-firm-manufacturer.csv`, `<date>-per-manufacturer.csv`, `<date>-not-in-catalog.csv`, `<date>-report.md`.
2. Add their rows at the top of `deliverables/coverage/CARD.md`; mark the previous dashboard row `superseded`.
3. `python3 -I deliverables/_tools/index.py` (must say 0 problems).
Skip the ingest log for a local export.

## Check
`check.md` `pass` when the index has 0 problems.
