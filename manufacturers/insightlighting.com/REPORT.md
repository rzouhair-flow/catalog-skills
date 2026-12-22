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
- Stage checks: 01 pass (bot tier open) · 02 pass (143 URLs; sitemap = /allproducts/ 115 + /discontinued/ 28, 0 differences) ·
  03/04 pass (lean, capture.js) · 05 pass (12/12) · 06 pass (143/143).
- Products by category: Linear Interior 19, Prospot 18, Co-pilot 13, Linear Exterior 13, Scope 12, Pilot cove 8, DMX controls 7,
  other/uncategorised 25, discontinued 28. Models (h1 series codes): 125 on 125 pages; 47 codes on 2+ pages (CC/WL variant pages, 105 pages).
- Outcomes: found 100 (install instructions), page_only 43 (28 discontinued + controls/accessories/cables), unavailable 0, not_found 0.
- Filled per field: install 100, spec sheet 113, description 139, image 143, IES 79, brochure 14, certificate 0.
- Document types (download-group h4): Specification Sheets, Installation Instructions, Wiring Instructions, IES Files, Guides,
  Warranty, White Papers, Revit Files, Digital/Virtual Brochures, Accessories. Doc URLs are /download/<slug>/ (robots Disallow: recorded, never loaded).
- REF: none (no by-host file); catalog 113 gap rows (miss_install 113) not row-mapped.
- Time: about 12 min (16:45-16:57 UTC). Blocks: 0.
- Top gaps: 1) no per-product certificate documents (specs text only); 2) 18 pages show no series code (controls, Prospot Ingrade, Veralta);
  3) discontinued pages carry no installation instructions.
