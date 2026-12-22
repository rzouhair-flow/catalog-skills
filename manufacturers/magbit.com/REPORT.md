# Report: magbit.com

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

### Block 2026-12-11 22:48 UTC (in progress)
- 429 Too Many Requests on https://www.magbit.com/product/drill-bits/auger-bits/11-16-x-8-nailbomber-auger-bit-357dlx-series/ (fixed proxy, 1 tab, 5 s gap), 3rd page of range 0-17 just after the D9 5-proxy split started.
- Saved before the block: 69/156 REF pages (batches 1-7: 67; range batch: 1-1-4-x-8-nailbomber-auger-bit-357dlx-series, 11-16-x-7-7-8-single-spur-auger-bit-701-series). Range agents on proxies 1, 2, 4, 5: stopped, 0 pages.
- Action: all ranges stopped (D9), cool down 45 min to 23:33 UTC (rule 3.4), then resume alone, 1 browser, 1 tab. Remaining list: `02_discover/output/gap-remaining-urls.txt` (87 not cached).

### Result (finished 2026-12-12)
Times (UTC): 2026-12-11 22:00-22:48 (67 pages), block + 45 min cool-down to 23:33, resume 23:33 to about 00:30 (89 pages + 9 retries), alone, 1 tab, GAP 10 s; replay from cache DELAY=0. New workspace.

| stage | check.md |
|---|---|
| 01_scope | pass |
| 02_discover | pass 156 urls (gap scope: REF stated URLs, browser rung 3 fixed proxy; plain HTTP 406 Mod_Security) |
| 03_survey | pass flagged: sku series (hand CSS routes; site_survey check 156 pages: sku/name/category/description 156/156, image 155/156) |
| 04_playbook | pass |
| 05_check_12 | pass flagged: sku series (name/sku/category/description 12/12, image 11/12; values.md 12/12 ok) |
| 06_run | pass 156/156 |

- REF rows: 156 (156 unique URLs); all matched: page SKU = REF SKU 148, series page (REF `<n>-series`, page prints the series stub, codes in the ordering table) 8.
- Outcomes: found 156, page_only 0, unavailable 0, not_found 0, not_a_product 0.
- Filled per field: spec sheet 0, description 156, install guide 0, certificate 0 (image 155/156; 732 saw blades = placeholder "Awaiting product image").
- Not published on magbit.com: spec sheets, install guides, certificates (0 document links in the product block on 156 pages; only Ask a Question / Request a Quote buttons and a Prop65 warning).
- Blocks: 1 (429 at 22:48 under the 5-proxy split; 0 at 1 proxy before and after). Network errors (status 0, proxy): 9, all retried 200. Empty-body captures: 2, recaptured.
- Output: `06_run/output/gap-results.csv` (156 rows). Capture: `06_run/output/gap-capture/` (capture.js, drain.sh), log `06_run/output/gap-capture.log`.

Top 3 gaps (full list in skill-gaps.md):
1. G3: magbit.com rate-limits the site as a whole (429) once 5 proxies load it together; D9 splits are wrong for small WooCommerce hosts.
2. G2: proxy browser: new contexts lose the proxy, and domcontentloaded takes ~75 s; reading the response HTML takes ~4 s per page.
3. G4: survey does not recognise WooCommerce pages without JSON-LD; hand CSS routes needed.

Not updated: `_shared/known-sites.md` (writes limited to manufacturers/magbit.com). Suggested row: www.magbit.com | rung 1 406 Mod_Security; rung 3 browser ok at 1 proxy, 1 tab; 429 under 5 parallel proxies | WooCommerce, no documents.

## sample gap2 run (fixed proxy)

Finished 2026-12-12 alone on fixed proxy (1 browser, 1 tab, GAP 10 s) after the D9 split stopped on 429s (fixed proxy at 16:03, fixed proxy at 17:09).

| stage | check.md |
|---|---|
| 02_discover | pass 71 urls (89 unique REF URLs; 18 cached by the first gap run) |
| 04_playbook | reused from the first gap run (no route changes, no 05 re-proof) |
| 06_run | pass 88/89 urls (gap2-check.md) |

- REF rows: 1,093 (all `gap=no_spec_sheet`, 0 `url_note` rows); 89 unique URLs.
- Outcomes: found 0, page_only 1,089, unavailable 0, not_found 4, not_a_product 0.
- Filled per gap: no_spec_sheet 0/1,093. Per field: spec sheet 0, description 1,089, install guide 0, certificate 0, image 1,031.
- All 1,089 replayed rows: REF SKU printed on the page (ordering table). 0 PDF links on any of 88 pages: magbit.com publishes no spec sheets, install guides or certificates.
- not_found 4 = 1 URL (`hand-tools/pvc-hand-saws-800-series/`): 429 on fixed proxy, outside the proxy-1 solo range, not reloaded.
- Capture per source (pages loaded / 200): lead fixed proxy 14/14; split-1 15/15; split-2 6/6; split-3 16/11 (5 NETERR, retried; its `res-b002` dump for urls 31-32 was never imported, imported now with 0 loads); split-4 3/2 (429); split-5 2/1 (429); solo fixed proxy 21/21 (19:16-19:19 UTC, 0 blocks).
- Blocks: 2 (429 under parallel proxies 4 and 5); 0 at one proxy, confirming G3 (whole-site rate limit under splits).
- Output: `06_run/output/gap2-results.csv` (1,093 rows, `gap` column), `gap2-summary.json`, replay `gap2-caaa.json`, `gap2-caab.json`, capture `gap2-capture/solo/`.

Top 3 gaps:
1. G3 again: magbit.com 429s under parallel proxies; one proxy at 10 s pace ran 21 pages clean.
2. Split dumps can be left un-imported (split-3 `res-b002`); a merge should run `import_browser_pages.py --missing` over the REF list first.
3. G6: no engine writer for gap2-results.csv; joined replay results to REF by product_url by hand.
