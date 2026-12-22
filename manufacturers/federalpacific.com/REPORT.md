# Report: federalpacific.com (sample gap2, full-site discovery, fixed proxy)

DONE federalpacific.com: 27 products (+1,115 models in models.csv), sample 18/20 found, 0 blocks

| Stage | check.md |
|---|---|
| 01_scope | pass (bot tier: open; brands Federal Pacific, Powercon, Mirus, Line Power all on this host) |
| 02_discover | pass 27 urls (browser after engine discovery exit=2 / 0 candidates, G1) |
| 03_survey | pass flagged: sku not published |
| 04_playbook | pass |
| 05_check_12 | pass flagged: sku not published (name/category/image/description 12/12, values.md 12/12 ok) |
| 06_run | pass 27/27 (0 unmatched) |
| 07-09 | not run (out of scope for this brief) |

## Products found: 27 product (line) pages (+ 9 category/listing pages in `02_discover/output/family-urls.txt`)

| Category | Products |
|---|---|
| Medium-Voltage Power Distribution Switchgear | 10 (pad-mounted PSE, PSI/II, PSV, PLD, FTDF, PMDF; metal-enclosed FP + Powercon; metal-clad; custom-engineered) |
| Power Quality Solutions | 9 (6 Lineator passive filters, active filters, capacitor banks, performance transformers) |
| Mining, Tunneling & Dredging (Line Power) | 3 |
| Substations & Modular Systems | 3 |
| Dry-Type Transformers | 2 (low-voltage, PDU) |

Product = product line/type page; the site prints no orderable SKU (sku not published).

## sample rows (20): `06_run/output/gap2-results.csv`

| Outcome | Rows |
|---|---|
| found | 18 (PSE x3, PSI/II x3, PSV, PLD x2, FTDF*, PMDF, CB43-26U, USUB*, DRY-600V*, MOD-SUB, SCADA-PSE**, AUTO-PSE, CAP-BANK) |
| page_only | 1 (GridConnex: brochures only) |
| not_found | 1 (DRY-MV: no medium-voltage dry-type page; Dry-Type lists only LV + PDU) |

\* catalog section / catalog brochure is the only sheet (said in evidence). ** product_url = Pad-Mounted Switchgear family page (no SCADA product page).
Configuration codes (PSE-10-44400 etc.) are not printed on the site; rows map to the type page by type code.

## Per-field filled counts

| Field | products.csv (27) | gap2-results.csv (20) |
|---|---|---|
| product_url | 27 | 19 |
| name | 27 | - |
| category | 27 | - |
| description | 27 | 19 |
| spec_sheet | 14 | 18 |
| install_guide | 13 | 15 |
| certificate | 0 (no certificate card on any product's own list) | 0 |
| image | 27 | 19 |

Documents: every card of each product's Documentation grid incl. all Load More pages (`06_run/output/documents-by-product.json`).

## Coordinator cross-check (2026-12-13)

**Product-page discovery: 0 pages missing from the sitemap**

| Source | Product pages stated | Missing from product-urls.txt |
|---|---|---|
| 9 category/listing pages, re-opened in the browser | 27 distinct products (plus the 3 listings) | 0 |
| REST `/wp/v2/products` (stated in `/wp-json/`) | 35 = products-sitemap.xml (27 products + 8 listings) | 0 |
| page / industries / services / news sitemaps (31 / 10 / 5 / 11 URLs) | 0 product pages (only `/products/` and 2 tools pages) | 0 |

No page was added, so 05/06 stand as they were (27/27).

**Models: the site has pages per product line only, no page per model.** Individual models appear only in documents or in the external LV finder (`06_run/output/models.csv`, 1,115 rows):

| Line | Models / ratings stated | Where |
|---|---|---|
| Low-Voltage Transformers (incl. buck-boost) | 869 catalog numbers (e.g. 118AEMD, 11AHMD) | LV Product Finder = iframe `www.fptonline.com/LVProductList`, 46 pages via its own pager. Detail view `ShowProduct?P=` says "Contact Factory for Technical Data": 0 sheet links (3/3 sampled) |
| Buck-boost calculator | 0 without input (calculator: voltages + amps in) | iframe `www.fptonline.com/BuckBoostCalc` |
| Lineator AUHF / AUSF | 96 per-model outline drawings (AUHF-&lt;A&gt;-&lt;V&gt;-60-D-E0/E1-…) | PRODUCT DRAWING cards (AUSF page shows the AUHF set) |
| Lineator HP / HP2 | 49 drawings (…-E1E-… = slugs e1e-2..e1e-54) | PRODUCT DRAWING |
| Lineator ED | 23 drawings (…-E0P-… = slugs e0p-N) | PRODUCT DRAWING |
| Lineator ATL (no page here) | 21 drawings | document pages only |
| Line Power parts / switchgear controls | 37 + 4 per-component data sheets (LP-DS041..050: 15.5/27 kV VCBs, Auto-Jet II switch…) | TECHNICAL DATA SHEET |
| Mirus series without a page here (Harmony, Eliminator, GenLink, Inversine, Drive Series, Ulltra, 1Q3) | 15 tech sheets | TECHNICAL DATA SHEET |
| Pad-mounted PSE / PSI-II / PSV / PMDF / FTDF / PLD | ratings only: 15/25/35 kV classes (FTDF 15/25, PLD 15); no model or configuration codes on the page | page text; bulletins are PDFs (links only, not opened) |
| Metal-enclosed FP / Powercon, metal-clad, PCH, GridConnex | ratings only (5-38 kV, BIL 95 kV) | page text |
| Capacitor banks / LV / PDU / performance transformers | ranges only (150-3,600 kVAR; 5-2,500 kVA; 15-1,000 kVA) | page text |

**Code-named documents (77 slugs: e1e-N, e0p-N, pc-NNN):**
- `e1e-42` = PRODUCT DRAWING `AUHF-600-480-60-D-E1E-A14`, Lineator HP2 (Mirus). It is a per-model outline drawing, not a spec sheet.
- e0p-N = Lineator ED drawings (same pattern, from the card titles).
- `pc-027` = Powercon brochure (class `brand-powercon-corporation document-type-brochure`).
- Drawings are listed in models.csv with their PDF in `evidence`; `spec_sheet_urls` is empty because they are drawings.

**All 653 documents by type** (REST `/wp/v2/resource` `document-type-*`):

| Group | Count | Raw types |
|---|---|---|
| drawing | 187 | product drawing |
| spec / product bulletin | 124 | specification 58, technical data sheet 59, product bulletin 7 |
| article / paper / guide | 123 | technical guide 45, technical paper 30, newsletter 24, magazine article 14, application note 6, comparison 4 |
| catalog / brochure | 95 | brochure 70, product catalog 25 |
| install / instruction book / manual | 69 | IB-/IN- instruction books |
| case study | 24 | - |
| certificate / test report | 21 | certifications & awards (Mirus; none on a product page's own list) |
| other | 9 | warranty / legal 7, field service 2 |
| unclassified | 1 | no type |

## Time, rung, blocks
- 00:46-01:40 UTC 2026-12-13 (about 55 min), plus the cross-check 01:40-02:20 UTC (about 40 min).
- Rung 1 curl: robots and sitemaps only.
- Rung 2 proxy-3 browser: 36 pages, 88 Load More pages, 4 site searches, 9 listing re-opens, 2 tools pages, 46 finder pages + 3 details, 2 doc pages + 29 fetched, 10 REST requests.
- Blocks: 0 (no 401/403/429/challenge). Slow server: page loads 20-60 s; 3 goto timeouts retried OK.

## Top 3 gaps (all in skill-gaps.md)
1. G6: documents sit in an Elementor Load More grid (6 per page, up to 21 pages); the replay only sees page 1. A playbook `paginate` step is needed.
2. G1: `scrape.py --discover-only` returned exit=2 with 0 candidates and blocked=false, although the Yoast sitemap index named in robots.txt works.
3. G8/G2: on the playwright_proxy server, new tabs and contexts never navigate, so only 1 tab could be used. G7: no engine export in the brief's CSV columns (assemble.py written).
