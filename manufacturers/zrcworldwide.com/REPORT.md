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
| 02 | pass 1 url (REF = homepage) |
| 03-05 | pass flagged: manual browser read, 12-page target unavailable |
| 06 | pass 1/1 |

- Rows in REF: 1 (Galvilite, no_spec_sheet). Outcome: found 1.
- Filled: spec sheet 1/1 (Resources "Product Data Sheet ZRC Galvilite" Galvilite_Aug2019.pdf), install guide 1 (2 user guides), certificate 0, image 0 (none on page).
- Route: homepage menu link -> /products/zrc-galvilite -> /resources. Product URL updated to the product page.
- Time about 2 min, 3 page loads, rung 3 fixed proxy. Blocks: none (first nav hit a proxy tunnel error, page loaded on its own).
- Top gaps: (1) REF product_url is the homepage; (2) the data sheet sits only on /resources, not on the product page; (3) no product image.
- Results: [gap2-results.csv](06_run/output/gap2-results.csv)
