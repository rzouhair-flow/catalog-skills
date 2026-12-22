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

## lighting run (fixed proxy) - lead, stages 01-05 (2026-12-13)
- 01 pass (bot tier open), 02 pass 247 urls (sitemap 163 + listings 84, 0 sitemap-only), 03 pass flagged sku series (engine sample 8/30: G-visa-1), 04 pass, 05 pass flagged 12/12.
- browser p1: 92 listing pages + 42 product pages, all 200, 0 blocks, gap 2 s, 2-3 workers (fetch).
- split files: 02_discover/output/lighting-ref-urls.txt (247 lines), 06_run/output/lighting-capture/capture.js + drain.sh; 42 lines done (0-9, 60-62, 107-109, 120-129, 131-133, 150-159, 221-223), 205 to go (`sh drain.sh todo`).
- not published: certificate documents (listings text only), per-product catalog (except Celest acoustic guide).

## lighting (fixed proxy lead + fixed proxy split; host stopped D9) - 2026-12-13
- stage checks: 01 pass, 02 pass 247 urls, 03 pass flagged sku series, 04 pass, 05 pass flagged 12/12, 06 fail: blocked 403 (2 URLs) after 175/247.
- capture: same-origin fetch, gap 2 s (2.5 s after the first 403), 2-6 tabs; p1 124 pages + p2 51 pages = 175 x 200; p5 timed out (D10, 0 pages). 403 on harmony-overbed-light (line 168, p2, twice) and midbay (line 170, p1): both listing-only URLs absent from sitemap.xml, neighbours 200 (possibly unpublished Drupal nodes; not retried).
- replay: `site_playbook check --html-only` on the 175 cached pages, 0 live requests: sku 174, name/description/category/image 175, specs 171, spec_sheet 173, installation 169, drawing_cad 169, catalog 0, certificate 0.
- results (lighting-results.csv, one line per URL key, dupcheck GATE PASS): 238 URL keys = 166 products (found 165, page_only 1 accessory) + 72 not_found (blocked: 403 2026-12-13, not retried); 9 redirect aliases merged (e.g. omnience-pendant -> omnience); models.csv 596 model rows; variant pages with same sku 5.
- per-field filled: name 166, description 166, image 166, sku 165, spec_sheet 164, specs 162, install 160, IES 153, catalog 0, cert 0.
- REF: none (TBD brand, no by-host json); new 166, gaps filled 0.
- top 3 gaps: (1) 72 lines uncaptured after the D9 stop (mostly listing-only alias URLs: many likely redirect to captured pages); (2) G-visa-1 survey classifier (JSON-LD Product without sku); (3) certificates and per-product catalogs not published.
