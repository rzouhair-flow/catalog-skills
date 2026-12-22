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

## lighting run (fixed proxy, 2026-12-13, TBD lead; coordinator: capture alone, RAM full)
- 01-05 pass; 06 pass. Discovery: product-sitemap 99 = /products/ listing 99 (identical); 38 /luminaire/ pages = case-study archives, excluded.
- Capture: 99/99 pages 200, same-origin fetch, 2 s gap, tabs 2 -> 3 -> 6, 4 batches 07:29-07:34 UTC (about 5 min), 0 blocks.
- Outcomes: found 99. Fields: sku/name/description/image/spec/IES 99, install 98 (missing bpro-xy), cert 97 (Declare + BABAA PDFs;
  missing pru1-cylinders, pru1-chandeliers), catalog 10 (QuickShip Guide on QuickShip pages).
- Categories: BionicPro 18, QUICKSHIP 10, BoltPro 10, Stream 10, Sky/troffer 8, Wet BionicPro 8, Gaze 7, Cove 6, other 22.
- Models: none stated (IES file names only). Document types: spec, IES all/individual, BIM, CAD, hi-res images, installation group, row layouts, Declare/BABAA.
- dupcheck: 99 url keys, repeated 0, shared 0, GATE PASS.
- Top gaps: no model list; agent-portal downloads need login (not tried); spec label regex fixed in build step.
