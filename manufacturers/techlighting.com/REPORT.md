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

## lighting run (fixed proxy, TBD lead, 2026-12-13)
- 01 pass (bot tier open; Visual Comfort & Co. brand, www only) · 02 pass 1,228 URLs (sitemap 959 + listings 269) · 03 pass flagged sku series · 04 pass · 05 pass flagged sku series (12/12).
- Captured so far: 46 pages (03 sample 30 + 04/05 14 + 2 retries), 0 blocks, 2 timeouts at 45 s (retried ok; timeout now 90 s, gap 2.5 s).
- Field rates on 44 pages: spec 44/44, install 43/44, image 44/44, description 44/44, IES 26/44, catalog 1/44, certificate 0 (not published).
- Models: `<meta name="skus">` lists every orderable part number (1-336 per page) -> models.csv at merge.
- Split: lighting-ref-urls.txt 1,228 lines, 1,184 left; capture.js + drain.sh in 06_run/output/lighting-capture/.
- Lead range 0-306 captured 2026-12-13 07:15 (346 res records in lighting-capture/, 0 blocks; 7 timeouts at 45-90 s, all retried ok). Splits: p2 307-613, p4 (split-4), p5 614-1227; 295 lines left host-wide at 07:15.
- Hand-off 1001-1074 + 1151-1227 captured 07:25 (143 lines + 1 recapture: sed \u escape mangled 'Pre-Bent-90°' URL, drain.sh build now ensure_ascii=False). 45 sitemap-only lines answer 200 with h1 'Page Not Found' (soft 404) -> unavailable.

## lighting (merge, 2026-12-13)
- Stages: 01 pass (bot tier open) · 02 pass 1,228 URLs (sitemap 959 + listings 269) · 03 pass flagged sku series · 04 pass · 05 pass flagged sku series 12/12 · 06 pass 1,228/1,228.
- Capture: 5 folders (lead p3, split-2 p2, split-4 p4, split-5 p5 + hand-offs), 1,255 res records -> 1,228 URL keys, in-tab fetch, gap 2-2.5 s, tabs 2-6, 0 blocks; ~12 fetch timeouts (45-90 s, slow IIS server), all retried ok.
- Outcomes: found 1,184 · unavailable 44 (soft 404 'Page Not Found', stale 2022 sitemap) · not_found 0. TBD brand: no catalog REF rows, so new 1,184, gaps filled 0.
- Fields (of 1,184): sku 1,184 (series code; 25,754 part numbers in models.csv), image 1,184, description 1,183, spec sheet 1,183, install guide 1,019, IES 690, catalog/brochure 89, certificate 0 (not published).
- Products by category (top): Chandeliers 198, Line-Voltage-Pendants 147, Wall-Collection 129, Outdoor-Wall-Sconces 82, Flush-Mounts 69, Accessories 56, Bath-Collection 53, Monorail 51.
- Documents: Spec Sheet (/Products/Pdf?productId= server PDF), Instructions (OpenPdf ?type=i), IES zip, Revit/SketchUp/CAD zips, Brochure; line catalogs on /Media/OnlineCatalog (11).
- Variant pages: 70 series codes on 174 URLs (one product listed under 2 categories), kept.
- Dupcheck: GATE PASS (repeated 0, shared 0). Outputs: 06_run/output/lighting-results.csv, products.csv, models.csv, lighting-summary.json; merge script lighting-capture/merge.py.
- Top gaps: certificate not published; install guide missing on 165 pages (accessories/hardware); IES only on luminaires.
