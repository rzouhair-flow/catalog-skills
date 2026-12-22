# Current Lighting (www.currentlighting.com): ICM 01-05, 2026-12-10

Written by the coordinator from the agent's hand-back (the agent's Write of this file was refused).

| Stage | check.md | Time | Rung |
|---|---|---|---|
| 01_scope | pass | ~2 min | browser |
| 02_discover | pass 801 urls | ~2 min | HTTP 403 (engine 0 URLs) -> sitemap read in browser |
| 03_survey | pass | ~15 min | 38 pages captured in browser, survey on cache |
| 04_playbook | pass | ~4 min | cache |
| 05_check_12 | fail: sku after 3 rounds (value correct 10/12) | ~10 min | 12 pages captured, `--html-only` on cache |

## Scope
- In scope: www.currentlighting.com ("Current - HLI Brands", HLI Solutions, Inc.): Columbia, Compass, Dual-Lite,
  Kurt Versen, LifeShield, Litecontrol, Prescolite, Security Lighting, AAL, Beacon, EXO, Kim, Whiteway, NX
  Lighting Controls (+ Thomas Research Products on driver pages).
- Out of scope: www.led.com = "Current - GLI Brands" (Current Lighting Solutions, LLC; Albeo, Daintree, Evolve, GE
  Lamps, Lumination, Tetra, TriGain). Separate company; own workspace if wanted.
- robots: `*` allowed, `Content-Signal: search=yes,ai-train=no,use=reference`; links only fits. No crawl delay.

## Site shape
- Product pages `/<slug>/<numeric id>` are SERIES pages; no SKU pages. 25 `*-family` pages only link to series pages.
- Orderable codes only in the spec-sheet ordering grid (PDF, needs_file).
- "Photometry(N)" table per luminaire: tested configurations with IES links (210 rows D2LED, 1,149 Viper Area);
  names are IES file names, not SKUs.

## Field map (k/12, round 3)
| field | where | k/12 |
|---|---|---|
| name | h1 `span.field--name-field-main-title` | 12 |
| brand | h1 `div.field--name-field-brand` | 12 |
| sku | code-like first/last word of the heading | 12 present, 10 correct ("Dynamo", "Sensor" wrong) |
| description | meta description | 12 |
| category | JSON-LD BreadcrumbList position 2 | 10 (root-level controls/drivers have none) |
| image | `a[href*='/site/prodimage1200/']` | 12 |
| specs | `div.product-grid` rows | 12 (0 with `pairs`) |
| spec_sheet | `.spec_anchorLink a[href*='/site/specsheet/']` | 12 |
| installation | `/site/installationmanuals/` | 10 |
| catalog | `/site/brochure/`, `/sellsheet/` | 12 |
| drawing_cad | `/raw/upload/site/bim/` | 7 |
| photometry rows / IES | `#photometry-body ...` | 9/9 luminaires |
| certificate / SDS | warranty links only / `/site/msds/` | 4 / 1 |
| manual, lifecycle, ETIM | not published | - |

values.md 11/12 ok (wrong: sku "Dynamo").

## Products vs reference
801 series pages (617 under indoor/outdoor sections + 184 root-level controls, sensors, drivers, surge,
transformers) vs reference 671 (same 617 + 54 landing pages; misses all 184 root-level products).

## Scorecard (Q/U)
01 4/4 · 02 4/4 · `scrape.py --discover-only` 2/1 · 03 3/4 · `site_survey survey` 3/4 (doc routes excellent;
sampling and page classification broke) · 04 4/4 · 05 3/5 · `site_playbook check --html-only` 4/5 ·
`import_browser_pages.py` 4/5.

## Top gaps (G1-G10 in skill-gaps.md)
1. No browser-page input for engine commands (G1, G3, G6).
2. No contract outcome for series-only sites (G7, G9); case-insensitive `extract` produced "Dynamo"/"Sensor".
3. Survey sampling/classification on this URL shape (G2, G4): first sample was 30 controls, 0 luminaires.

## Open
Series-only rule pending (coordinator adds it to 03/05); then re-run 05. Full run needs all 801 pages via browser.

## Update (after contract 8a28ccf)
- sku = printed series code (`"sku_kind": "series"`), case-sensitive extract `(?-i:...)` (G11). 05 re-run offline on the same check-12: sku 10/12 printed series code, all correct; 2/12 not published (Dynamo Series, NX LightHAWK sensor print no code).
- Recipe: category 32/38 and installation 33/38 re-scored on all captured pages -> partial (root-level / driver / pole pages publish none).
- 03: `pass flagged: sku series code`; 05: `pass flagged: sku series code` (values.md 12/12 ok).

## 06 run

[Stage check](06_run/output/check.md) reads `pass 801/801`. All 17 chunks completed and the 801 replay URLs match the discovery list. The replay made zero page or robots requests. There were zero dead URLs (HTTP 404) and zero unmatched URLs, so no unmatched sample was available.

The stage took about 77 minutes, including about 75 minutes for browser capture and import. The cache already held 50 pages. The visible Playwright browser captured the remaining 751 in 76 batches, averaging 10.0 new pages per minute. One isolated browser context used one tab in batch 1, two in batch 2, three in batch 3, and four in batches 4–76. The tabs shared the five-second navigation interval. No browser blocks occurred. Two batch 1 prechecks flagged ordinary reCAPTCHA script references on HTTP 200 product pages. The capture checked the rendered page for challenge indicators and omitted the flagged script tags from the saved HTML. [Capture log](06_run/output/capture.log)

Field coverage counts pages with a nonempty value in the replay output. SKU values are series codes. Children are photometry configurations.

| Field | Pages |
|---|---:|
| brand | 801/801 |
| catalog | 657/801 |
| category | 617/801 |
| certificate | 284/801 |
| children | 435/801 |
| description | 800/801 |
| drawing_cad | 480/801 |
| ies | 435/801 |
| image | 801/801 |
| installation | 610/801 |
| name | 801/801 |
| sds | 51/801 |
| sku | 447/801 |
| spec_sheet | 782/801 |
| specs | 799/801 |

G12 and G15 record the two false-positive block checks. G13 records the writable uv cache used in the sandbox. G14 records the browser-to-cache workflow. G16 records the restart and successful replay from the first unfinished chunk. [Skill gaps](skill-gaps.md)

## Hold released (2026-12-11, user decision D7)
robots names only AI crawlers (ClaudeBot, anthropic-ai, GPTBot, CCBot); this user-directed run obeys `*` and user-action agent groups (rule 3.1). Data is usable.

## lighting

Gap lead 2026-12-13, fixed proxy. Cache first, then sitemap + listing diff in the browser.

| Field | gap rows before | after | filled from |
|---|---:|---:|---|
| sku | 187 | 177 | cache (playbook fix G17) |
| install | 191 | 191 | not on page (G18) |
| catalog | 144 | 144 | not on page (G18) |
| spec_sheet | 19 | 19 | not on page (G18) |
| description | 1 | 1 | not on page (NXSW2 Color Packs) |

- SKU-from-heading fixed: Dynamo / Sensor / OEM give no sku; 17 pages gained a printed code (CE, LE, TRF, NXP2, DYNC, NXOFM2, PLD10+ ...). 12/12 proof, replay 0 live requests.
- 177 gap rows have no code on the page: part numbers live in the spec-sheet ordering grid; `spec_sheet_url` recorded (not downloaded).
- New products: sitemap.xml today = 1,039 urls, same as 2026-12-10: 0 new. 94 listing pages scanned (5 s, 1 tab): 6 unlisted series links, unverified ([lighting-new-candidates.txt](02_discover/output/lighting-new-candidates.txt)); the first gave 403 = block sign 2, host stopped.
- Results: [lighting-results.csv](06_run/output/lighting-results.csv) 352 rows (found 10, page_only 342), dupcheck GATE PASS (0 repeated, 0 shared). Variant pages with the same sku: 2 (AAL round/square poles).
- Blocks: 2 (B1 filter view, B2 403 on /indoor-lighting/lsrk/2294598). Tier now strict.
