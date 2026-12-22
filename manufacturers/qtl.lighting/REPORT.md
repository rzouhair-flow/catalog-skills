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

## lighting run (fixed proxy lead + split-4 p4 + split-5 p5, 2026-12-13)
- Brand: Q-Tran (TBD row 107). Given host q-tran.com redirects to www.qtl.lighting ("QTL (Q-Tran, Inc.)", Milford CT): workspace qtl.lighting. Not MERGED.
- Stages 01-06 pass. Bot tier guarded: Cloudflare 403 to curl; browser fetch 713 pages + 24 probes all 200, 0 challenge, 0 blocks; 2 s gap, tabs 2->6. About 20 min capture (lead 08:51-09:12 UTC).
- Products (425) by category: Exterior & Landscape 113, Power Supplies 95, Rigid LED Fixtures 86, LED Light Strips 39, Flexible Architectural 27, Accessories 23, Extrusions & Profiles 14, LED Sheets 4, Line Voltage 2, other/blank 22. Models 425 (h1 model codes).
- Sitemap vs listing: sitemap 662 /products/ URLs (425 products + 237 family/category/other); family-page ItemLists name 51 more URLs, all redirect aliases (?cat=) of sitemap products: 0 missing products.
- Fields: sku 425, name 425, description 425, image 425, spec sheet 425, install 337 (EN, Spanish on most), catalog (brochure / master ordering guide) 424, IES 167 (zip), specs table 420, cert documents 0 (certifications are spec text).
- Document types: spec sheets (SPEC_SHEET/), master ordering guides, ordering resources, install (INSTALL/, ESPANOL-INSTALL/), photometric PDFs, color data, IES zips, 2D CAD / Revit zips, brochures (/brochures/Files/), sustainability (LEED/WELL, EPD, Declare labels, recycling).
- Outcomes: found 425. REF: none (TBD brand, all new). Gaps filled 0. Blocks 0.
- Top gaps: no certificate documents; install missing on EXCELSIOR landscape pages (88); SKU = model name only (full part numbers live in ordering guides).
- dupcheck: 425 url keys, repeated 0, shared 0, GATE PASS. Not committed.
