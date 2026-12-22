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

## Run 01-06 (2026-12-11 03:13-03:38, rung 1 plain HTTP, 0 blocks; coordinator wrote this from the hand-back)
- One brand, `/product/<slug>/`; `/fr/` copies out (209 of 419 discovered were French, G1). 02 pass 208; 03 pass flagged: sku not published (configurable families; ordering grammar only in the spec PDF); 04 pass; 05 pass flagged 12/12; 06 pass 208/208.
- 06 coverage /208: name, category, image, specs, spec_sheet, parent 208; description 207; catalog 203; installation 199; drawing_cad 196; sku 0.
- sample REF 187: 170 mapped via the site's redirects. spec_sheet +170 (REF's 94 "sheets" were all the generic downloads-page link: 0 real), image +170, sku 0. Not covered: 11 PDF product URLs, 3 collection hubs, 2 /fr/-only, 1 dead.
- Gaps: G1 language copies in discovery; G2 specs route read related-product tiles; G3 category only breadcrumb furniture.

## lighting (2026-12-13, gap lead, fixed proxy)
- Gap rows 208 (sku 208, install 9, catalog 5, description 1; 0 in done-urls) -> 208 URL keys. New products: 2 (product-sitemap 421 = 208 known + 211 `/fr/` + cluster-adjustable, cluster-wood-slat).
- Cache held 0 pages: section A = 15 non-sku gap pages re-fetched plain HTTP + 12-page check (`05_check_12/output/lighting/check.md`), playbook fix G4.
- Per field, before -> after: description 1 -> 0 (G4 mapping); sku 208 -> 208 (not published); install 9 -> 9 and catalog 5 -> 5 (no panel on the page).
- New: 2 records via the playbook on plain HTTP (name, description, image, spec_sheet, install 2/2; catalog, sku 0/2).
- Browser: 0 page loads, browse list empty (stop early, rule 3.11). Live requests 46 plain HTTP, 0 blocks. Variant SKUs on 2+ URLs: 0 (no SKUs).
- Files: `06_run/output/lighting-results.csv` (210 lines, page_only), `lighting-summary.json`, `lighting-new.json`, `02_discover/output/lighting-still-missing.csv` (208), `lighting-new-urls.txt` (2), `lighting-ref-urls.txt` (empty), `lighting-capture/build-results.py`.
- Next: 07 links, 08 verify. Feed ask: part-number export per family (scope.md).
