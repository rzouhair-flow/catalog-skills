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

## Run 01-06 (2026-12-11 05:40-05:51, rung 1 plain HTTP, 0 blocks; coordinator wrote this from the hand-back)
- www.estiluz.com scoped to /en_US/. 02 pass 72 (sitemap + 6 en_US category listings; 17 dead, 12 redirect-only); 03/04/05 pass; 06 pass 72/72.
- Coverage /72: name, category, sku (105 model codes), image, specs 72; spec_sheet 66; description 41. Downloads page is email-gated: not used.
- sample REF 61: 60 covered (2 via redirect), sku 0->60, spec sheet 0->54; 1 dead.
- Gaps G1-G4 in skill-gaps.md (no locale filter in discovery; stale sitemap; 05 bar penalises absent fields).
