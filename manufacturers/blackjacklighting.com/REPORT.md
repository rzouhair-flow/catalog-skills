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

## Hold released (2026-12-11, user decision D7)
robots names only AI crawlers (ClaudeBot, anthropic-ai, GPTBot, CCBot); this user-directed run obeys `*` and user-action agent groups (rule 3.1). Data is usable.

## Run 01-06 (2026-12-11, about 35 min, rung 1 plain HTTP; coordinator wrote this from the hand-back)
- 02 pass 141 (Yoast product sitemap; 1 password page dead); 03/05 pass flagged: sku example_part_number (one example config per family, may hold XX placeholders); 06 pass 141/141.
- Coverage /141: sku, name, description, category, image, specs, spec_sheet 141; installation 128; drawing_cad 74; photometrics 65.
- sample REF 151: 143 covered (spec sheet 2->143, sku 0->143). Hold released (D7).
