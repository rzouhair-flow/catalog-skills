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

| Stage | check.md |
|---|---|
| 01 | pass (REF page only) |
| 02 | pass 1 url (family page) |
| 03-05 | pass flagged: manual browser read, 12-page target unavailable |
| 06 | pass 1/1 |

- Rows in REF: 12 (CT/CU steel retrofit covers, all no_spec_sheet). Outcomes: page_only 12.
- Family page lists all 12 sizes under STANDARD SIZES; no spec sheet, drawing or certificate link (only the site Terms PDF).
- Filled: spec sheet 0/12, install guide 0, certificate 0; description + image recorded from the page.
- Time about 1 min, 1 page load, rung 3 fixed proxy. Blocks: none.
- Top gaps: (1) maker publishes no sheet for retrofit covers; (2) the site's installation instructions cover polymer concrete only; (3) none.
- Results: [gap2-results.csv](06_run/output/gap2-results.csv)
