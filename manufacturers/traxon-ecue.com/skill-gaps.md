# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

| 1 | 09_etim | catalog_skills.etim_local | group propagation does not assign luminaire classes to lighting control hardware | e:cue lighting control group propagated EC001744 Downlight/spot/floodlight onto 93 lighting controllers/nodes/extenders (group tier 0/5 right, EC001744 1/5 right) | https://na.traxon-ecue.com/products/lighting-control-engine-3-fx-ul/ | marked group and EC001744 untrusted. Pack: do not propagate luminaire classes onto control-category groups |
