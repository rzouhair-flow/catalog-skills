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
- Hosts: na.traxon-ecue.com (97 lines) + eu.traxon-ecue.com (223 English lines); www geo-redirects, ecue.com -> eu.
- Stage checks: 01-06 pass (see each output/check.md). Bot tier guarded: Cloudflare challenges plain HTTP and in-page fetch(); browser goto 200 throughout.
- Capture: 320/320 lines, lead browser alone (coordinator: RAM full), 2 s gap, tabs 2 -> 6, 15 batches 2026-12-13 08:08-10:01 UTC (main run 09:49-10:01, ~12 min), 0 blocks.
- Outcomes (316 URL keys): found 315, page_only 0, unavailable 1 (na /products/sympl-essential2-node/ 404, listing-only link), not_found 0.
  Redirect aliases merged: lighting-control-engine-3/ and -3-fx/ -> -3-fx-ul/; -3-mx/ -> -3-mx-ul/.
- Fields filled (of 316): name 315, image 314, spec sheet 285, description 292, install guide 240, IES 125, certificate docs 85, catalog/flyer 79, IC part number 63.
- Products by category: Traxon dynamic lighting 74 (+16 discontinued), e:cue lighting control 95 (+34 discontinued), OSRAM/LUXPOINT general lighting 92 (+4 discontinued). Models: 115 (Models tab variants).
- Sitemap vs listing: na products-sitemap 93; 24 category listings add 4 slugs (3 redirect, 1 404); OSRAM GL categories empty on na. eu products-cpt-sitemap 605 = 223 EN + fr/de translations (out of scope).
- Document types: Specification Sheets, Manuals / Mounting Guides / Setup, Marketing Materials (flyers, showcases), CAD Files (dxf/zip), IES Files, Declarations of Conformity, Tender Texts; site-wide Americas warranty PDF ignored.
- Top 3 gaps: (1) part numbers only on e:cue controls (IC/EAN), luminaires have none -> ask Traxon for an export; (2) 77 products exist on both na. and eu. with separate docs (kept as variant pages, product key differs by URL); (3) certificate documents rare (logos only on most luminaires).
