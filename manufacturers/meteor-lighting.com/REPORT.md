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

## Run 01-06 (2026-12-11, ~45 min; pages HTTP, Downloads tabs rung 2 browser; 0 blocks; coordinator wrote this from the hand-back)
- www.meteor-lighting.com, en only, Nuxt SSR. 02 pass 43 (sitemap/listing 44 minus /product/solar, an Exteria hand-off); 03/05 pass flagged: sku not published (configurable); 06 pass 43/43.
- JS Downloads tabs captured by clicking each tab in the browser; links stored in an added `#captured-downloads` block (cache holds annotated pages, G1).
- Coverage /43: all fields 43 except sku 0; 124 spec-sheet links. Specs read only the open Electrical tab (G4).
- sample REF 45: 39 matched (22 via 301); spec sheet 1->39; 6 solar rows moved to Exteria (out of scope).
