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

## lighting run (fixed proxy) - lead + merge, 2026-12-13
- stage checks: 01 pass (bot tier open), 02 pass 25,175 urls (EN: 859 line pages + 24,316 article pages), 03 pass 3/3, 04 pass, 05 pass 24/24, 06 pass 25174/25175.
- capture: same-origin fetch + DOMParser in the deltalight.com tab, gap 2 s (2.5 s for 2 retry batches), 4-6 tabs, 0 blocks. 200 pages by browser: p2 10,903 (incl. hand-offs 14600-16799, 19561-20999, 22540-25174, 121-line sweep), p1 8,577, p3 3,007, p4 1,499, p5 1,188 (p3-p5 dropped D10). 290 network fetch errors (st 0) and 2 x 500 retried; 1 URL 500 twice = unavailable.
- results (lighting-results.csv, one line per URL key, dupcheck GATE PASS): 25,175 URL keys = 859 lines + 24,316 articles (found 25,174, unavailable 1); models.csv 20,148 rows from line JSON.
- per-field filled: name 25,174, image 25,174, description 24,964 (tagline + spec table), sku 24,314 articles (page 23,113, line JSON 131, technical line list card 1,070), spec_sheet 24,252, install 22,940, IES 22,359, cert (EPD) 9,805, catalog 67.
- sku fix at merge: technical/* lines have no subFamily JSON and their articles no sku div; sku read from the 13 technical line pages' list cards (title, sku, url) -> lighting-capture/tech-skus.json (13 extra loads).
- not published on EN: marketing description, certificates other than EPD. en-us site: line pages only, articles 404 (feed request in skill-gaps.md).
- REF: none (TBD brand, no by-host json); new 25,174, gaps filled 0.
