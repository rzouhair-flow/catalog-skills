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
- Stages: 01-05 pass (4 probe pages = whole site); 06 pass 4/4 (batches 000 + 001, same-origin fetch, 2 s, 1-2 tabs); dupcheck GATE PASS.
- Products by category: LED Recessed Downlight 2 (Mark V, Lutron-ready RD-LED-1x4000-LC-40-VERT), LED Uplight 1 (flite / flite-Pak), LED Accent 1 (SA / SAM).
- Models: 51 (40 Mark V RD/PD/BD-LED, 7 PAL, 3 SA/SAM, 1 Lutron); 1 model on 2 pages (variant page).
- Outcomes: found 4/4, all new (no catalog rows, no REF). Per field: sku 4, name 4, description 4, image 4, spec sheet 4 (51 PDFs), IES 2 (23 files), specs 4; install 0, catalog 0, cert 0 (not published).
- Sitemap vs listing: listings and /category/fixtures/* link no products; products only from post-sitemap (3) + page-sitemap (1); WP REST category counts agree.
- Document types: per-model spec sheets (PDF), IES photometry. No install guides, manuals, certificates or brochures on the site.
- Time: about 25 min. Blocks: 0.
- Top gaps: (1) install guides not published (ask Rambusch for a feed); (2) Lutron page og:image on Bluehost staging host (used content image); (3) Mark V spec block shows one tab's text only.
