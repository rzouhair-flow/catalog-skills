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
- 01 pass (bot tier guarded: curl 403 smoxy; browser 200) · 02 pass (106 pages: 11 category listings = sitemap; fl-300 -> fl-300w) ·
  03 pass (one OXID template, server HTML) · 04 pass · 05 pass 12/12 · 06 pass 106/106 · dupcheck GATE PASS.
- Products by category: DCS 32, presence/occupancy 23, wall switches 15, vacancy 9, high-bay 6, outdoor 6, power packs 6,
  accessories 5, COEUS 3, fixture-integrated 1, optical 1. Models: 106 (Item no.).
- Outcomes: found 106 (no REF file; domain-queue row 135: 198 catalog rows, 20 gap rows; gaps not mappable per row).
- Filled: sku 106, description 106, image 106, spec 101, install 94, catalog 93, IES 0, cert 0.
- Document types: Data sheet (/out/media/datasheet/), Instruction Manual (/out/media/operationmanual/), Marketing material
  (/out/media/infodoc/), Tendering text DOCX/GAEB/PDF/RTF (3 accessories, kept as other docs); 15 brochure PDFs on
  /support/product-literature/ attached by category.
- Time: about 15 min (discovery + 106 fetches at 2 s). Blocks: 0.
- Top gaps: (1) IES/certificates not published on steinel.net; (2) 12 pages without an instruction manual; (3) no REF file to map the
  20 catalog gap rows -> ask STEINEL for an item export (feed line in scope.md).
DONE steinel.net: 106 products (new 106, gaps filled n/a: no by-host REF vs 20 catalog gap rows), 0 blocks
