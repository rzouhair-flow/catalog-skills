# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13
- Title pattern varies ("BHR300 | Bartco Lighting", "IPR5S - Bartco Lighting", "IPR8MS _ Bartco Lighting"): sku cut on " | " / " - ",
  build-results.py strips "_ Bartco Lighting". Pack fix: site_playbook sku-from-title should strip the site name on any separator.
- Series archive titles carry " Archives" (Aleeta, Breach, Daryl, Mullion, Secret Menu): stripped in build-results.py.

## 09_etim (2026-12-13)
- `group` tier (2/5 right) and class `EC001744` (0/5 right) marked untrusted: false rule hit on `BFL117` (`EC001744`) propagated across the entire `legacy (not in /product/ listing)` category of T5/T8 linear fluorescent fixtures (`ELEMENT IEL5C`, `ESSENCE IPR8MS`, `BFL282`, `BFL257`). Fix: never group-propagate inside `legacy` categories.
