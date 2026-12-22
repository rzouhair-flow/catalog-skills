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
- Stages: 01-05 pass (bot tier open), 06 pass; 07-09 not run (lighting scope).
- Discovery: sitemaps = WordPress editorial only (0 catalog pages); listing /us/usa/collections = 89 family pages; downloads-collections
  = 58 subfamilies, 391 models. Document types (public resource API): installation instructions (pdf/zip), photometry (zip),
  2D/3D (zip), product/model images. Spec "Technical information" + EU energy label = generated behind login (401). Catalogs =
  catalogue.vibia.com flipbooks (General Catalog USA/Canada 2025, Technical Guide).
- Products by category (87): pendants 34, ceiling 16, wall 16, outdoor 11, floor & table 8, lighting toolkit 2 (from URL prefix).
- Outcomes: found 87, unavailable 1. Per field: description 85, image 87, install 79, IES 83, catalog 87, spec 0, cert 0.
  Models: install 325/391, IES 357/391, image 378/391.
- Time: about 25 min (14:44-15:00 UTC). Blocks: 0.
- Top 3 gaps: spec sheets login-gated (ask Vibia for a feed); 2 older-template pages show a description placeholder;
  catalog gap rows not mapped (no by-host REF): match on model code via models.csv.
