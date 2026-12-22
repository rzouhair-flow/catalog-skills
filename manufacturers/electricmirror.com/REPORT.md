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

## Run 01-06 (2026-12-11; coordinator wrote this from the hand-back)
- 01/02 fail: blocked. Engine + curl 403; browser got Cloudflare 'Sorry, you have been blocked' twice, host stopped (rule 3.4). Rung 3 (user proxy) not tried.

## Run 01-06 rung 3 (2026-12-11 14:15-14:48Z capture, visible browser through the user proxy; 0 blocks; coordinator wrote this from the hand-back)
- 01 pass (robots + home 200 via user proxy); 02 pass 193 (product-sitemap 542, lighting only: lighted/wardrobe/vanity/living/public-space mirrors, LED cabinets, makeup, frame-lit, corridor lighting, Selah); 03/05 pass flagged: sku not published; 06 pass 193/193.
- Coverage /193: name, category, description, image, specs, spec_sheet 193; IES 56; sku 6 (only BE20xx frame-lit pages print a code).
- sample REF 23: 22 matched; spec sheet 0 -> 193 pages (74 distinct series sheets).
- Keep proxy credentials private.
