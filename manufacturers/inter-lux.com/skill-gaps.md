# Skill gaps: inter-lux.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | fixed here | proposed fix |
|---|---|---|---|---|---|---|---|
| G1 | 02 | `scrape.py --discover-only` | product URLs from products-sitemap.xml | `blocked: true`, home 403 (Cloudflare `cf-mitigated` challenge on the engine's httpx client; curl with the same Chrome UA gets 200, bare `Mozilla/5.0` curl 403) | https://www.inter-lux.com/ | discovery redone on rung 2 (sitemap + /product-filter/ listing in browser) | note in site-access lessons: Cloudflare fingerprints httpx TLS, not the UA; probe with the engine client, not curl |
| G6 | 02-06 | `site_playbook check --html-only`, `run_chunks.sh` | a links-only replay of a blocked host | no `--html-dir`; stopgap = browser capture (`_tools/browser-capture.md`) + `import_browser_pages.py` | - | 460 pages captured in 46 batches (1 tab, 5 s), replayed from cache, 0 live requests | add `--html-dir`/`--cache-only` to site_playbook |
| G2 | 03 | `site_survey survey` | specs route on product data | specs route = `div.product_related_product_image` (Related Products strip), category = BreadcrumbList Home>Products>name (furniture), spec_sheet only "a[href] document link" 7/30 | /products/flex-6x12-horizontal/ | routes hand-written from tab containers (.specify-inner first row, .installation-inner, .iesfiles-inner, .learnmore-inner); check 20/20 spec_sheet | survey: recognise WordPress tab panes keyed by button `data-id` (Specify/Catalogs/Installation/Drawings) |
| G3 | 03-04 | browser capture with `browser_run_code_unsafe` | the capture snippet run per batch | pasting the snippet + 460 URLs in each call echoes ~30 KB per call | - | snippet saved once as `.playwright-mcp/interlux-cap.js` (only folder the MCP may read), queue kept on the browser object (`b.__interlux`), call by `filename` | ship the capture snippet as a file with a queue, per browser-capture.md |
| G4 | 06 | `catalog_skills.capacity --want fetch=1` | grant before run | granted fetch 0 at 06; replay ran in the same command (0 live requests, cache only) | - | none needed (no requests) | capacity: exempt cache-only replays or say so in 06 |
