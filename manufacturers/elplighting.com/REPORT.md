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

## lighting run (fixed proxy, 2026-12-13)
- Host: www.elplighting.com (ELP = Engineered Lighting Products, Inc, El Monte CA). Bot tier open; robots open.
- Stages 01-06 pass. Discovery: product-sitemap 18 = /led-product-series listing 18 (identical). No REF (no catalog gap rows): all new.
- Products by category: Cove 5, Wall wash 4, Downlight 3, Exterior wet location 2, Downlight/wall wash 1, Indirect 1, Step/pathway 1, Video conference 1.
- Models: 86 = 47 family-table rows on the 18 pages + 39 legacy (discontinued) series with catalog-cut PDF only (/legacy-products).
- Outcomes: found 18/18. Fields: sku/name/description/image/spec 18, install 17 (LW LED: none published), IES 18 (95 of 96 listing zips
  matched by series code; "Download All" zip excluded), catalog 0, cert 0.
- Document types: Catalog Cut PDF (= spec sheet), Installation Instructions PDF, IES zips (shared listing page), BIM (ARCAT, external),
  6 brochures + 9 videos on /brochures-videos, 215 legacy IES zips (not attached: discontinued).
- Blocks: 0. Time: about 10 min for 01-06. Pages loaded: 18 product + 6 listing/doc pages.
- Top gaps: no certificates published; no per-product brochure; LW LED has no install guide.
- dupcheck: 18 url keys, repeated 0, shared 0, GATE PASS.
