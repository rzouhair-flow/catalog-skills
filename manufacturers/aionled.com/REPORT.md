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

## lighting run (fixed proxy, 2026-12-13, TBD lead Aion LED)
- Stages 01-05 pass, 06 pass. Bot tier open; 93 pages via same-origin fetch, 2 s gap, tabs 2 -> 6; 0 blocks; capture time about 6 min (09:21-09:27 UTC).
- Products by category: A-Track housings 6 (AT401, AT402, AT801, AT802, AT845, Grazer), MT101 1, SkyTrack 1, WR Type 1 page (6 models), LE light engines 1 page (11 models), 9524-FR 1, Dynamic Tuner 1, Asteri by Aion LED linear profiles 76. Total 88 live product pages; WT402/WT801/WT802 = 404 (stale sitemap): unavailable.
- Models: 137 in models.csv (incl. drivers, controllers, accessories from documentlibrary.html: no product pages).
- Fields (88 live): sku 88, name 88, spec sheet 88, image 83 (Asteri from listing grid), catalog (System Package/Specification) 8, IES 1 (letype zip per engine), description 12 (Asteri pages state none), specs 88. Not published: install guide, certificate.
- Sitemap vs listing: sitemap 18 html (3 dead), listing/menu add housing + MT101; 76 Asteri pages only in the housing.html grid (iframe popups).
- Top gaps: 1) install guides not published (ask the maker); 2) Asteri pages carry no description; 3) only light engines have IES.
- dupcheck aionled.com: 91 url keys, repeated 0, shared 0, GATE PASS.
