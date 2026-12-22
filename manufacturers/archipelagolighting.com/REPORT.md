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
- Stages: 01 pass (bot tier open) · 02 pass (sitemap 216 URLs -> 174 pages + 8 listing-only) · 03 pass (fetch == DOM) · 04 pass · 05 pass · 06 pass.
- Captured 2026-12-13 14:54-15:20 UTC, one browser (coordinator: capture alone), same-origin fetch, 2 s gap, tabs 2 -> 6; 2.5-3 s after proxy stalls.
- Products by type: 79 /products/ luminaires + EM drivers (incl. 2 CRC6 drivers not in sitemap), 26 controls (bi-level, Silvair, ACS),
  21 lamp pages (nostALGIC 7, vintAGE 6, tubulARCH 4, signATURE 2 in development, + husk/lpar/lt8f/lyt10 under /products), 3 unavailable.
- Outcomes: found 114, page_only 12 (PL/PLL/T5/U6 lamps, RingMaster, Husk, 2 vintage globes/tubular, 2 signATURE in development, 2 EM07 without own spec),
  unavailable 3 (collections/constant/exit, collections/signature/a-lamp, products/crcu-em24-jbm: fixed proxy timeouts).
- Per field: sku 118, description 126, image 126, spec 112, install 53, catalog 78, IES 61, cert 0. REF: none (no by-host file);
  catalog gap 93 rows (miss_install 82, miss_sku 61): install is published only for luminaires (53 pages); controls/EM/lamps carry no install guide.
- Sitemap vs listing: 8 pages linked from listings are missing from sitemap-0.xml (see skill-gaps.md).
- Document types: Data/Specification Sheet, Quick Sheet, Sell Sheet, Installation Guide, IES (WorkDrive or /assets/ies/*.zip), Product Guide (controls),
  accessory catalogs, 2027 catalogs (/catalogs/), warranty statement. No certificates.
- Blocks: 0. fixed proxy stalls: 2 (not blocks).
- Top gaps: 1) install guides not published for controls/EM/lamps; 2) WorkDrive viewer links, not direct PDFs; 3) 11 pages with no catalog code.
