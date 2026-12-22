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

## lighting run (fixed proxy) - Hazlux on new.abb.com, 2026-12-13
- Brand Hazlux only (hazlux.com 301 -> hub hazlux-NAM). Stages: 01 pass, 02 pass 24 urls (rung 2, browser), 03-05 pass flagged (22 pages total, whole list captured), 06 pass.
- Sitemap vs listing: hub links 15 series pages; low-voltage sitemap-2 adds 3 legacy UL pages, 4 fr-only/fr pages, 2 photometric doc pages. PIS sitemaps (28 x 50k SKU pages) carry no brand in URL: not scanned.
- Products 22 (15 hazlux-NAM en, 3 legacy UL en, 4 fr): outcomes found 22. Models 20 (17 series codes on pages + 8 FDL, 7 XFM, 6 DFP named only on the photometric page).
- Per field: sku 17, name 22, desc 22, image 22, spec 19, install 10, catalog 15, ies 19, cert 0, etim 0. New 22, gaps filled 0 (no REF).
- Document types: catalog sheet (spec), instruction sheet (install), photometric zip (IES), full-line catalog + product guide (brand catalog, sidebar), general literature (warranty, classifications: site furniture).
- Time about 15 min; blocks 0. Variant pages: H3, FMR, SMR each on 2 pages (6 lines, kept).
- Top gaps: 1) install guide missing on 12 pages (VB/VC/VE/VR, Quickpole, battery/pictogram/remote, legacy UL); 2) no certificate documents (marks only); 3) legacy photometric-files page redirect loop.
