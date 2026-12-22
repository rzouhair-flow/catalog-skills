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
- Stages 01-05 pass, 06 pass. Bot tier open (HubSpot prerendered, Cloudflare CDN, no challenge). 2026-12-13 14:19-14:25 UTC, about 6 min.
- Discovery: sitemap.xml 81 URLs (25 news); listing 20 series = sitemap 20 (match). 42 pages captured: 19 product URL keys
  (17 series + Optimount + Top Hat adapters; nl4-s-bb-hz, /explosion-proof-lighting-products/optimount and /top-hat-retrofit-adapter
  301 to an existing key), 11 performance-spec + 5 optics pages (docs merged into their series), 5 overview/docs pages.
- Category: hazardous-location LED lighting (all 19). Models: 26 variant codes (JR-EN, XR-Z21, GS-AC, GSC2-DC-HZ, LS-KIT, NL4-S-BB-HZ ...);
  catalog numbers live only in the spec-sheet ordering matrices (ask Nemalux/Cooper for a part-number feed).
- Fields on 19 products: description 19, image 19, spec 19, install 19, brochure 13, IES 12, certificate 0 (not published per
  product; site-level /about-us#certifications only). Outcomes: found 19.
- Document types: spec sheet (HazLoc / General / IP68 / Zone 21), performance spec, installation manual, brochure, IES zip; global:
  quick selection guides (US, CA), product catalog A52, replacement guide.
- REF: none (no by-host file); gaps filled n/a vs 50 catalog gap rows (miss_image 30, miss_install 31: both now published for every series).
- Blocks 0. dupcheck GATE PASS.
- Top gaps: 1) no per-part SKUs on pages, 2) no certificate PDFs, 3) R series is IECEx/ATEX only (placeholder titles).
