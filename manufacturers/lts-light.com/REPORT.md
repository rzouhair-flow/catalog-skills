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

## lighting run (fixed proxy) - stages 01-05
- 01-05 pass (see each check.md). 226 product-group pages in 02_discover/output/lighting-ref-urls.txt; res-000 = lines 0-11 (12/12, 0 blocks).
- Waiting for splits: READY FOR SPLITS 226 (capture.js + drain.sh in 06_run/output/lighting-capture/; SPLIT=N for range agents).

## lighting run (fixed proxy) - stage 06 merged
- 226/226 group pages (fetch, 2.5 s gap, tabs 2-4), 0 blocks. Browsers: p3 lead 0-65 + 106-145 (p4 never loaded the host tab:
  3 timeouts, no block page), p2 66-105, p5 146-185, p1 186-225.
- Outcomes: found 193, page_only 33 (Ateljé Lyktan resale groups: external ateljelyktan.se link only). Models: 3,800 article rows.
- Fields: name 226, image 226, description 225, spec sheet 193, install 179, IES/LDT 157, Revit 116, catalog/flyer 101, cert 0, ETIM 0.
- Categories: decorative 43, ceiling/pendant rectangular 38, lighting systems 28, ceiling/pendant round 24, recessed spot 20, other 73.
- Sitemap vs listing: no sitemap; listing union 226 (category listings 221, key series / lichtkanal add 5 accessory groups).
- Document types: datasheet PDF, installation instruction, LDT/IES/ULD photometry, Revit/BIM zip, series flyer PDF (TYPO3 action links).
- Top gaps: (1) certificates not published; (2) ETIM not published -> ask LTS for BMEcat/ETIM export; (3) article pages (EAN, colour
  order numbers) not loaded (3,800 pages; group tables carry sku, specs and docs).
- dupcheck lts-light.com: 226 url keys, repeated 0, shared 0, GATE PASS.
