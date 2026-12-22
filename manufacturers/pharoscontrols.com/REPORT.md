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
- TBD brand Pharos -> pharoscontrols.com (lighting controls; not MERGED). Stages 01-05 pass; 06 pass.
- Products 30 by category: controllers 4 + 4 discontinued, wall stations 2 + 1 discontinued, remote devices 5 + 2 discontinued, accessories 3 + 3 discontinued, software 5, Express range 1 page (Express Control, Touch 5, Touch 8). Models 37 (A&E specification files).
- Sitemap vs listing: listing 14 current of 24 pharos_products pages; 10 sitemap-only legacy pages live. /products/* 2017 URLs redirect: dropped.
- Documents: product pages = datasheet + specification (.rtf); listing pages = install instructions, mounting templates, CAD/EPS/renders, manuals, wiring diagrams, app notes, brochures (3).
- Fields: name 30, description 30, image 30, spec 25, install 21 (11 via generic/legacy range guide), catalog 20, cert 0 (none published), IES n/a.
- Time about 10 min; 37 page fetches + 1 page load at 2 s, 0 blocks. Top gaps: certificates not published; no per-product install sheet for LPC/BPS/RIO A/EDN/SDI; 4 legacy pages (LPC X rev2, RIO D, TPS original, VLC rev1) have no install guide listed.
