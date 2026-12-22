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

## lighting (TBD lead, fixed proxy, 2026-12-13)
- TBD lookup: ConTech Lighting -> contechlighting.com (Leviton brand; old leviton.com/content/contechlighting/* 301 here). Evidence runs/lighting-gaps-2026-12-13/by-host/TBD-contech-lighting.md. Not MERGED (leviton.com sitemaps hold no ConTech pages).
- Stages: 01 pass; 02 pass 598 urls; 03 pass flagged: sku series; 04 pass; 05 pass flagged: sku series (12/12 pages, proven fields 12/12, values 12/12 ok).
- Discovery: sitemap-products.xml 598 product pages; sitemap.xml 104 pages (64 category listings, 9 landing). Listings are a Coveo Atomic finder (shadow DOM): server HTML has menu links only; LED Track finder 41/41 in the sitemap; sitemap vs listing: 0 added.
- Capture: in-tab same-origin fetch (server HTML holds every section), 2000 ms gap per browser, tabs 2 -> 6. Lead p5 lines 0-299 (303 pages incl. 03/04/05 samples), split-3 and split-4 the rest. D10: proxies 1 and 2 could not reach contechlighting.com (net::ERR_TIMED_OUT x3, other sites fine): dropped, 0 pages; their lines re-split (200-299 to p5).
- Results (06_run/output): lighting-results.csv 598 lines (found 584, page_only 14: lenses/filters/sockets/lamps/kits without documents), products.csv 598, models.csv 604 (printed codes; "LA-8, LA-8A" style pages split), lighting-summary.json.
- Fields present (598): sku 598, description 597, image 597, spec sheet 584, install 324, IES 212, specs 556, category 316 (breadcrumb only on part of pages), catalog/brochure 20, certificate 2 (IP Ratings and UL Listings PDF).
- New 598, gaps filled 0 (TBD brand, no catalog rows). Variant pages (same printed code on 2+ URLs): 8 codes, kept.
- Blocks 0. dupcheck: 598 url keys, repeated 0, shared 0, GATE PASS.
- Not published: certificates (listings as spec text 'Listings : cULus'), catalogs on product pages (on /support/literature); feed request to Leviton/ConTech would replace page capture.
- Top gaps: (1) Coveo finder not readable without its API (declined) -> sitemap is the list; (2) playbook steps chain, no alternatives (one selector list); (3) same Leviton AEM template probably on leviton.com (rank 61): reuse this playbook/capture.js there.
