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

## Run 01-06 (2026-12-11, ~75 min, rung 2 browser (engine client gets Cloudflare 403), 0 browser blocks; coordinator wrote this from the hand-back)
- Inter-lux + distributed brands (Linea Light, Mike Stoane, Sattler, Whitegoods, Stilnovo, Flexible Lighting, IP44.de) on /products/. 02 pass 460; 03/05 pass flagged: sku not published (codes only in spec PDFs); 06 pass 460/460 from cache.
- Coverage /460: name 460; image 459; spec_sheet 458; description 452; installation 405; drawing_cad 354; specs 161; catalog 155; photometry 148.
- sample REF 52: 47 covered; spec sheet 0->46, image 46.
- Gaps G1-G4, G6 in skill-gaps.md (curl passes where the engine client is refused).
