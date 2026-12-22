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
- Stages: 01 pass (bot tier open) · 02 pass (393 = lex sitemap = listing "393 Products") · 03 pass (fetch = loaded page) · 04 pass · 05 pass 12/12 · 06 pass 393/393.
- Capture: fixed proxy only (no splits joined), 2000 ms, tabs 3 -> 6, 17:10-17:26 UTC (about 16 min), 0 blocks, 0 errors.
- Products by type: 393 LEX CMS pages (sconces, wall packs, pendants, ceiling, vanity, post tops, bollards, poles, options); 21 collections; 0 variant pages (same sku).
- Fields: sku 393, name 388 (5 with empty subtitle), description 393, image 393, spec sheet 393, install guide 177, IES 260, sell sheet (catalog) 72, certificate 0.
- Outcomes: found 393. catalog: 20 gap rows (all miss install); no by-host REF, so gaps filled is not keyed (n/a).
- Document types: Specsheets, Photometry (.ies), Install Guides, Colors & Finishes, Options & Accessories, BIM & CAD Files (.rfa), Sell Sheets.
- Top gaps: 1) install guide missing on 216/393 pages (not published there); 2) certificate files not published (UL/cUL in text only); 3) no category in page HTML (listing filter only).
