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

## lighting run (fixed proxy lead, 2026-12-13)
- Stages: 01-05 pass (see each check.md); 06 pass 16688/16688; 07-09 not run.
- Discovery: site index carried by the family pages (140 families, 1,228 products, 16,688 COM articles) vs sitemap 82 family slugs;
  article pages /com-en/products/product_popup.html?<article no> (JS-built, captured by goto, images/fonts not loaded).
- Products by type: luminaires 7,961, spotlights 2,691, trunking 1,356, optics 1,037, emergency 1,030 (+248 with emergency unit),
  electrical 872, mounting 699, mechanical 361, other 433. Models (products = article groups): 967 with captured articles.
- Per field (16,688): sku 16,688, name 16,688, spec sheet 16,688 (generated data sheets under /object/: robots Disallow, recorded only),
  description 16,674 (article type + product name + product bullets), image 16,360 (328 articles publish no picture),
  IES/LDT 12,473, catalog/brochure 2,244, install instruction 2,165, certificate (CE/UKCA declaration) 1,143, CAD 935.
- Outcomes: found 16,688. REF: none (no catalog gap rows); all products new.
- Browsers: p1 (lead) + p2 for the whole run; p3, p4, p5 dropped as too slow (D10: 30-100 s per page via those proxies, not a site block).
- Pace: p1 6 tabs, gap 2.0 s -> 6.5 s in 0.5 s steps (D15) on single goto timeouts (~1 per 300 pages, independent of gap; every
  one loaded on retry). Time 06:16-13:45 UTC.
- Blocks: 0 (Cloudflare present, never challenged).
- Top gaps: 1) install instructions only on 13% of articles (published per product, mostly luminaires); 2) spec sheets are
  generated /object/PDF/Datasheet.aspx links (robots Disallow: never fetched, so not verified as PDFs); 3) retired articles: the
  site index still lists some (split-5 note), popup pages load but show limited downloads.
- Document types: data sheet (article, photometric, combination, family), installation instruction (/PDB/Ressource/manual/),
  brochure (/PDB/Ressource/teaser/), CE/UKCA declaration (/PDB/CertPDF/), LDT/IES (/object/LFC/), 2D/3D CAD + Revit (/PDB/Ressource/CAD/).
