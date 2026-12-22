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
- Stage checks: 01-05 pass (TBD lead, host confirmed, bot tier open), 06 pass. 07-09 not run (lighting scope).
- Capture: 167/167 product pages (102 international /products/ + 65 Americas /us/products/; /it/ translations out), same-origin fetch
  in one browser on fixed proxy, 8 batches, tabs 2 -> 6, gap 2 s, ~8 min, 0 blocks (coordinator: under-size host, no splits).
- Sitemap vs listing: product-sitemap 102 intl + 65 us = /products/ and /us/products/ listings exactly (0 listing-only, 0 sitemap-only).
- Outcomes: found 167, page_only 0, unavailable 0, not_found 0. New 167, gaps filled 0 (no catalog REF rows).
- Fields filled (of 167): name 167, description 167, image 166, model codes 165 (500 model rows, 331 unique codes; 120 codes on
  both an intl and a US page = variant pages, kept), spec sheet 162, install (assembly) 160, IES/photometry 116, catalog 5, cert 0.
- Categories: Suspension 58, Wall 38, Floor 30, Table 21, Ceiling 12, Track system 6, Lighting System 2 (intl + Americas).
- Document types: per model tab Datasheet (Tech-Luceplan-*), Assembly instructions, Photometric data (zip), BIM/Revit, 2D/3D drawings,
  Ecodesign legend (dropped). US pages carry -USA / -UL versions.
- Top gaps: 1) no certificate documents published (UL only as file suffix); 2) catalogs only behind the /download/ request form;
  3) Liiu system pages + us/hono-2 carry no model tabs / no datasheet (5 spec gaps, 7 install gaps).
