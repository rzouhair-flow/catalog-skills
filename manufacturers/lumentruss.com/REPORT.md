# Report: <slug>

Filled from the stage outputs only; every number names the file it came from.

| Stage | check.md |
|---|---|
| 01-08 | paste `uv run python _tools/gate.py --status <M>` |

- **Hosts and brands:** from `01_scope/output/scope.md`.
- **Playbook check:** k/12 per field from `05_check_12/output/report.json`; value check from `values.md`.
- **Products found vs baseline:** replayed pages and matched variants from `06_run/output/`; baseline rows in `01_scope/output/rows.csv`.
- **Field coverage:** per field from `06_run/output/c###.json` reports.
- **Documents:** `07_links/output/summary.json` `documents_by_type`.
- **Findings:** `08_verify/output/quality.json`; untrusted rules from `spot-check.md`.
- **Blockers and gaps:** failed checks and [skill-gaps.md](skill-gaps.md) rows.
- **Next step:** one line.

There is no engine command yet that flattens the replay JSON into `products.csv` /
`documents.csv` / `families.csv`: hand over the chunk
JSONs, `.families.csv` and `.agent-tasks.jsonl` files instead of writing a converter.

## lighting run (fixed proxy)
- 01 pass (bot tier guarded: Cloudflare, no challenge) · 02 pass (279 URLs = products feed 224 + sitemap-only 55) · 03/04 pass (2026-12-10
  survey/playbook resumed; fetch of server HTML) · 05 pass (12/12) · 06 pass (279/279, 0 blocks, GATE PASS).
- Time: 16:31-16:58 UTC 2026-12-13 (~27 min, one browser, 2-4 tabs, 2-3 s gap).
- Products by category (feed): LED Profiles 58, Discontinued 54, Optics 26, Power Supplies 22, LED tape 8/10/12/14mm/5mm/120V 29, Flexible 9,
  Gypsum 9, Controllers 5, Luminaire 4, Sensors 4, Downlight 2, Accessories 2, Track 1; + 55 sitemap-only old paths.
- Outcomes: found 203, page_only 29, unavailable 47. Filled: sku 232, description 226, image 232, spec 200, install 164, IES 102, catalog 21, cert 14.
- Sitemap vs listing: sitemap 113, feed 224, overlap 58; sitemap misses optics, new tape types and the discontinued list; 55 sitemap URLs are
  old type paths (many now empty shells).
- Document types: Spec Sheet / Technical Sheet / Ordering Sheet (_OS/_TS) -> spec; Installation Sheet(s) (_IS) -> install; IES Files / Photometric
  Analysis -> ies; Fire Code Certification (gypsum) -> cert; Brochure / Technical Guide / Bulk Ordering List -> catalog; Revit -> other.
- Blocks: 0. Top gaps: (1) Update 2 URL key drops the query: dupcheck host rule added (skill-gaps G1); (2) photo is JS-built, taken from feed (G2);
  (3) power supplies, tape, optics publish no install sheet (stated absent, not a miss).
