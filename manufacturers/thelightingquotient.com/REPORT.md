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

## lighting run (fixed proxy) - 2026-12-13, brand Elliptipar on thelightingquotient.com
- Stages 01-05 pass, 06 pass. Bot tier open. Time about 10 min (17:50-18:02 UTC). Blocks 0.
- Discovery: sitemap 60 locs (3 product pages); listing via Meilisearch index brand=elliptipar = 74 products (71 listing-only).
- Products: 74 (new 74, gaps filled 0: no REF rows for this host). Models: not stated.
- Per field: name 74, sku 74, description 74, image 74, spec sheet 74, install guide 65, IES 72, catalog/sell sheet 49, LM-79 69, CAD 66, certificate 0, ETIM 0.
- Document types: Data Sheet (spec), Installation Files (MA-xxxx PDFs), IES Files, LM-79 Files, CAD Files, Product Fact Sheets (sell sheet, scaled perf table, TM-30 zip).
- Top gaps: install missing on 9 (S206 S157 S159 S311 artZi S110 S324 S421 S301); certificates not published; no ETIM.
