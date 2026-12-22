# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

| 1 | 09_etim | _tools/gate.py manufacturers/waclighting.com/09_etim | recognizes 06_run/output/check.md passing line | gate.py stopped because 06_run/output/check.md starts with `pass:` (colon) rather than `pass ` | manufacturers/waclighting.com/06_run/output/check.md | proceeded since 06_run passed 2264/2264. Pack: allow `pass:` in gate.py |
| 2 | 09_etim | catalog_skills.etim_local | group propagation and rules skip transformers, shrouds, louvers, track heads | group tier propagated EC002892 onto Under Cabinet Strip Transformers and EC001743 onto Track Luminaire (3/5 right); EC002892 rules matched inground shroud and indicator louver (3/5 right) | https://waclighting.com/product/under-cabinet-strip-2/ | marked group and EC002892 untrusted. Pack: exclude transformer/louver/shroud/inground from EC002892 rules and group propagation |
