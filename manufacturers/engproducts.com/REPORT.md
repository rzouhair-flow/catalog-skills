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

## sample gap run (fixed proxy)

Lead on fixed proxy (stages 01-05, range 1, merge); split per D9 over 5 proxies. 2026-12-11, 22:43-23:05 UTC (about 22 min). Rung 3 only (playwright_proxy, visible, 5 s between loads); plain HTTP for robots.txt and sitemap.xml only.

| Stage | check.md |
|---|---|
| 01 scope | pass |
| 02 discover | pass 95 urls (30 REF category pages + 65 child product pages); family pages: 30 (4 list no products) |
| 03 survey | pass flagged: sku family_parts |
| 04 playbook | pass |
| 05 check 12 | pass flagged: sku family_parts (12/12 matched; values 12/12 ok) |
| 06 run | pass 65/65 (+ 30/30 category pages) |

**REF rows: 30** (all `unresolved`). Every REF URL is a category page, not a product page. Rows are filled from the product pages each category page links to.

| Outcome | Rows |
|---|---|
| found | 26 |
| page_only | 4 (empty category pages: Landscape LightPost, Landscape Receptacle Post, Landscape SplicePost, Temporary LED Lighting Accessories; no product page in sitemap.xml) |
| unavailable / not_found / not_a_product | 0 |

| Field filled | Rows |
|---|---|
| spec sheet | 26 (5 rows list more than one family data sheet) |
| description | 26 |
| install guide | 8 |
| certificate (document) | 1 (CordLights UL Compliance File); certification marks (cULus, ETL, RoHS...) are site pages, listed in evidence only |
| image | 26 |

Capture per split (pages / 200 / 404 / blocks): split 1 (lead, lines 0-18) 19/19/0/0; split 2 (19-37) 19/19/0/0; split 3 (38-56) 19/19/0/0; split 4 (57-75) 19/19/0/0; split 5 (76-94) 19/19/0/0. Lead stages 01-05 loaded 74 more pages. Blocks: 0, captchas: 0.
Replay vs capture cross-check: 0 data sheet mismatches over 65 product pages.

Files: `06_run/output/gap-results.csv`, `gap-categories.json`, `c*.json`, `gap-capture/` (capture.js, drain.sh, build_results.py, res files).

Top 3 gaps (full list in skill-gaps.md, E1-E4):
1. E1: all 30 REF rows point to category pages; catalog should re-point them to the 65 product nodes (one row per part number would be better: 1-12 part numbers per page).
2. E2: survey missed sku/image/breadcrumb routes on this Drupal site; hand routes needed.
3. E3: certification badges link to mark pages, not documents; only 1 certificate PDF on the site's product pages.

## sample gap2 run (fixed proxy)

Lead on fixed proxy, split over 5 proxies (D9). 2026-12-12, 17:14-17:23 UTC capture (about 10 min), merge without page loads.
Scope: rows missing ONE field (`gap`). Playbook and capture method reused from the gap run (routes unchanged, so no 05 re-proof).

| Stage | check.md |
|---|---|
| 01-05 | pass (gap run, reused) |
| 02 gap2 list | 101 REF URLs; 55 already captured in the gap run; 46 in `gap2-ref-urls.txt` |
| 06 run gap2 | 41/46 captured (lines 2-6 blocked, 403) |

**REF rows: 110** (no_spec_sheet 104, no_description 6; 1 url_note row).

| Outcome | Rows |
|---|---|
| found | 79 |
| page_only | 23 (15 category pages with no product data sheet of their own; 8 product rows with no Data Sheet link: Customizable Data Center Temp Lights, Grounding Jumper Kits for Data Centers, Temporary Power Block for Data Centers, AirGuard Floor Grommets x5) |
| not_found | 8 (7 rows on 5 uncaptured URLs, lines 2-6: Landscape LightPost x2, Landscape SplicePost x2, Duct Seal, Ground Bonding Jumper Kits, Power Equipment Whips; plus the url_note row Octi-Junction Box, site search not run) |

| Field | Rows |
|---|---|
| gap filled: spec sheet (of 104) | 76 |
| gap filled: description (of 6) | 3 (TL001, TL002, 15812; part numbers listed on page) |
| spec sheet / description / install / certificate / image (any row) | 79 / 90 / 11 / 2 / 90 |

Capture per split (pages / 200 / 404 / blocks): s1 (lead) 3/2/0/1; s2 9/9/0/0; s3 13/13/0/0; s4 13/13/0/0; s5 4/4/0/0.
Blocks: fixed proxy 403 at line 2 (3rd load, 10 s pace, 1 tab); fixed proxy 403 at line 3 (first load of its re-split). D10 stop; no retry, no proxy switch. Captchas: 0.

Files: `06_run/output/gap2-results.csv` (with `gap` column), `gap2-summary.json`, `gap2-capture/` (capture.js, drain.sh, build_results.py, res files).

Top 3 gaps:
1. 403 on landscape / duct-seal / jumper-kit / power-whip pages from 2 proxies: 5 URLs + the url_note search need a later retry after cool-down.
2. E1 (gap run) still holds: 28 REF rows point to category pages; only 3 of them link straight to captured product pages.
3. 8 product pages publish no Data Sheet (data-center line, AirGuard grommets): page_only, not a capture miss.
