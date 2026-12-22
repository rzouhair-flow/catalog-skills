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

## sample lane C, 2026-12-11

| Stage | Check |
|---|---|
| 01_scope | pass |
| 02_discover | fail: automated discovery returned zero; nested sitemap probes confirmed family pages with client-rendered catalog data, and headless Playwright MCP was denied |
| 03_survey | Gated |
| 04_playbook | Gated |
| 05_check_12 | Gated |
| 06_run | Gated |

- Rung 1 HTTP and 2 attempted. Discovery unmeasured URLs against 49 REF rows.
- 06 replay and per-field coverage (SKU, spec sheet, image) unmeasured unless listed below.

- 49 REF rows, including 31 example.com placeholders. The automated discovery returned zero detail URLs because the matched product families are below a third level of sitemap indexes.
- Manual sitemap probes located the US Telespar Round Sign Posts family and Omni Directional Anchors candidate. Neither inspected HTML response confirmed a REF part with its own sheet link. 18 REF unresolved rows still require exact part and document checks.
- New sheet links confirmed through replay: 0. REF rows pending full replay: 18. See [18 list](02_discover/output/sample-unresolved-ref.tsv).
- Block or gap: automated discovery returned zero; nested sitemap probes confirmed family pages with client-rendered catalog data, and headless Playwright MCP was denied. Elapsed 90 s. See [skill gaps](skill-gaps.md).
- Commit status: pending write access to the shared Git index.

## sample resume, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 | pass, carried forward | HTTP |
| 02 | fail: 0 in-scope standalone product URLs after sitemap and visible browser retries (sample-2, sample-3) | HTTP and visible Playwright MCP |
| 03–06 | Gated by 02 | — |

- Discovery recovered 11 family-page URLs and confirmed 6 dead legacy URLs. The HTTP retry listed 1,269 detail candidates with unconfirmed family scope. Source files are under [02 output](02_discover/output).
- REF comparison covers 49 rows, including 31 excluded placeholders. Of 18 unresolved rows, 8 had live named US family pages, and 2 document rows had catalog links. H12 is the one exact variant code confirmed in a technical row. Family image links were captured for H12 and the 3 tubing families. Product-specific sheet confirmations total 0 of 18. All 18 remain unresolved under the product-and-sheet criterion. [Row comparisons](02_discover/output/sample-ref-comparison.md)
- Stage 06 replay and SKU, sheet and image coverage are unmeasured. The stage 02 score is quality 2/5 and usefulness 3/5. The engine found detail paths but did not retain family provenance. The browser confirmed links, page type and exact H12 value. Live navigation was paced at 5 seconds with 1 tab. No bot screen stopped the visible browser.
- Top gaps: the sitemap cap truncates scope traversal, family tables are outside the detail-page gate, and publisher search yielded no product links for the tested terms. [Skill gaps](skill-gaps.md)
- Resume stage 02 when the in-scope detail URLs can be substantiated. The coordinator owns the commit.
- About 5 minutes elapsed between the HTTP retry summary and the stage 02 closeout. The browser evidence began before that interval.

## sample family-page decision rerun, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 | pass, carried forward | HTTP |
| 02 | pass 3 urls (family page inputs, 83 orderable rows) | HTTP then visible Playwright |
| 03 | pass flagged: family pages, 3/3 scoped URLs and 83 catalog rows | Cached browser HTML |
| 04 | pass flagged: family pages, 3 available check URLs | Cached browser HTML |
| 05 | pass flagged: family pages, 3/3 replayed, 12/12 sampled SKU values agree | Cached browser HTML |
| 06 | pass 3/3 (family pages, 83 listed children) | Offline replay |

- Discovery and replay cover three family URLs and 83 printed SKU rows. Of 18 unresolved REF rows, three have exact orderable matches on those families. H12 matched by SKU. The 4-inch locknut matched to 20DCKON and the 2½-inch × 5-inch Type 316 nipple matched to S62550CN00 by the publisher's orderable description and dimensions. The 31 placeholder REF rows remain outside scope. See [discovery comparison](02_discover/output/sample-ref-comparison.md) and [replayed parts](06_run/output/family-parts.tsv).
- Replay coverage is 3/3 for SKU, family image and specs, 2/3 for catalog links and 0/3 for direct sheets. All three matched REF rows have family imagery, and no child-specific image or direct sheet link was established. Each matched row has a disabled Master Spec button. The family's catalog links do not supply a dedicated linked sheet. See [coverage](06_run/output/field-coverage.json) and [value checks](05_check_12/output/values.md).
- All 18 REF rows remain open for sheets. Three now have exact product rows. Seven others have named family pages but no orderable SKU table. The other eight comprise five dead construction URLs, two catalog records, and one EU product family without a substantiated US match. See [prior row-level evidence and rerun matches](02_discover/output/sample-ref-comparison.md).
- The check used all three qualifying URLs and verified 12 individual SKU values against browser observations because the scope cannot supply 12 unseen pages. The full offline replay requested zero pages or files. The visible pass and replay took about 5 minutes with no browser blocks. See [capture log](06_run/output/capture.log).
- Main gaps were the sitemap traversal cap, the nipple grid defaulting to 15 of 71 rows, and survey and replay checks designed for larger page lists. See [skill gaps](skill-gaps.md). The coordinator owns the commit.

## sample gap run (fixed proxy)

Agent: Claude, 2026-12-11 20:31–22:10 (about 100 min; 82 min of it was browser capture at 5 s/page). Browser: `playwright_proxy` (CATALOG_PROXY_N=1), 1 tab, own context, closed at the end. Rows in REF: **5,820** (964 distinct atkore.com URLs, 14 example.com, 1 empty).

| Stage | check.md line |
|---|---|
| 02 | pass 964 urls (REF stated URLs, browser rung 3): 960 × 200, 3 × 500, 0 blocks; 18 redirect to category landings |
| 03 | pass carried (one family-page template; 7-page walk-through in 04) |
| 04 | pass: `gap3-www.atkore.com.json` adds description, install_guide, certificates, downloads spec_sheet routes; learn replay 7/7 |
| 05 | pass: 12/12 unseen REF pages replayed and matched; 3 pages value-checked live, all ok |
| 06 | pass 964/964 replayed offline; 915 family pages matched; description 900, certificates 16, spec_sheet 0, install_guide 0 |

**Outcomes** (`06_run/output/gap-results.csv`, 5,820 lines)

| outcome | rows | distinct URLs |
|---|---|---|
| found | 5,668 | 900 |
| page_only | 51 | 43 |
| not_found | 87 | 22 |
| not_a_product | 14 | 14 |

- not_found: 83 rows on 18 URLs that redirect to a category landing (`p6013`, `p3101`, `ls500` …), 3 × HTTP 500 (fr-eu tubing), 1 row with no URL.
- page_only: 28 rows on landing/info pages (fr-eu, en-ca, ESG, `/Products/Strut-and-Fittings/Unistrut` style), 23 rows on family pages that print no description.

**Per field filled (rows)**: spec sheet 0 · description 5,668 · install guide 0 · certificate 21 (16 pages: "Listings & Approvals" in Electrical Technical Data, OSHPD `OPM-0295-13` in Seismic Design Loads) · image 5,691 rows (`img#main-img-0`).

- Atkore family pages publish no spec sheets and no install guides: Downloads hold CAD (DXF/STP), 5 catalogs, 1 flyer; the row-level "Master Spec" button is disabled. Proven over all 915 family pages.
- Blocks: none. 2 stashed batches (20 pages) lost when a probe navigated the shared tab; recaptured.
- Collision: a Codex agent wrote ~30 `gap-*` files here (02–06, 20:32–21:32, e.g. `02_discover/output/gap-ref-urls.txt`, `04_playbook/output/gap-www.atkore.com.json`, `06_run/output/gap-captures/`). Not used, not changed. My files use `gap3-` (`gap3-product-urls.txt`, `gap3-capture.log`, `gap3-todo.txt`, `gap3-www.atkore.com.json`, `gap3-run.json`, `gap3-check*.md`); `gap-results.csv` was free and is mine.

**Top 3 gaps** ([skill gaps](skill-gaps.md) sample-G1..G5)
1. `run_chunks.sh` hard-codes product-urls / playbook / chunks paths: a second scope cannot run beside the first (sample-G1).
2. The page cache drops the redirect target; redirect-to-landing (removed product) is only visible in the capture log (sample-G2).
3. `--html-only` still fetches uncached URLs over plain HTTP; 3 dead URLs were re-requested (sample-G4).

## sample gap2 run (fixed proxy)

Agent: Claude (lead, fixed proxy), 2026-12-12 00:50–03:55 UTC (about 3 h; captures 01:05–03:47). Browser: `playwright_proxy`, own context, ≥5 s between loads. REF: **15,294 rows** (no_description 14,455, no_spec_sheet 839); 1,354 distinct atkore.com URLs + 967 url_note rows (no/placeholder URL). Files use `gap2-`; first-run `gap-`/`gap3-` files untouched. Not committed.

| Stage | check.md line |
|---|---|
| 02 | pass 1354 urls (967 url_note rows held out; pilot 30 pages, 0 blocks) |
| 03 | pass carried (17-page pilot, same family template) |
| 04 | pass: `gap2-www.atkore.com.json` = gap3 + German/French certificate labels + spec_sheet (cut sheet, no SDS) and install_guide on link text; learn replay 11/11 family pages |
| 05 | pass flagged: 12/12 replayed, 3 pages value-checked live, all ok |
| 06 | pass 1334/1334 cached pages replayed offline, 1305 family pages matched, 0 requests |

**Per split** (lines of `02_discover/output/gap2-ref-urls.txt`; rows = REF rows on those URLs)

| split | proxy | lines | pages | rows | found | page_only | not_found |
|---|---|---|---|---|---|---|---|
| lead | 1 | 0-270, 623-812, 1165-1353 (+4 recaptures) | 650 | 5,596 | 5,291 | 285 | 20 |
| s2 | 2 | 271-541 | 271 | 4,720 | 4,619 | 101 | 0 |
| s3 | 3 | 542-622 | 81 | 1,042 | 1,038 | 4 | 0 |
| s4 | 4 | 813-893 | 81 | 884 | 884 | 0 | 0 |
| s5 | 5 | 1084-1164 | 81 | 584 | 584 | 0 | 0 |
| s6 | 2 | 894-1083 | 190 | 1,501 | 1,477 | 0 | 24 |
| url_note | - | exact SKU in grids | - | 967 | 48 | 277 | 642 |
| **total** | | | 1,354 | **15,294** | **13,941** | **667** | **686** |

- not_a_product: 0. Blocks: 0 on all 5 proxies.
- By gap: no_description found 13,941 / page_only 4 / not_found 510; no_spec_sheet page_only 663 / not_found 176 / found 0.
- not_found: 642 url_note rows (SKU in none of the captured grids; site search returns no products), 17 URLs redirecting to a category landing (`p1003`, `/products/330625` …), 2 × 404 (security-products), 1 × 500 (`strut-fittings/P1000`).
- Recaptured on fixed proxy (batch 023): 549, 1096 (errors on s3/s5), 869 (no response on s4), 1125 `p4045` (false 404, sample-G2).

**Per field filled (rows)**: description 14,575 · image 14,575 · install guide 2,367 (114 pages) · certificate 87 rows (84 pages) · spec sheet 22 rows (7 pages: Unistrut/Mongoose cut sheets), none on a no_spec_sheet row.

**Top 3 gaps** ([skill gaps](skill-gaps.md))
1. Atkore publishes no spec sheet on the 367 pages behind no_spec_sheet rows: Downloads hold CAD, catalogs and brochures only (663 rows page_only).
2. 642 url_note rows cannot be resolved: no URL, and the site search (Sitecore Discover) returns no products even for live SKUs.
3. `site_playbook check` silently replays only 10 URLs without `--limit` (sample-G3); capture 404 test hit P4045 (sample-G2, fixed).
