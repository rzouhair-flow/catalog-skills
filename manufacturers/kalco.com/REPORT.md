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

## Run 01-06 (2026-12-11, 06 took 63 min, rung 1 plain HTTP, 0 blocks; coordinator wrote this from the hand-back)
- WooCommerce/Divi, US English; Allegri is on allegricrystal.com (out). 02 pass 997 (product-sitemap.xml); 03/04/05 pass 12/12; 06 pass 997/997.
- Coverage /997: sku (one real code per page), name, category, image, specs 997; description 904; installation (Assembly Sheet PDF) 855; spec sheet 0 (the "Data Sheet" is a JS button that builds a PDF on demand: no link to record).
- sample REF 138: 127 covered; sku 0->127, image, installation, specs; 11 REF URLs are 404.
- Gaps: G3 on-demand document buttons; G2 related-products read as children; G5 90% proven threshold vs 05's 11/12.
