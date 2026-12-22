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
- Stages: 01 pass (tier open), 02 pass 42 urls, 03 pass, 04 pass (capture.js routing), 05 pass 12/12, 06 pass 42/42.
- Products by category (grid areas): 41 family pages; 108 sub-products (models.csv) from the site-wide download grid.
- Sitemap vs listing: 30 both, 10 sitemap only, 2 listing only (hei; astro = 404).
- Outcomes: found 40, page_only 1 (charging-station), unavailable 1 (astro), not_found 0.
- Fields: description 40, image 40, spec sheet 40, application guide 31, install 0, IES 0, cert 1 (Declare guide).
- Document types: spec sheet (direct URL), application guide / darksky brochure (direct URL on family pages); install, IES,
  sell sheet, Revit, misc = zip-only (POST /downloadZip), recorded as zip:<path> evidence.
- Time: about 10 min capture (2 batches, 2 s gap). Blocks 0.
- Top gaps: 1) install guides zip-only (38 families) 2) IES zip-only 3) certificates not published (ask Selux for a doc feed).
