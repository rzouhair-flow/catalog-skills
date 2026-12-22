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

## Run 01-06 (2026-12-11 02:09-03:12, rung 1 plain HTTP, 0 blocks, no robots.txt; coordinator wrote this from the hand-back)
- 01 pass; 02 pass 1134 urls (engine found 1: drops `?productID=`, no pager follow, G1; walked /productSearch pager 919 + listings 23 + related-product links 192); 03 pass (hand routes, survey saw 30/30 as "other", G2); 04 pass; 05 pass flagged: sku series on multi-item pages; 06 pass 1134/1134.
- Page shapes: 780 multi-item (MODEL series code + Item Number children, 2,700 codes), 255 single item, 99 discontinued. 2,955 orderable codes.
- 06 coverage /1134: sku, name, description, image, specs 1134; spec_sheet 1030; installation 954; children 780; drawing_cad 607; certificate 90; category 0 (no breadcrumb).
- sample REF 571 rows: 348 covered; gained sku 0->348 (315 orderable, 33 series on discontinued), spec sheet 1->316, image 348. 223 REF rows not linked anywhere on the site (sample: 7/10 discontinued, 3 live e.g. productID=1948).
- G5: run_chunks.sh ignores URLs added after the first split; 215 added by hand as chunks cbaa-cbae.
