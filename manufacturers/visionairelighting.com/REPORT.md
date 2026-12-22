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

## lighting run (fixed proxy lead + split-5 p5, 2026-12-13)
- Stage checks: 01-06 pass (`*/output/check.md`); 07-09 not run (not in lighting scope).
- Site: visionairelighting.com, catalog on Lighting Exchange lex-cms (`/lex-cms/product/<id>-<slug>`). No sitemap (all 404); 4 listing pages = 168 products = the site's own "Refine 168 Products". Collections (30) are subsets.
- Capture: same-origin fetch() in the host tab (SSR HTML = loaded page). Lead lines 0-119 (batches 000-005), split-5 lines 120-167 (res-501/502). 168/168 status 200, 0 blocks.
- Pace: 2 s gap, tabs 2 -> 6; one 30 s goto timeout and one 90 s fetch timeout (line 98) -> 2.5 s and 3 tabs; line 98 retried OK.
- Outcomes (`06_run/output/lighting-results.csv`, 168 URL keys): found 168. No REF (0 catalog gap rows): new 168, gaps filled 0.
- Fields filled (of 168): sku 168, name 168, description 168, image 168, spec sheet 168, IES 108, catalog/brochure/sell sheet 83, install guide 65, specs (attributes) 165, certificate 0.
- Document categories on pages: specsheets 168, photometry 108, brochures 82, BIM/CAD 72, install guides 65, sell sheets 20, options/accessories 7, colors/finishes 4.
- Certificates: not published (only unlabeled logo badge images, no documents).
- Update 2: dupcheck GATE PASS (0 repeated URL keys, 0 shared with other hosts); variant pages 0.
- Top gaps: (1) install guide missing on 103 pages (mostly accessories: VA arms, poles, adaptors); (2) no certificate documents; (3) no product-type category on the page (listing filters only).
- Feed ask: Visionaire / Lighting Exchange product export (series, spec, install, IES URLs) would replace page capture.
