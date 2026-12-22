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

## lighting run (fixed proxy, 2026-12-13)
- Brand: Contrast Lighting (TBD row 105), Liteline brand; Shopify site contrastlighting.com. Not MERGED (no Liteline host queued).
- Stages 01-06 pass. Bot tier open: 1 load + 12 probe fetches + 12 capture fetches (6 HTML + 6 .js), all 200, 0 blocks, 2 s gap, 2 tabs. About 30 s capture.
- Products by category: Downlights 4 (OMNI, SOLIS, MANTA, MANTA MULTI), Accessories 2 (Vapor Barrier, New Construction Plates). Models 16 (10 Shopify SKUs + 6 accessory variant codes).
- Sitemap vs listing: collections list the same 6 handles; /fr/ = same products.
- Fields: sku 6/6, name 6/6, description 6/6 (meta, 320 chars), image 6/6, spec sheet 6/6 (12 PDFs), install 4/6 (5 PDFs). Not published: IES, certificate, catalog, spec tables; install for the 2 accessory lines.
- Outcomes: found 6. REF: none (TBD brand, all new). Gaps filled 0. Blocks 0.
- Document types: spec sheets ("Specification Sheet"), install guides ("Installation Instructions"); all on cdn.shopify.com.
- Top gaps: no IES files; no certificates; description meta truncated (full text in cached HTML).
- dupcheck: 6 url keys, repeated 0, shared 0, GATE PASS. Not committed.
