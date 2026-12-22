# Report: schonbek.com (Schonbek)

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
TBD brand Schonbek -> schonbek.com (own WordPress site, WAC Group; waclighting.com holds 0 Schonbek pages). 2026-12-13, lead p3 + splits p1, p2, p4, p5.

| Stage | check.md |
|---|---|
| 01 | pass (bot tier guarded: Cloudflare, no challenge) |
| 02 | pass 1240 urls (2 product sitemaps; 12 category listings = 899 slugs, 0 added) |
| 03 | pass sample 30 |
| 04 | pass (learned 6, replay clean) |
| 05 | pass 12/12 sku/name/description/category/image/specs/spec_sheet/installation; values 12/12 ok |
| 06 | pass 1240/1240 from browser cache, 0 unmatched |

- Capture: in-page fetch from a tab parked on /robots.txt (`lighting-capture/capture.js`, `drain.sh`). Pages: lead 381, split-1 246, split-2 247, split-4 181, split-5 185 = 1,240. Gap 5 s, then 2 s (user decision), 2.5 s for one batch after slow loads; tabs 2 -> 6. Blocks 0. Capture 05:53-06:38 UTC.
- Outcomes (`lighting-summary.json`): found 1,238, page_only 2 (empty product pages). New 1,240, gaps filled 0 (no REF rows).
- Field coverage (1,240): name 1,240, description 1,222, image 1,238, sku 1,231, spec sheet 1,231, install guide 1,210, line drawing 507, IES 311, certificate document 0, per-product catalog 0.
- Models: 1,231 (`models.csv`), of which 323 International 220V variants (code + 'E', label stripped); 16 variant pages share a SKU.
- Categories: Chandelier 335, Pendant 234, Wall Sconce 209, Multi-Light Pendant 96, Flush Mount 86, Mini Pendant 67, Semi-Flush Mount 56, Bath Vanity & Wall Light 45, other 112.
- Document types: spec sheet (php generator /downloads/specsheet/<template>.php?ppid=N, or S3 SPECSHEET_PDF), instruction sheet (INST_SHEET pdf), line drawing (jpg), IES zip, dimming report pdf, Revit (smart fans).
- Sitemap vs listing: 1,239 sitemap slugs + chatter-2 (engine); 341 sitemap pages are on no listing (kept).
- Top 3 gaps: (1) engine rung-1 replay drops pages that 301 to /products/?product=<slug>; (2) Update 2 URL key would collapse all final URLs to /products (keyed on the sitemap URL instead); (3) heavy home page stalls in-page fetch (park on robots.txt). See skill-gaps.md.
