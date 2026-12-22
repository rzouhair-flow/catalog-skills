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

## lighting run (fixed proxy lead + fixed proxy split), 2026-12-13
- Stages 01-05 pass, 06 pass (see each output/check.md). Bot tier open; pace 2 s (2.5 s after one 45 s timeout), tabs 2 -> 6.
- Discovery: family sitemap 611 + 445 accessory pages from 31 category listings (no sitemap) = 1056 product pages; 117 sitemap families on no listing.
- Outcomes: found 1056/1056. Per field: sku 1056, name 1056, description 1056, image 1056, spec sheet 1056, install 1031, IES 467, cert docs 0 (badges 503), catalog 0.
- catalog: 639 gap rows (miss_sku 629, miss_install 92); no by-host REF, so gaps filled is not countable per row; every page now has sku + spec, 1031 have install.
- Blocks 0. Time about 30 min (15:44-16:13 UTC) on 2 browsers.
- Top gaps: (1) certificates are badges only, no documents; (2) 144 families publish no IES zip; (3) 25 mounting accessories (mostly ST- rods) publish no install guide.
