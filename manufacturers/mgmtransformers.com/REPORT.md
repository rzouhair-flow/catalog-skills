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

2026-12-12, about 18:22-18:24 UTC (about 3 min), playwright_proxy (CATALOG_PROXY_N=3), 1 tab. Blocks: 0 (2/2 pages 200). New workspace; 01-05 brief on the REF page.

| stage | check.md |
|---|---|
| 01_scope | pass |
| 02_discover | pass 1 url |
| 03-05 | pass flagged (1 REF page) |
| 06_run | pass 1/1 |

- REF rows: 1 (PDU Transformers, no_spec_sheet). Outcome: page_only 1.
- Filled: spec sheet 0/1, image 1. Page Documents tab = Corporate Flyer + Line Card only; the Document Library has no PDU sheet (data-center brochures named in evidence, not used).
- Top gaps: 1. engineered-to-order product, no per-product sheet published. 2. certifications only as FAQ text. 3. none else.
