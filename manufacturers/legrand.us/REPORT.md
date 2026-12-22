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

## lighting run (fixed proxy, 2026-12-13 11:22-11:53 UTC)

- Stage checks: 01 pass (bot tier guarded: Akamai, no challenge) | 02 pass (Wattstopper brand-facet listing 354 + capped-sitemap extras 181 + variant links 334 + 57 = 926 lines) | 03/04/05 pass (12/12) | 06 pass 923 pages.
- Browsers: lead p2 (lines 0-269, 680-925), split-5 p5 (270-679). Gap 2 s per browser, tabs 2 -> 6. 0 blocks, 0 x 401/403/429.
- Outcomes: 923 found (1 line per URL key; dupcheck GATE PASS: 923 keys, 0 repeated, 0 shared). 3 Vantage pages dropped (not the gap brand).
- Fields: sku 923, name 923, description 922, image 923, spec sheet (Cutsheet) 923, install 804, certificate (PEP) 142, catalog/brochure 65, specs table 923; IES not published (controls).
- Products by category: occupancy/vacancy sensors 313, DLM 275, lighting control panels 107, wireless 57, sensors and timers 54, power packs 33, wallbox 32, services 19, other 33.
- Resource types on pages: CAD Drawings 3871, Supporting Document 2180, Cutsheet 1746, Installation Instructions 1231, User Guides 285, BIM 251, PEP 165, White Papers 130, Guide Specs 105, Case Studies 97, Brochure 65, Sell Sheet 45.
- Sitemap vs listing: product sitemap capped at 1024 URLs for the whole site (249 lighting controls); listing found 398 the sitemap lacks; product-page variant links found 391 more.
- catalog match: no REF file and catalog-gaps.csv holds counts only (411 gap rows: descr 255, image 257, spec 7, install 406, sku 1), so rows are not matched one by one. The 923 pages cover more than the 486 catalog WattStopper rows; install is published on 804/923 (87%) pages.
- Top gaps: 1) catalog gap rows need product_url/SKU export to count exact fills; 2) install guide absent on 119 pages (cables, services, accessories); 3) certificates only as PEP (UL listing only in spec table).
- Capture note: batches ran from the capture fn stored on the stash tab (lg-store*.js) to keep MCP calls short; same code as capture.js.
