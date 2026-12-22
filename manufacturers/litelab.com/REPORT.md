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

## lighting run (fixed proxy, lead; split-5 on fixed proxy), 2026-12-13
- Stages: 01 pass (bot tier open) · 02 pass 163 (sitemap = listing, identical) · 03 pass server HTML · 04 pass (learned.txt) · 05 pass 12/12 · 06 pass 163/163.
- Products by category: Surface Fixtures 61, Power Distribution 56, Recessed Fixtures 46. Models: none stated as separate pages (one page per product/variant).
- REF: none (TBD brand, no by-host JSON): all 163 new, gaps filled 0. Outcomes: found 163.
- Fields present: name 163, description 163, image 163, spec sheet 163, cert (compliance letters) 152, catalog/guides 128, IES 95, install 67, sku 145 (leading code of the name; 18 Stucchi / B-Line / Basic Line names carry no code).
- Variant pages: 73 pages share a family code with another page (C3O static white / DW / TW ...); kept per Update 2.
- Document types: Cutsheet (spec), IES / Photometric Report, Installation / Cable / Pendant / Optic / Field Cutting (install), Statement of Environmental Compliance + Buy America Act letter + Declare Label (cert), Wallwashing / Catalog Code Conversion / Troubleshooting guides, Lutron note, Brochure (catalog), Revit (cad). 65 /projects pages = case studies.
- Pace: same-origin fetch, 2 s gap, tabs 2 to 6; 0 blocks, 0 429, 0 slow loads. Time about 70 min end to end.
- Top gaps: (1) install guide on 67/163 (most luminaire pages publish none); (2) no UL/CSA listing documents, only compliance letters; (3) sku is a family code, not an orderable catalog number (cutsheets hold the ordering logic).
