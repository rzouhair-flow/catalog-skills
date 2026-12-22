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

## Run 01-06 (2026-12-11, rung 2 browser capture + cache replay, 0 blocks; coordinator wrote this from the hand-back)
- 01 pass; 02 pass 28 urls (engine 403 at rung 1; product sitemap 32 = 28 products + 4 lamp landing pages); 03 pass flagged (13-page sample, 12 held back); 05 pass flagged, values 12/12 ok; 06 pass 28/28.
- Coverage /28: name, description, image, specs, spec_sheet 28; sku 23; children 23 (39 codes); category 19; installation 14; catalog 9.
- sample REF 26: 20 matched (sku 0->20, spec sheet 0->20, image 20); 2 land on a landing page; 4 redirect to 404.
- Gaps G1-G4 in skill-gaps.md (engine 403 vs curl 200; Crawl-delay 10 only in the ChatGPT-User group; site too small for sample 25 + 12 unseen).
