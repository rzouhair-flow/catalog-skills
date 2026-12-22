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

## sample stage 06 closeout, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 | pass | HTTP |
| 02 | pass 94 urls | HTTP |
| 03 | pass | HTTP |
| 04 | pass | HTTP / cached HTML |
| 05 | pass | HTTP / cached HTML |
| 06 | pass 67/94 | HTTP / cached HTML |

- Discovery listed 94 URLs and included all 8 saved REF URLs. The 2 stage 06 chunks covered all 94 unique inputs and had 0 unattempted pages. Resuming the runner verified both chunks in under 1 second. Original chunk files were written within 57 seconds of the chunk lists; the engine recorded 29 page and robots requests.
- Replay matched 67/94. Across all 94 URLs, SKU coverage was 67/94, spec sheet 57/94, and image 67/94. Among matched pages, corresponding coverage was 67/67, 57/67 and 67/67. The 12-page check returned 12/12 for SKU, name, image and specs, and 10/12 for spec sheets. SKU came from the displayed publisher value, the image from product markup and the sheets from labeled document rows. [Coverage](06_run/output/sample-coverage.json) · [Stage 05 values](05_check_12/output/values.md)
- The 27 unmatched URLs were all dead pages: 24 direct 404s, 2 redirects ending in 404, and 1 soft 404. There were no 401, 403 or 429 results in the replay. [Unmatched URLs](06_run/output/unmatched.tsv) · [Redirect and soft-404 evidence](06_run/output/redirect-evidence.txt)
- The replay matched 0/8 REF rows. It added 0/6 sheets for the unresolved rows. These six model or variant records have Canadian publication evidence, and every saved US URL returned HTTP 404. The other 2 retain their prior catalog verification. [REF review](06_run/output/sample-ref-review.md)
- Stage 06 score: quality 4/5 and usefulness 5/5. The chunk runner resumed successfully and preserved all inputs. Top gaps are stale/non-US discovery URLs, incomplete redirect and soft-404 classification, and document classification by publisher label. [Skill gaps](skill-gaps.md)
- Stage 06 complete. The coordinator owns the commit.

## sample gap run (fixed proxy)

Lead on fixed proxy; 06 capture split by index range over proxies 3/1/2/4/5 (rules D9). REF = `runs/firm-sample-gaps/by-host/brkelectronics.com.json`: 49 rows (all `unresolved`, no spec sheet + no description + no install guide), 46 unique URLs.

| Stage | gap-check.md | Rung |
|---|---|---|
| 01 | pass (same US origin, robots unchanged, no Crawl-delay) | HTTP (robots) |
| 02 | pass 46 urls, flagged Canada-only: 0/46 in US sitemap, 43/46 stated in the en-ca sitemap | HTTP (sitemaps) + browser |
| 03 | pass (recipe re-checked --cache-only on 6 en-ca pages; description found in div.product-custom-description) | browser fixed proxy |
| 04 | pass (gap playbook: + description, + hidden English sheet rows, + Installation and Reference Manual) | cache |
| 05 | pass round 2: 12/12 unseen, description 12/12, spec sheet 11/12 (= published), values 20/20 ok | cache |
| 06 | pass 41/46 replayed, 0 live requests, 0 unmatched | browser x5 + cache |

- **Key finding:** every REF row is a Canada-only product. Its US URL is dead (404 or redirect home). The site's own en-ca sitemap states the same handle under `/en-ca/products/` and those pages are live (description starts "Available in Canada Only"). Map: `02_discover/output/gap-ref-map.tsv`.
- **Outcomes (49 rows, `06_run/output/gap-results.csv`):** found 44 · unavailable 2 · not_found 3 · page_only 0.
- **Filled per field:** spec sheet 29 · description 44 · install guide 2 · certificate 0 · image 44. The 15 found rows without a sheet publish none (only user manual / SDS / audio files; checked per page). User manuals (32 pages) are not counted as install guides.
- **Per split (records / ok / 404 / soft 404 / redirect home / blocks):** lead 0-9: 10/10/0/0/0/0 · split-2 10-18: 9/6/1/1/1/0 · split-3 19-27: 9/6/1/1/1/0 · split-4 28-36: 9/8/0/0/1/0 · split-5 37-45: 9/8/0/0/1/0 · lead recheck of 6 flagged lines on fixed proxy: 3 live (the 3 en-ca "redirect home" were live again), 1 404, 2 soft 404.
- **not_found (3):** REC5 (fe5gr), 1046791 (hardwire smoke/CO voice), PRO5: US URL 404 and handle in neither sitemap. **unavailable (2):** 1047857 (fe1a10gr195a marine) and PRC710VA-6 (pc1210va): en-ca 200 with SKU but h1 "Page not found".
- **Time:** about 35 min (01 start to merge; capture 22:49-23:09 UTC). **Blocks:** 0 on all 5 proxies.
- **Top 3 gaps:** sample-6 discovery strips the /en-ca/ locale prefix (lists dead US URLs) · sample-9 the same en-ca page redirected home on 3 proxies but was live on fixed proxy (old capture.js cached the home HTML; fixed) · sample-7 raw hrefs keep backslashes (normalised in results). Full list: [skill-gaps.md](skill-gaps.md).

## sample gap2 run (fixed proxy)

| Stage | Check |
|---|---|
| 01-05 | pass, reused from the first gap run (spec sheet route unchanged) |
| 06 | 12/12 REF rows in [gap2-results.csv](06_run/output/gap2-results.csv), [summary](06_run/output/gap2-summary.json) |

- Scope: 12 rows, all `gap = no_spec_sheet`, 11 US product pages (HOME2 and HOME2PRO share one). None were in the first-run capture.
- Outcomes: found 1, page_only 11, not_found 0. All 11 pages live (200).
- Filled: spec sheet 1 (1048354, SM110LEDA-AC sheet), install guide 1 (ADN-12 "Installation of Adapter Plug"), image 11.
- page_only: Resources list only user manuals and SDS PDFs; the href-only check (hidden language rows included) found no specification sheet. HOME2 is not on its page (page SKU = HOME2PRO).
- 30 browser loads (3 passes: Shopify re-navigates to `?variant=` mid-read, then a href-only re-check), 0 blocks, about 12 min.
- Top gaps: (1) capture must wait for the `?variant=` re-navigation; (2) text-filtered link lists drop hidden language rows; (3) user manuals are not counted as install guides.
