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

- Stages: 01-05 pass, 06 pass (`uv run python _tools/gate.py --status manufacturers/genledbrands.com`); 07-09 not run (not in lighting scope).
- Hosts and brands: genledbrands.com = Acolyte (306 pages) + AgiLight (131). WordPress + Yoast, Cloudflare, bot tier open.
- Discovery: product-sitemap 437 = WP REST product list 437 (0 diff); 21 categories (Legacy 169, RibbonLyte 56, Channel 43, ...);
  downloads listings 271 cards, all linking sitemap pages. No product outside the sitemap.
- Documents by type (page Downloads): spec sheet, installation guide, brochure (AgiLight), IES zip, info sheet, TM66, Declare label, channel matrix.
  No certificate documents.
- Capture: 437/437 pages, 0 blocks, about 19 min alone on p2 (coordinator: RAM tight, no splits).
- Outcomes: found 427, page_only 10. Per field: spec 426, install 277, IES 183, brochure 30, desc/image/name/sku/specs 437.
- catalog gaps (domain-queue row 129, no by-host REF): 203 gap rows (miss_sku 157, miss_install 100, miss_spec 12); gaps filled n/a (no REF keys).
- Top gaps: (1) no per-SKU part numbers: SKU = product name; ordering codes only inside spec sheets. (2) install guide not published on 160 pages (mostly drivers, power supplies, controllers, legacy). (3) no certificates published.
