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

## lighting run (fixed proxy lead + fixed proxy split, 2026-12-13)
- Stages: 01-05 pass (see each check.md); 06 pass 113/113 (lead p1 lines 0-11 batch 000, split-5 p5 lines 12-112 batches 001-004, tabs 2 -> 5 -> 6, fetch, 2 s gap, tier open; 113 x 200, 0 soft 404, 0 blocks; sku 113, name 113, description 113, image 113, spec 113, install 87, catalog 19, IES 47, cert 0 (not published as documents), ETIM 0 (not published); discontinued 6; variant pages 6 (TUF-NM, Invisilite, EZ2 Canopy x2 URLs each, kept); dupcheck GATE PASS)
- Products by category: Battery units 30, Pictogram signs 28, Remote fixtures 19, Exit and bilingual signs 16, Sortie signs 6, Inverters and central battery systems 6, Options and accessories 5, Monitoring systems 3.
- Models: pages state series only (ordering codes in the Technical information PDFs); models.csv header only.
- REF outcomes: no REF file; all 113 products new, outcome found 113.
- Sitemap vs listing: product-sitemap.xml EN = all-products listing = 113; 0 differences. FR pages excluded. 15 series also on www.lumacell.ca (other brand, separate product key).
- Document types: Specifications, Instructions, Flyers, Photometry (readylite.com/photometric/*.htm + IES), Videos, Other (Revit zips; Ultima+ IES).
- Blocks: 0. Top gaps: install guide missing on 26 pages; no certificate documents (approvals = logos); IES on 47/113 only.
