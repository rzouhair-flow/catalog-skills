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

## lighting run (fixed proxy, 2026-12-13) - lead, stages 01-05
- 01 pass: bot tier open (Cloudflare CDN, no challenge); robots open; no REF rows (all new).
- 02 pass: 619 product pages (sitemaps) = lighting-ref-urls.txt; 602 linked from 167 listing pages, 0 listing-only.
- 03-05 pass: fetch capture; check-12 12/12 200, 0 blocks. IES and certificate documents not published (CE/UL text only).
- Split: READY FOR SPLITS 619 (lines 12-618 remain, 607 pages).
- Ask-for-feed: request a Bocci product export (SKU, spec, install, image) via the rep firm.

## lighting run (fixed proxy, 2026-12-13) - capture + merge
- 06 pass: 619/619 product pages 200 (same-origin fetch, gap 2 s, tabs 2->6), 0 blocks. Lead lines 0-329 + hand-off 550-618; split-2 (p2) 330-549.
- Merge: build-results.py over 23 res files -> lighting-results.csv 619 lines (619 url keys, 0 repeats), products.csv 619, models.csv 671; dupcheck GATE PASS.
- Fields filled: name/sku/image 619, description 592, spec sheet 601, install 527, catalog (overview/viewbook) 534, product details text 509, certifications text 473, 3D files 507.
- Products by category (h3): Random 137, Stem 91, Sculptural Cable 79, Editions 70, Armature 44, Wall and Ceiling 33, Cluster 30, Cluster Column 30, Copper 29, Parts 29, other 47.
- Sitemap vs listing: 619 sitemap pages, 602 linked from 167 listings, 0 listing-only.
- Document types: product / canopy / lamp / power-supply spec, install + pendant instructions, length measuring guide, 3D zip, series overview, viewbook.
- Top gaps: IES not published; certificate documents not published (text only); no description on stem/armature pages. Ask Bocci for a feed.
- Time: ~45 min (10:30-11:15 UTC). Not committed.
