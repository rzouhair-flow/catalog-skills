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
| 01-05 | pass (new workspace; 1-page site, route proven on the homepage) |
| 06 | 88/88 REF rows in [gap2-results.csv](06_run/output/gap2-results.csv), [summary](06_run/output/gap2-summary.json) |

- Scope: 88 rows, all `gap = no_description`; REF product_url = one of 4 family catalog PDFs (live, linked from the homepage).
- Outcomes: page_only 88, found 0, not_found 0. Filled: 0.
- Why: the site has no product pages, only the homepage, contact and terms; descriptions exist only inside the PDFs.
- 1 browser load, 0 blocks, about 3 min.
- Top gap: no route to take a row description from a family PDF table (would need the pdf_parse route).
