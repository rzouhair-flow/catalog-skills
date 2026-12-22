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
- Coloronix collection only. Rung 2 (Cloudflare; one reload passed, 0 blocks). 02 pass 48 (collection subcategories; no sitemap); 05 12/12; 06 pass 48/48. name, code, image 48; spec_sheet 47; installation 36; IES 35. sample 35/39 gain code/sheet/image.

## lighting (2026-12-13, fixed proxy): BLOCKED, 0 gaps filled
- Gap rows 48 (`runs/lighting-gaps-2026-12-13/gap-urls/liton.com.csv`); done-urls 0.
- Per field, before -> after: description 48 -> 48, catalog 48 -> 48, install 12 -> 12, spec_sheet 1 -> 1.
- Part A (cache): not possible, runs/_cache holds 0/48 liton pages on this machine (G4). Description is unmapped in the playbook (no selector proven).
- Browser: first load (Coloronix collection) = Cloudflare managed challenge 403, held after 1 reload + 40 s: block, host stopped (D9, G5). 1 page load, 0 product pages.
- Part B (new products): not run (no sitemap, plain HTTP 403, listing walk needs the browser).
- Ready to resume: `02_discover/output/lighting-ref-urls.txt` (48), `06_run/output/lighting-capture/capture.js` + `drain.sh`; after 45 min cool-down, 1 tab, then READY FOR SPLITS 48.
- Results: `06_run/output/lighting-results.csv` 48 lines (06 values, outcome unavailable), `lighting-summary.json`; dupcheck GATE PASS.
