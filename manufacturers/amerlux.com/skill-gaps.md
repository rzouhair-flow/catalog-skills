# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09 | catalog_skills.etim_local | group tier respects mounting type | group tier propagated `EC001743 Pendant luminaire` to recessed Slots & Dots, recessed Carisma linear, and surface-mount Finch cylinders (3/5 wrong in group) | https://amerlux.com/ | marked group untrusted; Pack: do not propagate Pendant class to items whose name states Recessed or Surface Mount |
