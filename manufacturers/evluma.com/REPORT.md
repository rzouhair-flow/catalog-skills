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
- Stages 01-05 pass, 06 pass (check lines in each output/check.md). Bot tier open; robots no Crawl-delay; 0 blocks.
- Discovery: sitemap_index -> page-sitemap 44 pages = 13 product pages (same as home nav); 201 news posts, warranty pages out.
- Products by category: Roadway RoadMax Edge 4 (family + RX-E1/E2/E3), Roadway RoadMax 4 (family + RX1/RX2/RX3), AreaMax 1,
  OmniMax 1, OLS 1, Build-Your-Own Acorn 1, ConnectLED 1. Models 41.
- Outcomes (no by-host REF; queue row 142: 968 catalog rows, 3 gap rows): found 12, page_only 1.
- Fields filled (13 lines): name 13, description 13, image 13, spec 9, install 8, catalog 8, IES 10, cert 3 (RoHS / DarkSky), sku 6
  (model names only: no item numbers on the site), ETIM 0 (not published).
- Document types: datasheet / spec-order guide, installation instructions (main, secondary lens, LTS, snap-on shield), brochure,
  IES zip + photometric PDF zip per optic, per-model .ies/.pdf (OmniMax, OLS), RoHS declaration, DarkSky sheet, admin portal guide.
- Time: about 25 min. Top 3 gaps: (1) no ordering-code SKUs on pages (968 catalog rows = codes inside datasheets: ask for a feed);
  (2) roadway-lighting family page has no documents; (3) ConnectLED/OLS have no datasheet or install guide.
