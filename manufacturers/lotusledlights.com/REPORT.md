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
- Stages: 01 pass (bot tier guarded: Cloudflare 403 on plain HTTP, no browser challenge), 02 pass (367 /product/ pages from product-sitemap),
  03-05 pass (lean, browser), 06 pass (367/367, 0 blocks). Time about 55 min (15:50-16:47 UTC), capture about 14 min.
- Products by category: 21 product categories (sitemap); every page states one .sku (366 distinct; LBL-COB-TW5CCT-IP20 on 2 pages).
- Outcomes: found 114 (install guide), page_only 253 (no install guide published: drivers, plates, cables, tapes, most accessories).
- Fields: sku 367, name 367, description 367, image 367, spec sheet 367, install 114 (58 distinct PDFs), sell sheet 84, IES 223, certificates 0 (not published).
- catalog gap: miss_install 334 (no by-host REF; no row mapping). Blocks: 0. Pace 2 s, 2.5 s after 3 timeouts; tabs 2->6.
- Document types: Spec Sheet <SKU>, Installation Instructions / Installation Sheet, Sell/Sales Sheet, photometric PDF + IES per CCT, Spectrum Test, 3D viewer, accessory driver spec sheets.
- Top gaps: 1) install guides absent on 253 pages (site-wide Installation Videos page only); 2) certificates not published; 3) site search closed by robots (?s=, /search/), so sitemap is the only discovery source (21 category listings not compared page by page).
