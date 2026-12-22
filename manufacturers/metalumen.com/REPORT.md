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
# metalumen.com REPORT

## lighting run (fixed proxy)
- Stages 01-05 pass (bot tier open), 06 pass. Time: about 12 min (17:10-17:23 UTC), 146 page loads incl. probes, 0 blocks.
- Products by family (18 families + legacy): Rail Wet Series 29, Rail 24, Healux 11, Architectural Linear 7, others 1-5 each; 100 product pages.
- Sitemap vs listing: product-sitemap 100 == family listings 98 + 2 sitemap-only; 0 listing-only.
- Document types: spec sheet, install sheet/instructions, IES zip, brochure, REVIT, images; page-level color chart + Quickship (2019) PDFs.
- REF outcomes: no by-host REF; all 100 found. catalog gap 127 rows (miss sku 127, image 127): site gives sku 100/100, image 100/100.
- Filled per field: sku 100, description 100, image 100, spec 99, install 80, IES 93, catalog 63, certificate 0 (not published).
- Top gaps: install guide missing on 20 pages; no certificates; catalog rows (127) > site pages (100): 27 rows may be legacy or mounting variants.
