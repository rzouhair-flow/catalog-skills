# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | `catalog_skills.etim_local` | `Flush Mount` ceiling luminaires classify as `EC002892` rather than inheriting `EC001744` from one downlight | `CYLINDER : DOWNLIGHT` hit `EC001744` and propagated across `Flush Mount` to 25 decorative surface/ceiling luminaires (1/5 `EC001744` OK) | `manufacturers/apparatusstudio.com/09_etim/output/spot-check.md` | Match category `Flush Mount` to `EC002892` in rules so a single `DOWNLIGHT` item cannot dominate the group |

## lighting 2026-12-13 (apparatusstudio.com)
- Issue: link-text install rule matched product NAMES ("TALISMAN : 5 INSTALLATION", "RAHVI : 3 INSTALLATION" = chandelier arrangements),
  so 'explore similar' product links and a tear sheet file named *_INSTALLATION.pdf counted as install guides (6 false positives in res-002).
- Fix here: capture.js skips /products|collections|pages/ links and never treats a "TEAR SHEET" link as install; res-000..002 re-classified.
- Pack fix proposed: _tools/browser-capture.md install rule = document links only (file extension or doc host), never a product page link,
  and "installation" alone is not a guide word on lighting sites (needs guide|instructions|manual).
