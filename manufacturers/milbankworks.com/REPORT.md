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
| 02_discover | fail: 33 sitemap candidates; sampled family routes have no exact product pages; catalog search is JavaScript and headless Playwright MCP was denied |
| 03_survey | Gated |
| 04_playbook | Gated |
| 05_check_12 | Gated |
| 06_run | Gated |

- Rung 1 HTTP and 2 attempted. Discovery 0 URLs against 38 REF rows.
- 06 replay and per-field coverage (SKU, spec sheet, image) unmeasured unless listed below.

- 33 in-scope sitemap candidates across 38 REF rows. Samples led to family and application pages. Zero exact SKU detail URLs confirmed. URL, SKU, spec sheet and image comparison is incomplete.
- The CT cabinet page explicitly lists the four REF cabinet types as configurations. The common applications page describes traffic and outdoor lighting. Neither observation verifies a specific orderable SKU or sheet link.
- New sheet links confirmed through replay: 0. REF rows pending full replay: 26. See [26 list](02_discover/output/sample-unresolved-ref.tsv).
- Block or gap: 33 sitemap candidates; sampled family routes have no exact product pages; catalog search is JavaScript and headless Playwright MCP was denied. Elapsed 74 s. See [skill gaps](skill-gaps.md).
- Commit status: pending write access to the shared Git index.

## sample visible-browser resume, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 Scope | pass (existing) | 1 |
| 02 Discover | pass 56 urls | 1 then 2 |
| 03 Survey | pass | 2 capture, offline check |
| 04 Playbook | pass | Offline from rung 2 |
| 05 Check 12 | pass | Offline from rung 2 |
| 06 Run | pass 56/56 | Offline from rung 2 |

- Discovery found 56 scoped detail URLs from the rendered Product Finder against 38 REF rows. Two detail probes returned 200. The 49-item U588 search needed four Load More clicks. One U5880 result and one telephone or cable cabinet were outside scope. See [discovery comparison](02_discover/output/sample-ref-comparison.md).
- Survey found 30/30 SKU and image values and 28/30 direct sheet links. The 12 unseen pages returned 12/12 for SKU, description, application, specs, image and direct sheet links. The 12 value comparisons across three pages agreed with publisher HTML. See [survey check](03_survey/output/route-check.json) and [value check](05_check_12/output/values.md).
- Replay matched all 56 product pages to the playbook across two chunks, with zero network requests. SKU 56/56, image 56/56, direct sheet link 54/56, regional catalog 34/56. Two U6585 pages exposed a print control with no direct sheet URL. See [coverage](06_run/output/field-coverage.json).
- REF comparison matched 0/38 by published URL, exact SKU or normalized exact description. New REF SKU, sheet and image coverage is 0/38 for each field. Ten previously verified REF rows still have their baseline catalog evidence. The 54 replay sheet links belong to other variants in the scoped families. PDFs were left unopened. See [REF match ledger](06_run/output/ref-match.json).
- Browser access succeeded without a block. Capture used one tab at five-second intervals. The visible resume and replay took about 14 minutes, including 57 detail captures and the follow-up searches. The 56-page offline replay took about 2 seconds. See [capture log](06_run/output/capture.log). The coordinator owns the commit.

### Unresolved REF rows

0 recovered with an exact sheet link, 26 still unresolved. The finder and linked family pages establish what was visible during this links-only run. Catalog contents were outside that evidence.

| REF rows | Count | Evidence |
|---|---:|---|
| U4664-X and K5039 | 2 | The U4664-X search returned six suffixed models, each with a distinct printed code. K5039 and Penta Bolt Locking Kit returned zero, and the broader penta bolt term surfaced five other products. [U4664-X search](https://www.milbankworks.com/products?keyword=U4664-X) |
| Milbank-001 through Milbank-003 | 3 | The official finder returned zero for all three placeholder-style identifiers. No discovery result corroborated their REF URLs. |
| Municipal Power, Site Power, Motor Control and Outdoor Lighting | 4 | The finder returned zero for all four labels. The common applications page describes use cases and custom power distribution. [Common applications](https://www.milbankworks.com/products/enclosed-controls-commercial-meter-pedestals/common-applications) |
| Termination Cabinets, Combo Disconnect Cabinets and four CT cabinet descriptions | 6 | The publisher shows the cabinet types as options and links one CT cabinet portfolio. No exact orderable row or dedicated sheet was identified. The only finder result for the singular termination cabinet term was a telephone or cable product. [Cabinet family](https://www.milbankworks.com/products/metering/bussed-ct-cabinets-termination-cabinets-and-disc) |
| Traffic, lighting, EV charging and event identifiers | 11 | The exact-code searches returned zero. The publisher describes configurable applications and links capabilities literature, case studies and a flyer without dedicated links for the REF codes. [Common applications](https://www.milbankworks.com/products/enclosed-controls-commercial-meter-pedestals/common-applications), [EV charging](https://www.milbankworks.com/products/enclosed-controls-commercial-meter-pedestals/ev-charging) |

The 26 source rows are in the [unresolved REF ledger](02_discover/output/sample-unresolved-ref.tsv). Search results and publisher excerpts are in the [discovery output](02_discover/output/).

### Contract and command scorecard

| Stage and command | Quality / usefulness (1–5) | Observation |
|---|---|---|
| 01 Scope and origin check | 5 / 5 | Existing publisher and REF scope carried forward. |
| 02 Discover and scrape.py | 2 / 2 | HTTP sitemap listed families. The rendered finder and Load More exposed the detail pages. |
| 03 Site survey and browser import | 3 / 5 | Visible capture supplied the product HTML. Hand-written routes recovered SKU, image and sheet links. |
| 04 Playbook and learned replay | 4 / 5 | HTML replay worked after adding the missing navigation instructions. |
| 05 HTML-only check | 5 / 5 | 12/12 products matched and all 12 manual value comparisons agreed. |
| 06 run_chunks.sh | 5 / 5 | Resumable replay completed both chunks with zero requests and zero unmatched pages. |

Top gaps were the JavaScript-only finder and pager, the need to import rendered pages into the cache, and automatic survey missing SKU headings, gallery images and labeled sheet buttons. See [skill gaps](skill-gaps.md).

## sample gap run (fixed proxy)

2026-12-11, about 10 min, playwright_proxy (CATALOG_PROXY_N=3), 1 tab, >=5 s between loads. Blocks: 0 (3/3 HTTP 200; 1 navigation timeout on pvb1w-enc, retried once OK; 2 finder searches).

| stage | check.md |
|---|---|
| 01_scope | pass (unchanged) |
| 02_discover | pass 3 urls (gap scope: REF stated URLs; 1 row has no URL) |
| 03_survey | pass (gap re-check 3/3: sku/image/specs 3/3, sheet/description/docs 0/3) |
| 04_playbook | pass (description, install_guide, certificates routes added) |
| 05_check_12 | pass 3/3 (only 3 REF pages exist) |
| 06_run | pass 3/3 (0 unmatched, 0 live requests) |

- REF rows: 4 (all `unresolved`).
- Outcomes: found 0, page_only 3, unavailable 0, not_found 1, not_a_product 0.
- Filled per field: spec sheet 0, description 0, install guide 0, certificate 0 (image 3/3, REF had none).
- page_only: PVA2W-ENC, PVB1W-ENC, PVB2W-ENC are enclosure-only pedestal records: H1 + 3 dimensions + gallery; DOWNLOAD PDF is print intent (href #).
- not_found: U6227-X-400-K3L-5T9-AMS: no stated URL; finder exact search 0 products; only siblings without -AMS exist.
- Output: `06_run/output/gap-results.csv`.

Top 3 gaps: (1) enclosure-only PV* records publish no sheet or text; (2) 12-page proof impossible on 3 URLs; (3) no engine writer for per-REF-row results.

## sample gap2 run (fixed proxy)

2026-12-12, about 16:25-18:10 UTC (1 h 45 min), playwright_proxy, lead on fixed proxy + 4 split agents, 1 tab each, at least 10 s between loads.
Blocks: 0 (every load HTTP 200; the Product Finder takes 25-270 s per search; 2 product pages stalled at 1.4 KB and rendered on one retry).

| stage | check.md |
|---|---|
| 01_scope | pass (unchanged) |
| 02_discover | pass 178 urls (`02_discover/output/gap2-check.md`: 76 stated REF URLs + 102 finder searches for url_note rows; 32 url_note terms reused from the first sample run's 0-result searches) |
| 03-05 | reused (playbook unchanged, no new routes, no 05 re-proof) |
| 06_run | pass 216/216 rows (`06_run/output/gap2-check.md`) |

- REF rows: 216 (no_spec_sheet 183, no_description 33; 134 url_note).
- Outcomes: found 77, page_only 35, unavailable 0, not_found 104, not_a_product 0.
- Filled for the missing field: no_spec_sheet -> spec sheet 74/183; no_description -> description 3/33.
- Filled overall: spec sheet 88, description 76, install guide 0, certificate 0, image 106.
- url_note rows: 53 found through an exact finder result (H1 = SKU), 81 not_found (finder 0 results or only longer variants).
- Stated URLs: 24 found, 35 page_only, 23 not_found (13 image files under /getmedia/ or /getattachment/, 3 redirect to /not-found,
  5 finder searches with only longer variants, 2 stated pages print another code: 6648-GSC3R for 121248-GSC1-NK, and
  1212TFLC for 1212-TFLC (hyphen only; review)).
  page_only: 19 category/application/news pages, 16 product pages whose DOWNLOAD PDF href is `#` or whose only text is the product name.
- no_description: 9 product pages print only the product name above SPECIFICATIONS (same as REF), so page_only, not found.
- Records per source: lead 38, split-1 28, split-2 36, split-3 36, split-4 37.

Top 3 gaps: (1) the Product Finder is slow (up to 4.5 min per search), which dominates the run; (2) REF stated URLs that are
images, category pages or searches, not product pages (41 rows); (3) Milbank pages carry no install-guide or certificate links.
