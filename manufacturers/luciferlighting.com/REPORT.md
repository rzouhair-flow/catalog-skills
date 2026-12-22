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
- Stages: 01-05 pass, 06 pass (see each check.md). Bot tier open; 1 browser (coordinator: 23 pages, lead alone), 2 s gap, tabs 2 -> 3. Time about 15 min.
- Pages: 23 (16 families + Timber Glow + 6 solution/document pages); no sitemap; short /Products/<X> paths 302 to /Products/<Category>/<X>; 6 dead nav links.
- Outcomes: found 21, page_only 2 (Controls, Timber Glow). Products 17 (Recessed 7, Surface-Mount 7, Pathway 1, PUK 1, option 1); models 266 (207 US + 59 International spec sheets).
- Fields present (23 lines): name 23, description 22, image 23, spec sheet 20, install 20, IES 20, catalog 7, sku 10 (family code in title), cert 0 (not published).
- Blocks 0. Gaps: (1) session-sticky US/International toggle (?int=), handled with explicit params; (2) no per-SKU pages, models only as spec sheet PDFs; (3) no certificate documents.
