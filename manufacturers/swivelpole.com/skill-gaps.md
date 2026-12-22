# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

- 2026-12-12 gap2 (fixed proxy): spec-sheet PDFs only exist in a React Aria "Downloads" popover after a click; engine CSS routes cannot see them. Used a browser capture script (06_run/output/gap2-capture/capture.js) that clicks each Downloads button.
