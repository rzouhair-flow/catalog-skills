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

| Stage | check.md |
|---|---|
| 01 | gap: pass, scope = 1 REF row |
| 02 | gap: pass 1 url (live 200, listing page) |
| 03-05 | gap: skipped, no product page in scope |
| 06 | gap: pass 1/1 (page_only) |

- Rows in REF: 1 (sku `CATALOG`, name "Products"). Outcomes: page_only 1.
- Filled: spec sheet 0, description 0, install guide 0, certificate 0, image 0.
- `/catalog/` = "Products Archive", 33 listing pages of product cards; `/our-catalog/` embeds the 2026-2027 catalog with no PDF link (only brand-guidelines PDF).
- Time about 1 min, 2 browser loads, rung 3 fixed proxy. Blocks: none.
- Top gaps: (1) REF row is a listing, not a product (data-quality: should be not_a_product upstream); (2) catalog only as embedded viewer; (3) real products (~330 cards) are outside this gap scope.
- Results: [gap-results.csv](06_run/output/gap-results.csv)

## sample gap2 run (fixed proxy)

| Stage | check.md |
|---|---|
| 01 | reused (first gap run); scope = 56 gap2 REF rows |
| 02 | gap2: pass, 56 stated URLs, 52 live, 4 x 404 |
| 03-05 | gap2: route proven on all 52 captured pages (small site, no 12-page sample needed) |
| 06 | gap2: pass 56/56 |

- Rows in REF: 56 (no_spec_sheet 51, no_description 5). Outcomes: found 23, page_only 29, not_found 4.
- Filled per gap: spec sheet 22/51, description 1/5 (the other 4 are the 404 rows).
- Filled fields: spec sheet 23 (1 true data sheet PUR20ACQD; 22 PDF dimensional drawings, the only sheet these covers list, as on swivelpole), description 52, install guide 1, certificate 1 (PUR ETL sheet), image 52.
- page_only 29: screw plugs 62xx/6410, 15A receptacles, CT-CC: the "Specifications and Resources" block is empty.
- not_found 4: 1103-58(-A), SH-6263-58(-A): stated URL 404 and site Product Search returns "No items found" (likely discontinued).
- Time about 15 min, 58 page loads, rung 3 fixed proxy, 1 tab, 10 s gap. Blocks: none.
- Top gaps: (1) no spec sheet published for plugs/receptacles; (2) cover "spec sheets" are drawings shared per box series; (3) no engine writer for gap2-results.csv (parser `06_run/output/gap2-capture/rows.py`).
- Results: [gap2-results.csv](06_run/output/gap2-results.csv), [gap2-summary.json](06_run/output/gap2-summary.json)
