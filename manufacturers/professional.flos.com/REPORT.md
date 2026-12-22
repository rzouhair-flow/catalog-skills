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

## Run 01-06 (2026-12-11 02:47-03:15, rung 1 plain HTTP, 0 blocks; coordinator wrote this from the hand-back)
- Scope en-US/us only; Architectural + Decorative share one URL space; flos.com out (no product links from the pro site).
- 02 pass 378 model pages (`--include '/en-US/us/model/'`; default filter hit 100k cap across locales, G2). Not replayed: 15,691 code pages (one code each; codes + sheets already on model pages, G3).
- 05 pass flagged: sku not published (codes are children 12/12). 06 pass 378/378, 355 with fields (20 dead 404, 1 redirect, 2 x 12 MB pages read nothing, G8).
- 06 totals: 13,181 order codes with 13,177 tech-spec links; name/category/image 355; spec_sheet/children/specs 329; 26 models print no US codes.
- sample REF: by-host 210 rows (+32 FLOS rows on flos.com, arch.flosusa.com, usa.flos.com). 93 rows gained sku (child codes) + spec sheet; 93 are family landing pages; 24 dead/other locale.
- Gaps: replay records no HTTP status (404s "match"), G7; survey saw Nuxt SSR as js_app_shell, hand routes; catalog PDFs only in __NUXT_DATA__.

## lighting (2026-12-13, gap lead lighting-flos-g, fixed proxy + splits 1-4)
- Gap rows 378 (0 in done-urls) -> 378 URL keys, 0 repeats; dupcheck GATE PASS. New products: 0 (sitemap_CatalogModel.xml en-US 378 = product-urls.txt 378; Downloads sitemaps hold only site-wide docs).
- runs/_cache had 0 flos pages on this machine: 12 check pages fetched once over plain HTTP (rung 1, 2 s), 05 lighting check on cache (`05_check_12/output/lighting/`, 0 live requests): description 12/12.
- Playbook fix G10: description = div.subtitle-02 p. Catalog = subfamily leaflet PDF, only in __NUXT_DATA__ (escaped, no html-only route); install = 'Mounting instructions' on /product/ code pages. Both from the lighting capture (capture.js: same-origin fetch, NUXT decode, 1 code page per model).
- Browse: 357 lines (345 models + 12 code pages for cached models; 21 dead skipped: 20 x 404, 1 x 301 to listing), 5 browsers (proxies 1-5), tabs 2 -> 6, 2 s gap, 676 requests, 0 blocks; lead 287-356 + hand-off 267-286.
- Per field, before -> after: description 378 -> 22 (21 dead, 1 code-less page); install 378 -> 50 (21 dead, 26 models with no US codes, 3 code pages without an instructions row); catalog 378 -> 146 (21 dead, 125 models whose family has no leaflet, mostly Decorative: not published); sku/spec_sheet 49 -> 47 (21 dead + 26 code-less models: not published); image 23 -> 21 (dead).
- Gaps filled 922 (cache 19, browser 903). Outcomes: found 222, page_only 135, unavailable 21. IES/LDT recorded where the code page lists it.
- Files: `06_run/output/lighting-results.csv`, `lighting-summary.json`, `02_discover/output/lighting-still-missing.csv`, `06_run/output/lighting-capture/` (capture.js, drain.sh, build-results.py, res files). Ask-for-feed note in scope.md. Next: 07 links, 08 verify.
