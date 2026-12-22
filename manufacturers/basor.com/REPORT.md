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

2026-12-11, 21:41-22:02 (about 21 min), playwright_proxy (CATALOG_PROXY_N=3), 1 tab, 5 s between loads. New workspace (no earlier basor.com run). Blocks: 0 (159/159 pages 200, 0 redirects).

| stage | check.md |
|---|---|
| 01_scope | pass |
| 02_discover | pass 159 urls (gap scope: REF stated URLs, browser rung 3, all 200, family pages) |
| 03_survey | pass flagged: sku family (hand CSS routes; survey classed pages "other") |
| 04_playbook | pass |
| 05_check_12 | pass flagged: sku family (name/sku/category/image/specs 12/12; values.md 12/12 ok) |
| 06_run | pass 159/159 |

- REF rows: 252 (159 unique URLs); all matched: SKU in references table 116, SKU = family/model code on page 136.
- Outcomes: found 65, page_only 187, unavailable 0, not_found 0, not_a_product 0.
- Filled per field: spec sheet 65, description 0, install guide 0, certificate 0 (image recorded 252/252).
- Not published on basor.com eCatalogue: prose description (meta empty 159/159), installation guides, certificates (Downloads labels seen: B## Detail drawing, Data sheet, FLYER, Catalogue, BIM Models). 76 page_only pages carry only a B## Detail drawing.
- Output: `06_run/output/gap-results.csv`.

Top 3 gaps (full list in skill-gaps.md):
1. G2: survey does not recognise plain server-HTML family pages (sample 0); hand CSS routes needed.
2. G3: document URLs hidden in `onclick` window.open; survey misses them, playbook reads them with `attr: onclick` + `extract`.
3. G5: no engine writer for gap-results.csv; row file assembled from chunk results.

Not updated: `_shared/known-sites.md` (brief limits writes to manufacturers/basor.com). Suggested row: www.basor.com | rung 3 browser ok, no block, robots/sitemap 404 | eCatalogue doc URLs in onclick.

## sample gap2 run (fixed proxy)

2026-12-12, 02:07-02:20 UTC (about 13 min; capture split over 5 proxies, ~8 min each). playwright_proxy, 1 tab per proxy, 5 s between loads. Blocks: 0.

| stage | gap2-check.md |
|---|---|
| 02_discover | pass 293 urls (292 REF stated URLs + /view/results/b1 found by site search for 3 url_note rows) |
| 03_survey | pass (reused gap-run playbook; no route changed) |
| 04_playbook | pass (reused) |
| 05_check_12 | pass (reused; no re-prove needed, no route added) |
| 06_run | pass 293/293 |

- REF rows: 3076 (no_spec_sheet 2960, no_description 116); 3 url_note rows ("B1 - Viti B1 GS") matched on /view/results/b1 (row Viti B1, GS, Reference 204356).
- Matched on page: SKU in references table 3016, SKU = family/model code 57, site search 3.
- Outcomes: found 38, page_only 3038, unavailable 0, not_found 0, not_a_product 0.
  - no_spec_sheet: found 38, page_only 2922 (Downloads has only B## Detail drawing / FLYER / BIM, no data sheet).
  - no_description: page_only 116 (eCatalogue publishes no prose description; meta empty 293/293).
- Filled per field (all rows): spec sheet 121 (38 new for no_spec_sheet rows), description 0, install guide 9 (Assembly instructions BASORFIL), certificate 0, image 3076.
- Per split (pages / REF rows / found): lead 51 / 64 / 31, s2 51 / 200 / 7, s3 51 / 1362 / 0, s4 51 / 900 / 0, s5 49 / 413 / 0, gap-run cache 40 / 137 / 0.
- Output: `06_run/output/gap2-results.csv` (built by `06_run/output/gap2-capture/build_results.py`).

Top 3 gaps:
1. G5 again: no engine writer for the gap results row file (build_results.py per host).
2. Data sheets exist for only 48/293 families; most publish a B## Detail drawing only (not counted as spec sheet).
3. G1: no sitemap; url_note rows need the site search box (Reference search) by hand.
