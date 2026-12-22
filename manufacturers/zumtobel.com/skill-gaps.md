# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

| 1 | 09_etim | catalog_skills.etim_local | group propagation assigns EC001744 to spotlights and skips spare-part reflectors/diffusers; Emergency luminaire group distinguishes escape signs | group tier propagated EC002892 onto Spotlight (VIVO II, SUPERSYSTEM) and Louvre/optic/reflector spare parts (group 0/5 right, EC002892 3/5 right); Emergency luminaire group mixes safety luminaires (EC001957) with escape sign luminaires (EC001955) (model 3/5 right) | https://www.zumtobel.com/com-en/products/product_popup.html?60716343 | marked group, model, EC002892 untrusted. Pack: add rule matching "LED spotlight" -> EC001744 and "Escape sign luminaire" -> EC001955, and block group propagation on "spare parts"/"reflector"/"diffuser" |
