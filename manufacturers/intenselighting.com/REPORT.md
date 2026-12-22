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

## lighting run (fixed proxy lead; capture p4 + p5), 2026-12-13
- Stages: 01 pass, 02 pass (185 lines: 8 family + 4 category + 173 models from sitemap-products.xml), 03-05 pass (lighting path), 06 pass.
- Proxies: p1 + p2 ERR_TIMED_OUT on this host only (D10, dropped); split-4 p4 lines 62-184, split-5 p5 lines 0-61; 0 blocks.
- Outcomes: found 183, page_only 2 (VX family page, illuminated-handrail category page), unavailable 0.
- Fields (185 lines): sku 173, name 185, description 181, image 173, spec 172, install 157, IES 155, catalog 31, certificate 0 (not published).
- Models by family (prefix): MX 68, Gravity 54, LC/LD 20, SD 15, V-Rail 7, SS 5, ICL 2, VX 2. Variant pages 0.
- Documents (/content/dam/intense/): spec sheets (series folders + product_specification/), instruction sheets (IS-*), IES zips,
  sell sheets + brochures (literature/), Revit files (skipped).
- Gaps: 1. listing pages are JS-built (no model links in HTML): family by model prefix; 2. ss-ezr has no spec sheet;
  3. no certificates published.
- dupcheck intenselighting.com: 185 url keys, repeated 0, shared 0, GATE PASS.
