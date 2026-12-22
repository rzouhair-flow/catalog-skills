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

## lighting run (fixed proxy), 2026-12-13
- catalog host intelligentlightingcontrols.com is parked (GoDaddy for-sale lander). ILC's live site = www.ilc-usa.com (Cooper Lighting,
  a Signify business). Captured there; ilc-usa.com is not in the queue (not MERGED).
- Stages 01-06 pass (check.md each). Bot tier open; 0 blocks; ~8 min of capture, all fetch-based on 1 browser (coordinator: no splits).
- Discovery: sitemap 1,018 URLs (790 /resources/ docs, 184 root pages) vs 41 listings (411 teasers -> 167 products); 171 list URLs.
- Products 168 (148 unique models, 11 variant pages), models 251. Outcomes: found 158, page_only 10.
- Filled per field: sku 159, description 166, image 165, spec 156, install 79, catalog 8, IES 0, cert 0.
- Document groups on product pages: Cutsheets (spec), Installation Guides + Wiring Diagrams (install), Technical Bulletins, User Manuals,
  Software Downloads, Specification Tools, Product Details (docs); brochures by title (catalog).
- Top gaps: (1) install published on 79/168 only (sensors and wireless parts carry a cutsheet only); (2) IES and certificates not
  published; (3) 9 pages have no model (software, switch stations): sku blank.
- catalog gap rows (16, all miss_install) cannot be mapped without a by-host REF; their stored URLs point at the parked domain.
