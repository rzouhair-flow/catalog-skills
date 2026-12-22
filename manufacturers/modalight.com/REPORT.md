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

## Run 01-06 (2026-12-11 05:21-06:01, pages rung 1, documents rung 2; 0 blocks; coordinator wrote this from the hand-back)
- Wix site, English US. 02 pass 97 (include from family listings + 29 listing-only URLs); 03/05 pass flagged: sku not published; 06 pass 97/97.
- Documents sit in JS lightboxes paired to labels by screen position: captured in the browser, then stored as `div[data-moda-doc]` annotations in the cached HTML (G3: the cache holds annotated pages, not raw HTML).
- Coverage /97: name 97; image, spec_sheet (273 distinct PDFs), installation 96; specs 59; drawing_cad 44; catalog 29.
- sample REF 62: 18 matched by URL, all gain spec sheet + image; 44 point to old hash routes, unlinked PDFs or family pages (G7).
