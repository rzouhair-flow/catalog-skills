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

Lead agent, split mode (D9), 2026-12-11 22:32-22:56 UTC (about 25 min). Rung 3: playwright_proxy visible browser, 1-2 tabs, >= 5 s between loads; plain HTTP for robots/sitemaps only.

| Stage | check.md |
|---|---|
| 01_scope | pass |
| 02_discover | pass 89 urls (gap scope = REF product_url list; discovery 90 urls, 85/89 REF matched; 2 category listings flagged) |
| 03_survey | pass flagged: sku not published (series = product line code in h1; 39 sampled pages) |
| 04_playbook | pass |
| 05_check_12 | pass flagged: sku series; round 2; 12/12 pages |
| 06_run | pass 84/84 (5 REF URLs unreadable: 3 x 404, 1 x timeout, 1 x moved-site stub) |

- REF rows: 89 (all unresolved, no spec sheet + no description). Output: `06_run/output/gap-results.csv` (89 lines).
- Outcomes: found 82, page_only 2 (the /en/products/cleaners and /lubricants category listings), not_found 5, unavailable 0.
- Fields filled: spec sheet 67, description 82, install guide 43, certificate 17, image 82.
- Spec sheets are mostly HTML "technical-data-sheet" landing pages (a few direct PDFs); links only, nothing downloaded.
- not_found: 3 x 404 (WX lubricant en + it, Type FD contact cleaner), 1 x timeout 3x at 60 s (it Type SPW), 1 x francais.polywater.com stub "site has moved".
- Blocks: 0 on all 5 proxies. Live requests in replay: 0.

| Range | Lines | Rows | Outcomes |
|---|---|---|---|
| lead | 0-60 (fixed proxy) | 61 | found 58, not_found 1, page_only 2 |
| split-2 | 61-67 (fixed proxy) | 7 | found 6, not_found 1 |
| split-3 | 68-74 (fixed proxy) | 7 | found 6, not_found 1 |
| split-4 | 75-81 (fixed proxy) | 7 | found 6, not_found 1 |
| split-5 | 82-88 (fixed proxy) | 7 | found 6, not_found 1 |

Top 3 gaps (full list in skill-gaps.md):
1. P1: survey's `/en/` product marker classes `/it/product/` pages as listings (needed 10 extra /en/ pages for sample >= 25).
2. P4: html-only `label` filter matches the whole `<p>` group, so the label does not filter links; routes use href / link text.
3. P7: run_chunks.sh cannot take a gap URL list; ran its engine command directly.

## sample gap2 run (fixed proxy)

Lead agent, split mode (D9), 2026-12-12 17:20-17:45 UTC (about 25 min). Rung 3: playwright_proxy visible browser, 1 tab, >= 10 s between loads. Stopped by the coordinator (D10) after proxies 5 then 4 stopped answering (goto timeouts at 60 s, no 403/429/captcha).

| Stage | Result |
|---|---|
| 01-05 | reused from the first gap run (playbook unchanged, no new routes, so no 12-page re-prove) |
| 02_discover | `gap2-ref-urls.txt`: 57 URLs (68 unique REF URLs minus 11 captured in the first run; 0 in cache) |
| 06_run | 51/57 loaded (47 x 200, 2 x 404, 6 timeouts); lines 40-45 never loaded (D10 stop); results built from captured res JSON, 0 extra page loads |

- REF rows: 89 (no_spec_sheet 85, no_description 4). Output: `06_run/output/gap2-results.csv` (89 lines + header, last column `gap`), `06_run/output/gap2-summary.json`.
- Outcomes: found 0, page_only 75, not_found 14, unavailable 0.
- Filled per gap: no_spec_sheet 0/85 spec sheets; no_description 0/4 descriptions. Other fields (carried from first-run product pages): description 32, install guide 2, image 57, certificate 0.
- Why nothing was filled: 57 of 68 REF URLs are not product pages (knowledge-hub articles en/it, about/legal/policy pages, request forms, search, product-apps, calculators, a category listing). The 11 reused product pages had no spec sheet in the first run either (32 rows).
- not_found 14: 6 rows on lines 40-45 not loaded (fixed proxy+5 not answering, D10 stop); 6 rows timed out at 60 s (lines 31, 33 on fixed proxy, retried once; 35, 37, 38, 39 on fixed proxy); 2 rows HTTP 404 (lines 17, 20).
- Blocks: 0 x 403/429/captcha; host stopped answering /it/knowledge-hub pages on proxies 3 (2 URLs), 4 and 5.

| Range | Lines | Loaded | Result |
|---|---|---|---|
| split-1 (fixed proxy) | 0-11, then 46-51 | 18 | 18 x 200 |
| split-2 (fixed proxy) | 12-22, then 52-56 | 16 | 14 x 200, 2 x 404 |
| lead (fixed proxy) | 23-33 | 11 | 9 x 200, 2 timeouts |
| split-4 (fixed proxy) | 34-45 | 6 | 2 x 200, 4 timeouts, stopped; 40-45 not loaded |
| split-5 (fixed proxy) | 46-56 | 3 | 3 timeouts, stopped (46-51 later done by split-1, 52-56 by split-2) |

Top 3 gaps:
1. sample gap2 REF for this host is mostly non-product site pages (articles, forms, policies); they should be `not_a_product` upstream, not spec-sheet gaps.
2. /it/knowledge-hub pages time out at 60 s on several proxies (same as the first run's /it/ Type SPW timeout); D10 stop left 12 rows unread.
3. No engine replay route for non-product pages; outcomes were derived from capture JSON (h1/meta/res links), not `site_playbook check`.
