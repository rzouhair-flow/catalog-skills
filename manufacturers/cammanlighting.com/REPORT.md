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

## Run 01-06 (2026-12-11, about 25 min, rung 1 plain HTTP, 0 blocks; coordinator wrote this from the hand-back)
- 02 pass 134 (sitemap lists 14; read /products pager + 8 nav listings, G1); 03/05 pass flagged: sku series (H1 code; Infinilite prints none); 04 pass; 06 pass 134/134.
- Coverage /134: name, image, specs, spec_sheet, drawing_cad, children (size codes) 134; description 133; category 126; sku 120; installation 5. robots disallows /files/ (all documents): URLs recorded only.
- sample REF 127: 122 covered; sku +119 (series), spec sheet 122 (+7; 2 lighting.exchange copies replaced by maker PDFs), image 122. 3 live REF pages unlinked on the site (not composed, G4).
