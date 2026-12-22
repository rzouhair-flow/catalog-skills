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

## lighting run (fixed proxy)
- 01-05 pass, 06 pass (lead only: 57 lines < 60, coordinator said capture alone). Time: about 20 min (13:43-14:03 UTC 2026-12-13).
- Discovery: product-sitemap 54 URLs = listing/menu set, plus 3 menu-only URLs that redirect to listed pages (evl2-series-40a-max ->
  40a1-max, ic48a-adv48a-pos -> evl2-series-48a-max, ped-signal-dil-dp-16 -> dil-dp-16x18). 54 product pages.
- Products by category: outdoor lighting 28 (VersaTEK 9, GreenCobra incl. ComfortView 5, KarbonCobra 5, Arieta 3, Eseta 2, SafeGuard 2, Colonial 2),
  traffic signal 9, pedestrian signal 7, railroad signal 5, EV charger 3, LEOLink IoT 2. Models: 95 (series codes + doc sub-folder variants).
- Outcomes: found 54/54. Filled: sku 53 (series code from h1; Power Off Indicator states none), description 54, image 54, spec 54,
  install 43, catalog 45, IES 28 (all lighting pages), cert 0.
- Document types (WP File Download library per product): spec sheets (+ legacy / EOL spec folders), installation guides, brochures /
  sell sheets, IES zip folders, drawings, warranty, terms of sale.
- Blocks: 0 (Cloudflare CDN, no challenge; fetch 200 on every page and admin-ajax call).
- Top 3 gaps: (1) install not published on 11 pages (LEOLink IoT 2, EVL2 3, railroad 5, PV ball 1); (2) no per-SKU part numbers on the
  site (ordering codes only inside spec PDFs; catalog has 193 rows vs 54 pages); (3) no certificates published.
