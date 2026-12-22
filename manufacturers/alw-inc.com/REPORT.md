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

## lighting run (fixed proxy, TBD lead for Neidhardt, 2026-12-13)
- Neidhardt -> alw-inc.com: RPD04 IceTube, RPD06 MoonDish/MoonRing Mondo, RPD07 Go Figure, RPD14 Glass Act carried under the ALW brand (runs/lighting-gaps-2026-12-13/by-host/TBD-neidhardt.md).
- Stages 01-06 pass. Discovery: sitemap-alw.xml 120 /products/<id> == spec-sheets-literature page (34 families, 120 products, 1181 downloads); 11 family hubs excluded; /products listing JS-built.
- Document types: Photometry 358, Spec Sheets 276, Installation Guides 275, Supplemental 179, BIM 74, CAD 19. No certificate documents.
- Capture: 120/120 pages, fetch in page, 2 s, tabs 2 up to 6, about 6 min, 0 blocks.
- Outcomes: found 120. Filled: name 120, description 120, image 120, spec 120, install 118, IES 115, brochure 67, sku 47 (product = line; most titles carry no code).
- Models: 66 codes (63 unique). Gaps filled 0 (no REF; catalog Neidhardt rows 0). dupcheck GATE PASS.
- Top gaps: 1) sku on only 47/120 titles (full ordering codes are inside the spec PDFs, not parsed); 2) certificates in page text only; 3) 2 products have no install guide.
