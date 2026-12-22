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

## lighting run (fixed proxy, 2026-12-13)
- stages: 01 pass | 02 pass 17 urls | 03 pass | 04 pass | 05 pass 12/12 | 06 pass 17/17 (dupcheck GATE PASS)
- discovery: sitemap-products 12; Coveo all-products listing 16 (+4 listing-only, all soft 404); solutions pages add bw165_tw, bw165-qo, bwa250 (soft 404) and the BWA250 line page; site search 9 (subset); Product-Guide/* = 10 empty shells
- products 13 (new 13, catalog gap rows 0): Recessed Linear 6, Suspended Linear 6, Surface Linear 4, Direct 3, Outdoor Wet Location 3, Wall Wash 3, Wall Graze 2, Direct/Indirect 3, Perimeter 2, Acoustic 1
- models 28 (spec PDF stems BL_<Line>-<size>_<mount>, e.g. KELSEY-125-CSS1)
- per field: sku 13, name 13, description 13, spec 13, IES 12, image 12, specs 12, install 9, catalog 8, cert 0 (not published)
- outcomes: found 13, unavailable 4 (soft 404 pages still in the Coveo index)
- document types: spec sheets (/product_specification/), continuous-run matrices, install sheets (/installation_manual/), sell sheets + product options (/literature/), family brochures (/support/literature-center: 4), IES zips (/product_ies/)
- time: about 15 min; blocks 0
- top 3 gaps: install not listed on the 3 Vanessa pages; no certificates linked anywhere; BWA250 has no product page (no image, no IES)
