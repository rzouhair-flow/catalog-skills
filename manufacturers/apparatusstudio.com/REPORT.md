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
- Stages: 01-05 pass (see each check.md); 06 pass: 175/175 pages 200 (fetch in host tab, 2 s gap, tabs 2 -> 6), 0 blocks, about 9 min.
- Products by category (175 lighting of 255 store products): Chandelier 51, Pendant 42, Wall Sconce 36, Flush Mount 25, Table Lamp 7,
  Floor Lamp 6, Lighting System 4, Lighting 4. In-stock pages 38, made-to-order (pip-) 137. Non-lighting 80 out of scope.
- Models: 43 variant SKUs (JSON-LD offers) on 32 in-stock pages; pip- pages carry no SKU.
- Sitemap vs listing: sitemap_products_1 255 = /products.json 255 (0 diff).
- Document types: tear sheet PDF (/cdn/shop/files/APPARATUS_2026_<NAME>.pdf) only. Outcomes: found 175. REF: none (no catalog gap rows).
- Fields filled: name/desc/image 175, spec 172, sku 32, install 0, IES 0, catalog 0, cert 0.
- Top gaps: 1) install guides not published (ask Apparatus); 2) no IES/photometry; 3) no SKUs on made-to-order pages.
