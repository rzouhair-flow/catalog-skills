# Report: amftgs.com

## sample 01–06 run

| Stage | check.md | Rung |
|---|---|---|
| 01 | pass | 1 |
| 02 | fail: 0 urls, not blocked | 1 |
| 03–06 | Gated by 02 | — |

- REF 1 unresolved. Discovery found 1 in-scope family URL and 0 individual product URLs. REF match 1/1 by exact URL. 06 matched count and coverage are unavailable.
- 1/1 found with a publisher sheet link and product image link. The H1 prints a series code (1/1); an orderable SKU was not observed (0/1). See [REF match](02_discover/output/ref-match.md) for URL evidence. Sheet proof inside the file falls outside the links-only run.
- About 2 minutes on HTTP, with no access block. Main gaps: series-only catalog and a separate sheet index.

## 2026-12-11 resume

| Stage | check.md | Rung |
|---|---|---|
| 01 | pass, carried forward | 1 |
| 02 | fail: 0 urls, not blocked | 1, about 30 seconds |
| 03–06 | Gated by 02 | — |

- The scoped sitemap retry found one canonical NMCG family page among 139 candidates. No individual product URLs. Exact REF URL match 1/1. 06 coverage is unavailable.
- Reconfirmed one publisher family sheet link and one product image link for the one unresolved row. The heading prints NMCG Series. Orderable SKU coverage is 0/1 and sheet contents need file verification. [REF evidence](02_discover/output/ref-match.md)
- Top gaps are the lack of a family-only discovery track, no product-to-sheet link on the detail page, and unclear regex input for the include flag.
- Scorecard (quality/usefulness): discovery 3/4, the scoped sitemap finds the family cleanly after correcting the filter. Publisher index 5/5, the label and sheet URL identify the NMCG family.

## Family-page rule rerun

| Stage | check.md | Rung |
|---|---|---|
| 01 | pass, carried forward | 1 |
| 02 | fail: 0 eligible product URLs; NMCG family page has no HTML SKU list | 1, about 5 seconds for publisher checks |
| 03–06 | Gated by 02 | — |

- Exact REF family URL match 1/1. The family heading prints NMCG Series and the detail has technical text and a product image link. Connector dimensional information appears in a graphic. Orderable SKU coverage in HTML is 0/1. [Family HTML evidence](02_discover/output/family-rule-page-evidence.txt)
- The publisher's sheet index still has the NMCG sheet link (1/1). Sheet contents and any SKUs printed in the graphic require verification inside the files. The 06 replay queue is empty. [REF evidence](02_discover/output/ref-match.md)

## sample gap run (fixed proxy)

2026-12-11, 22:58-23:08 (about 10 min), playwright_proxy (CATALOG_PROXY_N=1), 1 tab. Blocks: 0 (1/1 page 200; `06_run/output/capture.log`). Resumed: 01 pass carried; 02 rerun with the gap REF URL.

| stage | check.md |
|---|---|
| 01_scope | pass |
| 02_discover | pass 1 url (gap scope: REF stated URL https://amftgs.com/cat-table/, browser, 200; catalog table page, 1,286 rows) |
| 03_survey | pass flagged: sku family (catalog table page classed "other", hand routes in 04, G5) |
| 04_playbook | pass flagged: check-12 empty (1-page scope, G6) |
| 05_check_12 | pass flagged: 1 page, already learned (G6); gap-values.md 4/4 ok |
| 06_run | pass 1/1 |

- REF rows: 1 (AH50B = table row "AH 50B", UPC 66236402800).
- Outcomes: found 1, page_only 0, unavailable 0, not_found 0, not_a_product 0.
- Filled per field: spec sheet 0, description 1, install guide 0, certificate 0 (image recorded 1/1, amftgs.net).
- Spec sheet: the row's Data Sheet link points at the AC-MC Saddle Connectors PDF (site mislink, not used). Sibling hub rows (AH 50BAL, AH 75B...) link AMFICO-AHB-Ground-Hubs-data-sheets-9pgs-2023.pdf: candidate, named in evidence.
- Certificates: only company-wide (BABAA, RoHS, REACH, LEED) in the header menu on every page = site furniture, not row data.
- Output: `06_run/output/gap-results.csv`.

Top 3 gaps:
1. G7: row AH 50B links the wrong family's data sheet; engine reads table columns flat (no per-row join, no mismatch flag).
2. G5: survey does not recognise a catalog table page; hand routes needed.
3. G6: 1-page scope cannot meet the 12-unseen check.

## sample gap2 run (fixed proxy)

2026-12-12, about 18:10-18:20 UTC (about 10 min), playwright_proxy (CATALOG_PROXY_N=3), 1 tab, GAP 10 s. Blocks: 0 (15/15 pages 200; `06_run/output/gap2-capture.log`). Workspace reused; no new routes in the engine.

| stage | check.md |
|---|---|
| 01_scope | pass (carried) |
| 02_discover | pass 15 urls (`02_discover/output/gap2-check.md`) |
| 03-05 | carried from the first gap run (Cat # table row join); small site, all REF pages read |
| 06_run | pass 78/78 (`06_run/output/gap2-check.md`) |

- REF rows: 78 (no_description 67, no_spec_sheet 11).
- Outcomes: found 78, page_only 0, unavailable 0, not_found 0.
- Filled: spec sheet 11/11, description 67/67, install guide 0, certificate 38 (material certificate of origin PDF in the family page body), image 72.
- Exact-row evidence: all 72 SKU rows are rows of the Cat # table (`/cat-table/`), with UPC; CG...KAL rows also by the family page's "Add Suffix AL for Aluminum".
- Spec sheets come from the site's own product-data-sheets index (series label match: EIB, PIB, RB, RW, SW, PJ, NKB, NMCG, AH), not per-SKU.
- Output: `06_run/output/gap2-results.csv`, `gap2-summary.json`.

Top 3 gaps:
1. G7 again: table rows link wrong sheets (SW400 -> AC/Teck fitting PDF; STR5090 -> 45 deg with GL PDF); no mismatch flag in the engine.
2. REF url mismatch: STR5090 (90 deg) is stored with the 45 deg page; the description used the 90 deg family page.
3. Series-only sheets: the index has no per-SKU mapping; sheet contents not verified (links only).
