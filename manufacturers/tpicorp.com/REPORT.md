# sample lane B · TPI Corporation

| Stage | Check | Rung | Result |
|---|---|---|---|
| 01 Scope | `pass` | 1, HTTP | Confirmed US English catalog on productsearch.tpicorp.com via the TPI publisher homepage. Recorded 2,003 REF rows |
| 02 Discover | `fail: gap G2; catalog discovery requires JavaScript and headless Playwright MCP requires approval (policy never)` | 1, then 2 requested | Catalog HTTP 200 with an app shell, 0 product URLs. Browser execution was denied before navigation |
| 03–06 Survey, playbook, check and replay | Gated by 02 | — | 0 URLs replayed and 0 rows assessed by stage 06 |

- **Discovery comparison.** REF contains 2,003 rows across 114 URLs. Its 985 unresolved rows span 91 URLs. The live catalog yielded 0 discoverable URLs over HTTP. The publisher sitemap yielded 42 supplemental candidates with 0 direct URL matches. SKU or name matching against rendered catalog pages remains pending. See [comparison](02_discover/output/ref-comparison.json).
- **Coverage.** Newly confirmed product pages 0/985 and newly found sheet links 0/985. On the unresolved baseline, 985/985 rows carry a SKU and 0/985 carry a spec sheet URL. Live SKU, sheet and image coverage remain unmeasured because replay was gated.
- **Still unresolved.** 985/985 remain open. Prior evidence recorded 784 replacement parts with no part-level ratings row, 175 codes absent from indexed sources, 25 codes printed without a technical row, and 1 replacement-part code rejected because it appeared only in a footnote. Publication status remains unverified for this run.
- **Access and time.** About 2 minutes for scoping and discovery. The catalog robots URL and sitemap probe returned 404, while the homepage returned 200. The publisher robots and sitemap returned 200. The browser tool required approval that this session could not grant.
- **Top gaps.** HTTP discovery has no app-shell diagnosis, headless Playwright approval blocked rendered discovery, and the publisher sitemap does not index the REF catalog URLs. See [skill gaps](skill-gaps.md).

| Stage or tool | Quality / usefulness | Evidence |
|---|---|---|
| 01 scope contract and gate | 5/5 · 5/5 | Separated the official catalog and supporting literature host |
| 02 discovery contract | 4/5 · 4/5 | Routed a zero-link catalog to the browser and preserved the failed check |
| Discovery engine | 3/5 · 4/5 | Reported both origins' HTTP statuses and sitemap results. The exit code alone could not identify the app shell |
| Playwright MCP | Unscored | Approval prevented execution |

Resume at 02 with a session that permits headless Playwright MCP.

Git handoff. The TPI folder is uncommitted on `sample-runs`. The sandbox mounts `.git` read-only, and Git could not create `index.lock`. No existing lock was present.

## 2026-12-11 resume completed through 06

**116/116 scoped catalog pages replayed. 975/985 unresolved REF rows matched a current product detail, 691 had an exact code, and 0 had a direct specification-sheet link.**

| Stage | Check | Access | Result |
|---|---|---|---|
| 01 Scope | `pass` | 1, previous run | 2,003 REF rows. US English catalog plus publisher supporting pages |
| 02 Discover | `pass 116 urls` | 2, visible Playwright | 26 listings exposed 157 detail links. Kept 111 exact REF URLs and 5 alternate paths with REF family names. Excluded 41 without matching family evidence. 89/91 unresolved REF URLs matched, representing 974/985 rows |
| 03 Survey | `pass` | 2, visible captures and offline | 30/30 scoped titles, SKUs and hero images. 27/30 rated tables, 13/30 replacement tables, 8/30 blank submittal forms and 0/30 direct spec sheets |
| 04 Playbook | `pass` | 2, visible captures and offline | 3 learned details replayed. Chose 12 unseen scoped URLs across the four catalog categories |
| 05 Check | `pass` | 2, visible captures and offline | 12/12 name, SKU, image and rated-table coverage. 11/12 child catalog-number coverage. Compared printed values on 3 pages |

Stage 06 finished `pass 116/116` using visible browser captures. The 50, 50 and 16 URL chunks ran offline with zero live requests and zero unmatched URLs. One slow FSA page needed a second capture to replace its loading placeholders.

### REF coverage

| Measure | All 2,003 REF rows | 985 originally unresolved |
|---|---:|---:|
| Current detail matched | 1,993 | 975 |
| Exact printed code | 1,663 | 691 |
| Catalog hero image on matched detail | 1,912 | 948 |
| Direct specification-sheet link | 0 | 0 |

- The 975 unresolved detail matches include 974 direct URL matches and 1 part-number match. TPI search printed `GUARD` beside catalog number `7206800` under RHG Replacement Parts and returned the two published detail URLs. [Catalog search evidence](06_run/output/ref-search-evidence.json)
- Of the 985 rows, 602 had a replacement-part code, 73 had another exact code without a rated model row, 16 had a rated model row, and 284 matched a family page without an exact code in the captured tabs. The remaining 10 are from the 474 series. Its previous detail URL showed catalog navigation only, and TPI search returned no results for `H474TM-C`. The publisher still lists the series and its instruction PDF. [Publisher evidence](06_run/output/publisher-evidence.md)
- The replay found a catalog code on 116/116 detail pages and a hero image on 112/116. It recorded operation documents on 60 pages, exploded drawings on 38 and a blank submittal form on 42. The dedicated specs index was outside the robots scope recorded in stage 01. No PDFs were opened. No new sheets were verified and all 985 sheet statuses remain open. [Comparison](06_run/output/ref-comparison.json) · [Unresolved row evidence](06_run/output/unresolved.csv)

### Time and tools

The resumed pass took about 33 minutes. The approved visible browser ran with one isolated tab and at least 5 seconds between navigations. There were no browser access blocks. The coordinator owns the commit on `sample-runs`.

| Stage or tool | Quality / usefulness | Evidence |
|---|---|---|
| 02 discovery contract and visible Playwright | 5/5 · 5/5 | Rendered the categories the HTTP discovery missed and recorded the family matches |
| 03 site_survey | 2/5 · 4/5 | Automatic classification missed the rendered cards. The CSS check proved 30 exact model routes |
| 04–05 playbook and HTML-only check | 5/5 · 5/5 | Replayed 12 scoped unseen pages from the browser cache |
| 06 capture and run_chunks | 4/5 · 5/5 | Three resumable chunks ran offline. One capture needed a visible product-ready check |

Top gaps were tab content that mounts on selection, automatic product classification, and the distinction between specification PDFs and submittal forms or drawings. [Skill gaps](skill-gaps.md)

## sample gap run (fixed proxy)

Sample firm. All 1,983 REF rows processed across 141 stated URLs. The fixed visible browser used one tab with at least five seconds between page loads. There were zero persistent blocks, zero CAPTCHAs and zero redirects. The replay made zero live requests. Document and image fields contain published links only.

Run time was about 33 minutes, 20:30 UTC to 21:03 UTC on 2026-12-11.

| Stage | Gap check | Evidence |
|---|---|---|
| 01_scope | `pass: 1,983 REF rows across two confirmed TPI origins` | [Stage check](01_scope/output/gap-check.md) |
| 02_discover | `pass 120 product URLs of 141 REF URLs` | [Stage check](02_discover/output/gap-check.md) |
| 03_survey | `pass: 30 catalog pages and 12 of 20 publisher galleries surveyed` | [Stage check](03_survey/output/gap-check.md) |
| 04_playbook | `pass: two origin-specific playbooks and 12 REF URLs outside the learned and survey sets` | [Stage check](04_playbook/output/gap-check.md) |
| 05_check_12 | `pass 12/12` | [Stage check](05_check_12/output/gap-check.md) |
| 06_run | `pass 120/120` | [Stage check](06_run/output/gap-check.md) |

| Outcome | Rows |
|---|---:|
| `found` | 1675 |
| `page_only` | 172 |
| `unavailable` | 113 |
| `not_found` | 23 |
| `not_a_product` | 0 |

| Field filled | Rows |
|---|---:|
| `spec_sheet_url` | 0 |
| `description` | 1675 |
| `install_guide_urls` | 188 |
| `certificate_urls` | 0 |
| `image_url` | 197 |

- The offline replay covered 100 catalog family pages and 20 publisher galleries. The other 21 stated URLs showed catalog shells or a listing. The 23 affected REF rows remain in the CSV with page-specific evidence.
- Catalog descriptions came from product feature lists or the exact SKU's published part row. Gallery captions supplied descriptions for the publisher galleries. Stage 05 checked 12 unseen pages and recovered descriptions on 12, images on 11 and installation links on 7.
- Installation links were attributed to their model or series where the label supported the match. Images count as recovered when the REF image was empty or a placeholder. Existing full product images were left out of the enrichment cells.

### Top three gaps

1. Parts tables can sit behind tabs and model accordions. Expanding 208 model sections exposed the missing part rows.
2. An HTTP 200 response can render a catalog shell or category listing. Title and product-table checks identified 21 such URLs.
3. The catalog links to a submittal form and exploded drawings. No direct product spec-sheet or certificate links surfaced on the checked pages.

[Gap results CSV](06_run/output/gap-results.csv) · [Counts](06_run/output/gap-summary.json) · [Capture log](06_run/output/gap-capture.log) · [Skill gaps](skill-gaps.md)

## sample gap run (fixed proxy), second agent: collision note

A second agent was dispatched for the same host and proxy. It ran from 20:31 to 21:30 UTC, at the same time as the run above, and did not see that run until the end. **Its 21:27 build overwrote `06_run/output/gap-results.csv`.** The CSV the section above describes is lost; only its counts survive, in `gap-summary.json`. `gap-results.csv` now holds the second agent's build, identical to `gap2-results.csv`. The second agent's other files carry a `gap2-` prefix. Its edit to the shared `productsearch.tpicorp.com.json` was reverted to HEAD; the edited copy is `04_playbook/output/gap2-productsearch.tpicorp.com.json`.

| Stage (second agent) | Result |
|---|---|
| 02 | 141 REF URLs: 100 live catalog families, 20 publisher galleries, 21 dead (20 `/products/N?pcn=` shells, 474 series shell). See `gap2-product-urls.txt` and `gap2-dead-urls.tsv` |
| 04 | Added a `description` route (feature bullets) and a Documentation-panel instruction-PDF route. 3 learned pages replay clean (`gap2-learn-replay.json`) |
| 05 | 12/12 unseen pages matched: description 12, image 12, installation or O&M 5 (`gap2-check-12.json`) |
| 06 | 100/100 matched, 0 live requests: description 100, instruction PDFs 58, spec 0, certificate 0, image 97 |

| Outcome (`gap2-results.csv`) | Rows |
|---|---:|
| found | 1959 |
| page_only | 20 (publisher spin galleries) |
| not_found | 4 (474 series ×3, GUARD pcn shell) |
| unavailable / not_a_product | 0 / 0 |

Fields filled: spec sheet 0 · description 1959 · install guide 1527 · certificate 0 · image 1945. Capture: 141 URLs plus 6 recaptures; 1 tab; at least 5 s between loads; 0 blocks.

**Differences from the first run, so the coordinator can choose:**
- The second run applies family-level description and instruction PDFs to every row on the stated family URL, including replacement-part rows. That explains install guide 1527 here against 188 above. The first run held parent-only documents off parts rows, which is stricter.
- The second run did not expand nested model accordions (first run's G9), so 977 rows say "SKU not on default tab".
- The 19 pcn rows whose SKU appears in the RHG or THA family table are mapped to that table here. The first run counted them in its 23 non-product rows.
- Recommendation: keep the first run's stricter per-row attribution if its builder can be rerun. Otherwise use `gap2-results.csv` for description and image only.

Time: about 60 min. Top gaps: duplicate dispatch with no workspace lock (G13); Documentation tab-panel id varies in case (G14); stated pcn URLs render empty shells.

## sample gap2 run (fixed proxy, finished on fixed proxy)

**Status: done 2026-12-12 15:59 UTC.** Not committed (coordinator commits).

| Stage | gap2 check |
|---|---|
| 01_scope | pass: 2,442 REF rows (no_spec_sheet 2,319, no_description 123), 135 stated URLs, 54 url_note rows |
| 02_discover | pass 136 URLs (135 stated + TW Series from the site listing) |
| 03-05 | pass: playbook reused, no route change; capture smoke test HLA 13/13 REF SKUs |
| 06_run | pass: 135/136 URLs live, 1 empty catalog shell (line 75, 474 series, 3 tries), 0 blocks after 03:36 UTC |

**Outcomes** (`06_run/output/gap2-results.csv`, 2,442 rows, `gap2-summary.json`)

| Outcome | Rows | no_spec_sheet | no_description |
|---|---|---|---|
| found | 366 | 253 | 113 |
| page_only | 2,049 | 2,049 | 0 |
| not_found | 27 | 17 | 10 |

- Gap field filled: description 113/123; spec sheet 0/2,319 (TPI publishes no per-model spec sheet, only the blank "Specification & Submittal" form, G6/G12).
- Other fields: install guide 362, image 1,456, certificate 0.
- not_found 27: 10 url_note SKUs not on the site (below), 9 rows on the 474 shell page, 8 SKUs not in any tab of their live page.
- url_note 54: found 44 (305, 2600, 3200, TH/THSS on their series pages; 7200 series 27 rows after the 15:52 recapture), not_found 10.
  - Site search (header Search dialog, fixed proxy, 12 s apart, control TW146 = hit): TW155A, TW155E, TW255A, TW255D, CTW155B, CTW155C, UT5001, UT6001, UT8003 = "No results".
  - 30R: one hit, 3000 Series ceiling heater Accessories, which lists only 30R1, 30R2, 30R7, 30R8 (no exact 30R).
- Rows per capture source: lead 996, split 2 390, split 3 521, split 4 51, split 5 475.

**Timeline and blocks**
- 02:12-02:23 UTC: lead + 4 splits (5 proxies). BLOCK on fixed proxy at 02:23: three 60 s navigation timeouts in a row, no 403/429/captcha (G15).
- 03:10-03:36 UTC: lead alone, 1 tab, 10 s. Second BLOCK at 03:36: two timeouts in a row (G17). Parked.
- 15:43-15:49 UTC: splits 1-5 resumed lines 101-135 (res-b*.json), 0 blocks.
- 15:50-15:59 UTC, fixed proxy (lead finish): c01 = 7200 page + shells 90, 94 + 7 MODELS-section recaptures (G16), 10/11 OK; site search for 10 SKUs; c02 = the 9 lines that had only timeouts (11, 19, 27, 96, 99, 100, 112, 119, 120), 9/9 OK. 0 blocks, 0 timeouts on fixed proxy.

**Top 3 gaps**
1. G15/G17: productsearch.tpicorp.com stops answering after about 10 min at 5 proxies, and even at 1 tab on fixed proxy. Cap splits at 2-3 proxies for this host.
2. G10: empty catalog shell pages (the 474 series stays a shell on 3 tries over 14 h).
3. G6/G12: no spec sheets are published, so the 2,319 no_spec_sheet rows can only be page_only or install-guide fills.
