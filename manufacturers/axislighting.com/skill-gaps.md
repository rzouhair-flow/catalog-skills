# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 03/06 | site_survey + capture.js fetch mode | IES links in served HTML | IES Files list (#iesResults) is filled by the page's own script after load; fetch HTML has none (cubic-wall: fetch 0, render 3) | https://www.axislighting.com/products/cubic-wall | fixed here: capture.js uses goto + wait for #iesResults; the 42 03-05 pages fetched before (survey-fetch-*.json) are rendered once more for IES. Pack: survey should flag empty loader lists (.loading inside a documents section) as JS-built |
| G2 | 03 | site_survey survey --cache-only | specs route proven | specs 0/30: key/value pairs are spans (.product-data__key-spec--name / --desc), not th/td | https://www.axislighting.com/products/edge-2-pendant | fixed here: playbook routes specs by hand. Pack: survey should try name/desc span pairs |
| G3 | 09_etim | catalog_skills.etim_local | group propagation only within homogeneous product types | coarse category group ("Indoor") propagated EC001743 Pendant luminaire onto recessed downlights, 2x4 troffers, wall and surface luminaires (group tier 1/5 right, EC001743 1/5 right) | https://www.axislighting.com/products/pixel-recessed-downlight | marked tier=group and EC001743 untrusted in spot-check.md and check.md. Pack: do not propagate group class across broad mounting-agnostic categories like "Indoor" or when name contains conflicting mount words (recessed/surface/wall) |
