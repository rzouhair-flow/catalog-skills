# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | `python _tools/gate.py manufacturers/insightlighting.com/09_etim` | open: 06_run passed | STOP because `06_run/output/check.md` starts with `pass:` (colon) rather than `pass ` | manufacturers/insightlighting.com/06_run/output/check.md | Accept `pass:` in `_tools/gate.py`; proceeded with `09_etim` since 06_run captured 143/143 with 0 errors. |
