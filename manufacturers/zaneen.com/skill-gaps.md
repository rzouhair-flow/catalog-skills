# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09 | _tools/gate.py manufacturers/zaneen.com/09_etim | exit 0 when 06_run check.md starts with `pass:` | exit 1 (`STOP: 06_run -> pass: 7778/7778...`) because `gate.py` checks `startswith("pass ")` without colon | manufacturers/zaneen.com/06_run/output/check.md | proceeded since 06_run passed; Pack: accept `pass:` and `pass(` in `_tools/gate.py` |
