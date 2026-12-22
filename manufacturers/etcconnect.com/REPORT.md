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

## lighting run (fixed proxy, lead + split-2 on p2), 2026-12-13 13:16-13:53 UTC

- Stages: 01-05 pass, 06 pass (see each `output/check.md`). No by-host REF: full-site run; catalog gaps from domain-queue.csv row 65
  (526 rows, brand "ETC Architectural": miss_install 526, miss_image 274, miss_sku 265, miss_spec 31, miss_descr 3).
- Discovery: Sitemap.xml 3667 URLs, 1840 under /products/ -> 456 product folders (features / documentation / tech-specs tabs) + 55 single pages + 51 listing roots = 962 lines.
  Listing vs sitemap: captured pages link 41 more product folders absent from the sitemap: 28 live (High End Systems SolaFrame 750/1000/3000, SolaHyBeam 1000/3000, Quad, Hog 5, Element 2, ...),
  9 dead (404), 3 redirect into captured Pharos folders, 1 retried after a timeout.
- Products: 540 lines in `06_run/output/lighting-results.csv` (= products.csv), 461 unique names, 76 variant pages (same product under architectural- and entertainment- paths, or legacy copies). models.csv: header only (no order codes on pages).
  By category: architectural-systems 90, legacy/architectural-systems 49, rigging-systems 47, commercial-lighting 38, legacy/console 37, entertainment-fixtures 35, consoles 30, others 214.
- Outcomes: found 538, page_only 2 (rigging video, spinners), unavailable 0, not_found 0.
- Fields filled (of 540): name 537, description 420, image 467, spec sheet 431, install guide 307, catalog/brochure 316, IES 63, certificate 261. SKU 0 (not published on pages).
- Document types (documentation.aspx, typed list): Datasheets, Product Specs, Manuals (install/setup guides), Photometry Files, CE Compliance (DofC, ATM), Product Catalog, Design Guides,
  Drawing Blocks US/EU, Standard Drawings, Release Notes. All under /WorkArea/DownloadAsset.aspx?id=N (robots Disallow): links recorded, never opened.
- Pace: 2 s start, 2-6 tabs; 9 fetch timeouts (60 s, heavy documentation pages) at 2 s / 6 tabs -> 2.5 s, 3 s, 3.5 s with 2 tabs; all retried OK. Blocks 0.
- Top 3 gaps: (1) SKU / order codes only inside datasheet PDFs (not fetched: robots); (2) install guides on 307/540 (docs-less product lines and legacy items publish none);
  (3) no by-host REF, so per-catalog-row gaps filled are not computed: match catalog "ETC Architectural" names to products.csv names next.
DONE etcconnect.com: 540 products (new 540, gaps filled n/a: no by-host REF; install 307, image 467, spec 431), 0 blocks
