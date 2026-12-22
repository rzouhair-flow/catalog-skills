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

## sample gap2 run (fixed proxy)

| Stage | Check |
|---|---|
| 01-05 | pass (new workspace; route proven on the 3 REF series pages) |
| 06 | 15/15 REF rows in [gap2-results.csv](06_run/output/gap2-results.csv), [summary](06_run/output/gap2-summary.json) |

- Outcomes: found 2, page_only 13, not_found 0.
- Filled: description 2/2 (SMRT-EFS-106-BH4-W, SMRT-HBS-SA, both with their SKU-named data sheet), spec sheet 0/13.
- page_only 13: Bluetooth Designer Series lists every TL- SKU verbatim, but the page says "More images and data sheets coming soon"; only power packs and shunts have sheets.
- 6 browser loads (2 first loads timed out at 60 s, retried once with a lighter wait), 0 blocks, about 8 min.
- Top gaps: (1) Designer sheets not published yet; (2) slow pages need `waitUntil: commit`; (3) card text is short (one line per product).
