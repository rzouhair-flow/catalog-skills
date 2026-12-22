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

## Run 01-06 (2026-12-11 02:33-02:47, rung 1 plain HTTP, 0 blocks; coordinator wrote this from the hand-back)
- 01 pass; 02 pass 236 urls (`--include 'fixture_show\.php'`); 03 pass (hand CSS routes: engine saw 2/30 product pages, G3); 04 pass (variants family / single); 05 pass 12/12; 06 pass 236/236.
- 06 coverage /236: sku, name, specs, spec_sheet 236; image 235; category 234 (style tags, partial); description 226; drawing_cad 188; children 163/163 family pages, 625 model codes. Not published: installation, manual, certificate, sds, catalog, lifecycle.
- sample REF 239: 234 matched via site redirect; gained sku 0->234, spec sheet 0->234, image 234. Other 5: 4 dead pages, 1 non-product.
- Spec sheet = per-page generated PDF (`/spec-sheet/<name>/` 301 to `/gen_pdf/spec.php`), one sheet for all models on the page.
- Gaps G1-G6 in skill-gaps.md (survey classifier on PHP pages without JSON-LD; doc typing by link text; children codes put in url; no "not published" status in playbooks).
