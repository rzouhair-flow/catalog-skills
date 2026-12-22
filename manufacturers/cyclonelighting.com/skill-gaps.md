# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

| gap | fix | where |
|---|---|---|
| Downloads in server HTML have data-file only (JS copies to href): a href-only extractor sees 0 docs | capture.js reads a.file-download[data-file] | 06_run/output/lighting-capture/capture.js |
| meta/og description is French on English pages | description = first intro <p>, never meta | 04 playbook |
| Elencia h1 puts the code before the dash ("CC11P1A - PENDANT") | replay takes the code before " - " when the tail is a mount word | build-results.py |
| browser-capture (G6): no --html-dir; capture kept as res-*.json records, not engine cache | logged | _tools/browser-capture.md |
