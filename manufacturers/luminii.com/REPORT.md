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
| p2 | luminii.com | ERR_TUNNEL_CONNECTION_FAILED x3, D10 drop, 2026-12-13 |

## lighting run (lead fixed proxy, 2026-12-13)
- Result: 599 products (new 599, gaps filled 0; no REF file), 538 models (Product Number), 0 blocks. dupcheck luminii.com: 599 URL keys, repeated 0, shared 0, GATE PASS.
- D10: proxies 1 and 2 get ERR_TUNNEL_CONNECTION_FAILED on www.luminii.com (example.com 200 on both): both dropped. Captured on p3 (lines 12-311) and p5 (312-616 + hand-off b012), same-origin fetch, 2 s gap, tabs 2 up to 6, about 16 min each.
- Fetch = loaded page (split-3: asteria-4 26 doc links both ways); goto with 'load' timed out at 60 s (third-party assets), 'domcontentloaded' fine.
- Fields found (of 599): name 599, description 595, spec sheet 594, install guide 574, IES 447, sku 538, image 520, catalog/cross-ref/marketing 370, certificate (Declare label) 317. Outcomes: found 598, page_only 1.
- Page layout: h1 = category, h2.product-title = name, `<b>Product Number:</b>` = sku, spec list `li#<field>`, document sections `#spec-content-<type>`: specsheets 607, install-guides 589, ies-files 459, cross-reference-guide 365, revit-files 184, wiring-diagrams 167, dwg-cad 128, marketing 115, compatible-dimmers 19, photometry 6.
- Categories: Linear Luminaires 102, LED Strip(/Backlighting) 126, Cylinders 63, Sconces/Decorative 62, Track/Surface Mount 56, Downlights 48, Extrusions 48, Controls/PSU 40, other 54.
- Not products / not captured: 5 URLs redirect off host to Filix (sister brand: hemera-hecto, rdd60, rdt200, rdt60, tria-2m); 1 placeholder /product/product-name/ dropped; handheld-controller redirects to its PDF (kept, spec sheet = PDF); lines 0-11 (12 URLs, ale-channel .. asteria-3) never loaded: they were the lead's check-12 and the lead proxy cannot reach the host.
- Variant pages: 32 SKUs on 2+ URLs (123 pages), kept per Update 2 rule 5.
- Stages 03-05 not run (lead had no browser on the host); 06 capture used the generic capture.js, confirmed by split-3's fetch-vs-load check.
- Top gaps: (1) lines 0-11 need one p3/p4/p5 batch; (2) 79 pages without an og:image; (3) category-list pages (19) not compared with the sitemap.
