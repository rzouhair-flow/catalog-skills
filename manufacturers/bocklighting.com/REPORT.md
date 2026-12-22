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
- Stages: 01-05 pass (see each check.md); 06 pass: 472/472 pages (427 products + 36 category + 9 collection listings), 0 blocks.
- Browsers: 2 (p2 lead: lines 0-239 and hand-off 416-471; p3 split-3: 240-415). Same-origin fetch, 2 s gap, 2-6 tabs. ~21 min wall.
- Outcomes: found 427 / 427. Per field: name 427, description 427, image 404, sku 237 (JSON-LD), spec 239 (25 from unlabelled staticPdfs),
  IES 88, install 10 (5 from the /install-instructions hub by kit token / product name), catalog 3, cert 0 (not published).
- Models: 2886 configurator part codes (2435 unique) in models.csv.
- Categories (top): Pendant 81, Mounting 49, Decorative Reflectors 36, HQ Drawings 33, Wall Sconce 26, Custom Goosenecks 19.
- Sitemap vs listings: 1 linked page not in products.xml (/products/w-cipresso); 0 alias pages; 0 variant pages.
- Documents: specPdf (spec), staticPdfs (install/assembly, brochures, unlabelled sheets), IES (.ies), Revit .rfa (BIM beta), photometric PDFs.
- catalog gaps (no by-host REF; domain-queue row 68: 1491 gap rows): gaps filled per catalog row not computed.
- Top 3 gaps: (1) install guides: 10/427; Bock publishes 22 kit-level PDFs on /install-instructions, not per product; ask for a feed.
  (2) sku: 190 pages carry no JSON-LD sku (accessories/HQ drawings; part codes are in models.csv). (3) cert: not published.
DONE bocklighting.com: 427 products (new 427, gaps filled n/a: no by-host REF vs 1491 catalog gap rows), 0 blocks
