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

## lighting run (fixed proxy)
- Stages: 01-05 pass, 06 pass (see each `output/check.md`); lead captured all 274 lines alone (coordinator: RAM tight), no splits.
- Discovery: `/sitemap.xml` flat urlset 285 URLs -> 263 product pages + 11 category listings (+8 paginated listing pages).
  Listing vs sitemap: 236 listing links, all in the sitemap except 1 category-path copy of lutron-caseta (same product) and
  `saber-led-under-cabinet-light.html` (redirects to the captured `-accessories` page) -> sitemap complete.
- Outcomes (`06_run/output/lighting-results.csv`, 263 lines): found 235, unavailable 28 (404: merch/swag pages), page_only 0, not_found 0.
- Fields on the 235 live pages (`lighting-summary.json`): sku 233, description 235, image 235, spec 217, install 158, IES 62, catalog/sell sheet 32, cert 6.
- Models: 2,243 child SKUs (2,083 unique) in `models.csv` from Product.Config JSON / SKU field: catalog's row granularity (2,097 rows).
- Variant pages: 23 pages share a family spec-sheet stem with another page (e.g. SLIM Channel vs SLIM Channel components); kept, one line per URL.
- Document types: spec sheet, installation guide, IES zips (per child), LM-79 reports (per child, kept in res JSON as `report`),
  sell sheets, CAD zips, voltage drop chart; certificates only as UL/ETL overview files (6 pages).
- Blocks: 0 (Cloudflare guarded, no challenge). Time ~30 min incl. survey; capture ~10 min.
- Top gaps: (1) install guide absent on 77 live pages (connectors, wire, accessories: not published there);
  (2) certificates not published as files (UL/ETL listed in text only); (3) fetch with cookies hangs (Magento session lock) -> skill-gaps row 1.
