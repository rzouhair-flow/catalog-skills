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
- Stage checks: 01-05 pass, 06 pass (see each `output/check.md`). Full-site discovery (no by-host REF).
- Products by category (Store API): Pendants 51, Outdoor 22, Spots 23, Cove 21, Ceiling & Surface 20, Wall 12, Track & Cable 10 = 159.
- Sitemap vs listing: product-sitemap1 159 == Store API 159 (0 / 0 difference); page-sitemap series/flip-book/e-blast pages hold no extra products.
- Document types on product pages: Spec Sheets 239, Installation Instructions 199 (incl. 36 accessory), IES Files 128, TM30 70, Revit 20,
  WEP cleaning guide 26, junction box cover 87 (accessory). Certificates and per-product brochures: not published.
- Outcomes: found 157, page_only 2 (no docs block). Filled: sku 152, description 159, image 159, spec 157, install 99, IES 103.
- catalog gaps (71 rows: install 60, sku 28, spec 2): gaps filled n/a without REF; install now on 99/159 pages, sku on 152/159.
- Time: about 12 min (discovery 2 min, capture 159 pages about 8 min), blocks 0.
- Top gaps: install guide absent on 60/159 pages; 7 products without SKU in the Store API; no certificates published.
