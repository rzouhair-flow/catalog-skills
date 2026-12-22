# Report: thornlighting.com (Thorn)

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

## lighting run (TBD lead, fixed proxy, 2026-12-13)
- Stage checks: 01 pass, 02 pass 10224 urls, 03 pass, 04 pass, 05 pass 12/12, 06 pass 10224/10224 (07-09 not run).
- Host: www.thornlighting.com/en (Thorn, Zumtobel Group; Plone behind Cloudflare). Bot tier guarded (curl 403, browser clean).
  Pace 2 s per browser (user decision, every tier), tabs 2 -> 6; splits raised to 2.5-3 s after single 11-22 s loads; 0 429, 0 challenge, 0 blocks.
- Discovery: en sitemap 149 family + 10075 article pages (9612 unique SAP codes); 20 listings carry the same 149 families (0 diff);
  family article lists == sitemap (6/6 checked). Product finder (/filter/) robots-disallowed: not opened. Other locale sitemaps redirect to regional sites: out of scope.
- Outcomes (lighting-results.csv, one line per URL key): found 10175, unavailable 49 (404: PopPack_LED 41, Thames 4, Danube 2, Loire 2), not_found 0.
- Per field (lighting-summary.json): sku 10026 (SAP code on the page), name 10175, description 10141, image 10110, spec sheet 10175,
  install guide 9592, catalog/brochure 9224, IES 8544, certificate 8610 (CE/UKCA DoC, ENEC, RCM, DarkSky), CAD/Revit 9248. Models 9563 (models.csv).
- Variant pages: 881 pages share 418 SAP codes (same article under 2+ families/groups); kept, product key = (host, brand, sku).
- Robots: data sheet, photometric/combination datasheet, IES/LDT and family "as PDF" links sit under robots-disallowed /object/:
  recorded in spec_sheet_url / ies_url, never fetched. Install guides (/PDB/resources/manual/), brochures, certificates and images are under /PDB/ (allowed).
- Document types: data sheet (/object/PDF datasheet.aspx), installation instruction, maintenance/disassembly, brochure (teaser), DoC/certificates, IES/LDT, Revit, dimensional sketch (.wmf), ZPF/ULD/ROLF planning files.
- Time: 01-05 06:00-06:24 UTC, capture 06:24-07:50 UTC (about 90 min, 5 browsers). Blocks 0.
- Top gaps: (1) install guide missing on 434 article pages (none published on the page); (2) IES missing on 1482 (accessories, spares, controls: no photometry);
  (3) 4 retired article groups still in the sitemap (49 x 404).
- Feed: ask Thorn / Zumtobel Group for an article export (SAP code, data sheet, install guide, image URLs) to replace page capture next time.
