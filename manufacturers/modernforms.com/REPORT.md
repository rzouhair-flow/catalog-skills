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

## lighting run (fixed proxy, lead; split-4 on fixed proxy)
- Stages: 01-05 pass (see each check.md); 06 pass: 717/717 lines (691 product pages + 26 category listings), 14:58-15:33 UTC (~35 min), 0 blocks.
- Products 691 (all new: no by-host REF; catalog row 121 = 690 rows, 690 gap). Outcomes: found 691. Models (configurator table) 918; variant pages (same sku, several URLs) 13.
- Per-field filled: sku 683 (doc file stem), description 684, image 691, spec sheet 664, install guide 662, IES 622, cert 68 (FTC energy labels, fans), catalog 0 (not published).
- Listing vs sitemap: page 1 of 26 listings links 0 products outside product-sitemap (14 listings have /page/2/, not followed; WP core sitemap is complete).
- Pace: 2-3 s gap, 2-6 tabs; 3 timeouts at 6 tabs (batch 003) retried clean; loads 2-50 s.
- Top gaps: (1) lights spec sheet only as /dynamic-specsheet/?ppid=..&v=<hash> (may expire; ask WAC for static PDFs); (2) ~29 pages publish no install guide (accessories, some fans e.g. Aloft, Orb); (3) UL/ETL certificates not published (logos only).
- Notes: /product/elf/ serves "Vox 38"; 3 check-batch listing pages loaded twice (skill-gaps.md).
