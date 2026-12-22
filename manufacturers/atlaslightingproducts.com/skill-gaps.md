# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09 | catalog_skills.etim_local | group tier excludes accessories and mismatched fixture types | group tier propagated EC002892 to replacement lenses/shields (`WM Frosted Lens without Gasket`, `WLM Full Cut-Off Steel Shield`) and EC001744 to `6' Commercial Linear` (2/5 wrong in group) | https://www.atlaslightingproducts.com/ | marked group untrusted; Pack: exclude lens/shield/fitter tokens from luminaire rules and group propagation |
