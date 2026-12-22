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
| 01-05 | pass (new workspace; route proven on the 8 REF pages) |
| 06 | 8/8 REF rows in [gap2-results.csv](06_run/output/gap2-results.csv), [summary](06_run/output/gap2-summary.json) |

- Outcomes: found 8/8. Filled: spec sheet 8/8 (2 recessed = `2268_CUBE6-Recessed-SpecSheet`, 6 others share `2267_CUBE6-SpecSheet`).
- Not counted: tunable-white pages also list a 0-10V dual-switch wiring diagram and switch spec (accessory documents, not the fixture's install guide). No certificate links; no og:image.
- 15 browser loads (6 first loads timed out at 60 s on domcontentloaded, 1 rendered empty), 0 blocks, about 10 min.
- Top gaps: (1) slow pages need `waitUntil: commit` + h1 wait; (2) one sheet covers 6 SKUs (family-level).
