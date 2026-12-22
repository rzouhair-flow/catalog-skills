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
- Stages 01-05 pass, 06 pass. Bot tier open (Framer static site, robots Allow all, no bot service). 2026-12-13 14:38-14:50 UTC, about 12 min.
- Discovery: sitemap.xml 112 URLs; 60 product pages (series x mounting, 16 are -RS Rapid Ship variant pages); listing/family pages
  link the same 60 (sitemap vs listing 60/60). No site search or finder. 75 pages captured (60 product + 15 listing/resource).
- Categories: Beam family 26, Perimeter family 8, Portal family 6, Round family 4 (plus Suspended / Recessed / Surface listings).
- Models: 223 spec-sheet variants (220 unique codes, e.g. GB22D2LEDLENS-Suspend) with variant labels. Ask Gammalux for a part-number feed.
- Fields on 60 products: sku 60, name 60, description 60, image 60, spec 60, install 6 (GP Direct, from /gp-direct-installation),
  IES 5 (GP1-GP4 Direct, GP4 Open, from /perimeter-family; REVIT zips there too), catalog 0 per product (lookbook 2026 global), cert 0.
  Outcomes: found 60.
- Document types: spec sheet (per variant), installation PDF + videos (GP Direct), IES zip, REVIT zip, lookbook (global), project brochure.
- REF: none; gaps filled n/a vs 20 catalog gap rows (miss_sku 20, miss_descr 20, miss_image 20: all three published on every page).
- Blocks 0 (3 fetch timeouts, retried). dupcheck GATE PASS.
- Top gaps: 1) install guides only for GP Direct, 2) IES only for Perimeter series, 3) no certificates published.
