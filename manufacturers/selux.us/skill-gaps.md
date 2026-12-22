# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting 2026-12-13 (fixed proxy)
- sitemap.txt lines read `https:/usa/en/products/vaz` (host missing). Fix here: prefix https://www.selux.us. Pack: discovery should
  repair scheme-only URLs in text sitemaps.
- Install / IES / sell sheet / Revit are listed by file name in the download grid (`data-grid-data` slots) but have no URL: the
  site serves them only as a POST zip (`/downloadZip`). Fix here: record the stated file path in `docs` with `zip:` prefix, URL
  fields empty (not composed). Pack: a "zip-only documents" outcome for links-only runs.
- Stage 09 (`catalog_skills.etim_local`): broad `exterior` group propagated `EC000301 Luminaire bollard` (from 2 bollard rule hits) to all 21 other exterior products including poles, solar panels, and street/area luminaires (5/5 wrong in group and EC000301). Marked `group` and `EC000301` untrusted; Pack: do not propagate a specific class across broad top-level categories (`exterior`, `interior`, `outdoor`, `indoor`).
