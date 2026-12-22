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

## lighting run (fixed proxy) - lead stages 01-05
- 01 pass (open tier), 02 pass 12 urls, 03 pass, 04 pass, 05 pass. 0 blocks. READY FOR SPLITS 12 (capture via 06_run/output/lighting-capture/drain.sh).

## lighting run (fixed proxy) - 06 capture and merge (2026-12-13)
- Coordinator: 12 pages, no splits; lead captured all 12 in 1 fetch batch (2 tabs, 2 s gap), about 30 s. 0 blocks.
- Products by category: sports lighting 6 (GameChanger Q-LED x2 incl. gallery, Universal Series x2, Pro Series), controls 4, poles 1, emergency 1, diagnostics 1 (12 URL keys).
- Models 7 (models.csv): Q-LED Control, ReQuest Unit, QCC, GameChanger Q-LED, Universal Series, Pro Series, MDS.
- Outcomes: found 12/12. Fields: name 12, description 10, image 5, spec/sales sheet 5 rows (4 unique PDFs). Install, IES, certificate, catalog, SKU: not published.
- Sitemap vs listing: menu is a subset of sitemap; 5 product pages sitemap-only. robots-listed /index.php/ sitemaps all 404 (Yoast /sitemap_index.xml works).
- Document types: sales sheets only (4 PDFs) + footer privacy policy (excluded).
- Images: 6 pages state only a site-wide slideshow + 40x40 sidebar thumb, left empty (no product image stated).
- Top gaps: 1) no install guides published, 2) no SKUs (product lines only), 3) Pro Series / poles / emergency have no sheet. Feed ask: Qualite sales-sheet + install list.
- dupcheck qualite.com: 12 url keys, repeated 0, shared 0, GATE PASS.
