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
| 01-05 | pass (new workspace; route proven on the 3 REF pages) |
| 06 | 5/5 REF rows in [gap2-results.csv](06_run/output/gap2-results.csv), [summary](06_run/output/gap2-summary.json) |

- Outcomes: found 3, page_only 2, not_found 0. 5/5 SKUs appear in the ordering tables.
- Filled: description 3/3 (MCC105, MPU28, MPU52), plus their technical data sheets. Spec sheet 0/2 for the Z1005/Z1007 labels: the data-sheet, SDS and certificate dropdowns are empty.
- Certificates: the dropdown is empty on all 3 pages (site-wide ISO 9001 link not counted).
- 5 browser loads, 0 blocks, about 6 min.
- Top gaps: (1) sheets live in dropdown menus, not plain PDF links (generic capture missed them on the first pass); (2) labels page has no resources.
