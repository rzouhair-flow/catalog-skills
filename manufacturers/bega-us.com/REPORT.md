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

## lighting run (fixed proxy, lead) 2026-12-13

- Stages: 01 pass (bot tier open) · 02 pass 1,731 article URLs · 03 pass · 04 pass · 05 pass 12/12 · 06 pass 1,731/1,731 replayed from cache.
- Products: **1,731 articles, all new** (REF: 0 gap rows), on 528 family pages (512 live) from 45 category/collection pages.
  - By area: Exterior 1,438 · Interior luminaires 169 · Furniture 118 · Controls 6.
  - Top types: Exterior > Wall 245, In grade 163, Bollard 142, Floodlight 140, Pole top 123.
- Models: 1,731 rows in models.csv (article no + W, lm, A/B/C inches from the article table).
- Fields found (of 1,731): sku 1,731 · name 1,731 · description 1,731 · image 1,731 · spec sheet 1,686 · install 1,589 · IES/photometric 1,390 · certificate (EPD) 31 · submittal 1,684 · Revit 1,117 (evidence column).
- Outcomes: found 1,706 · page_only 25 (accessories with no document rows, e.g. glare shields 71118/71121, interior accessories 630007) · unavailable 0 · not_found 0.
- Sitemap vs listing: sitemap.xml is an xml-sitemaps.com export capped at 500 URLs (1 article page); listings added 120 families and 1,730 articles. 16 listed families and 58 related-product families return 404 (discontinued).
- Document types: Spec sheet PDF, IES (.zip/.ies), Photometric summary PDF, Submittal drawing (DXF + PDF), Revit .rfa, Installation instructions PDF, EPD PDF; all on bega-cencloud.s3.us-east-2.amazonaws.com, recorded, never downloaded. Not published: catalog/brochure, manual, SDS, lifecycle, ETIM.
- Fleet: lead p3 760 pages (0-649, 721-757, 831-865, 1240-1269, 12 check) · split-4 p4 470 (650-720, 866-1298) · split-2 p2 501 (758-830, 1299-1730). Same-origin fetch, gap 2,000 ms, tabs 2 -> 6. Capture 07:09-07:40 UTC (about 31 min); discovery 978 fetches.
- Blocks: 0 (no 401/403/429, no challenge). dupcheck: GATE PASS (1,731 URL keys, repeated 0, shared 0).
- Top 3 gaps: (1) sitemap capped at 500 (skill-gaps 2); (2) survey auto routes miss sku/image/specs on this template (skill-gaps 1); (3) a bare `/captcha/` block test false-positives on `recaptchaPublicKey` (skill-gaps 3).
