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
- Stages: 01 pass (bot tier open), 02 pass (59 = product-sitemap = /ecosystem/ listing), 03 pass, 04 pass, 05 pass (12/12), 06 pass (59/59).
- Products by type: luminaire-level modules 11, sensors 11, line-voltage keypads 8, zone controllers 5, battery keypads 5, gateways 4, accessories 4, discontinued 4, bridges 3, kinetic keypads 3, low-voltage keypads 2 (one page in 2 types).
  Makers: Casambi + 13 partners (mwconnect, illumra, sensorworx, magtech, dmx-engineering, ...).
- Outcomes: found 59 (catalog gap rows 21: not keyed by URL, gaps filled n/a). Fields: sku 55, name 59, description 59, image 59, spec sheet 57, install 4, cert 4, IES 0 (not published), catalog 0.
- Documents: spec / datasheet PDFs (wp-content/uploads or HubSpot), NA datasheets = installation sheets, wiring diagrams, DoC + EN/IEC test reports (Casambi own pages only).
- Time about 10 min; 0 blocks.
- Top gaps: 1) install guides not published on partner pages (55/59); 2) pwm5-pro and microwave sensor show "DOWNLOAD DATASHEET" with no link; 3) 4 rows lack a stated model (05 batch before sku field).
