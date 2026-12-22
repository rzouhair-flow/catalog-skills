# Report: techlight.com

## sample 01–06 run

| Stage | check.md | Rung |
|---|---|---|
| 01 | pass | 1 |
| 02 | pass 36 urls | 1 |
| 03 | fail: survey classifies ASP product details as other after 3 rounds | 1 and cached replay |
| 04–06 | Gated by 03 | — |

- REF 1 unresolved. Discovery found 36 detail URLs. REF match 1/1 by exact URL, printed SKU 1/1, main image link 1/1, dedicated sheet link 0/1. [B15 evidence](02_discover/output/ref-match.md) includes a separate general brochure link, whose B15 coverage was not verified.
- Stage 03 fetched 30/30 with zero errors. Route-only check found SKU and description 30/30, image 0/30. The mandatory survey check did not recognize those pages as products. Stage 06 has no matched count or field coverage.
- Recovered 0 dedicated sheets. B15 remains unresolved because the publisher detail lists product images only and the public materials index offers a shared bracket brochure.
- About 4 minutes from scope through survey on HTTP and cache. No HTTP block.
- Top gaps: generic discovery skips the ASP listing, survey rejects its product detail layout, and the minimum survey plus unseen-check quotas exceed the catalog's 36 URLs.

## 2026-12-11 resume

| Stage | check.md | Rung |
|---|---|---|
| 01 | pass, carried forward | 1 |
| 02 | pass 36 urls, carried forward | 1 |
| 03 | fail: survey classifies ASP product details as other after 3 rounds | 1 and cached replay, about 1 minute on resume |
| 04–06 | Gated by 03 | — |

- Fixed the image selector and proved SKU, name and image routes on 6/6 URLs outside the original 30-page sample. Zero fetch failures. [Route check](03_survey/output/resume-route-check.json)
- 02 matched 1/1 of the REF against 36 URLs. B15 remains at SKU 1/1, image 1/1 and dedicated sheet link 0/1. The shared brochure remains a lead pending in-file verification. 06 coverage is unavailable. [REF evidence](02_discover/output/ref-match.md)
- Top gaps are ASP detail classification, 36 published URLs versus the minimum combined 37 survey and check URLs, and undocumented CSS attribute syntax.
- Scorecard (quality/usefulness): survey 2/2, fetches succeed while page kinds are misclassified. Route check 4/5, all three routes pass on the six holdout URLs after correcting the attribute syntax.

## Family-page rule rerun

| Stage | check.md | Rung |
|---|---|---|
| 01 | pass, carried forward | 1 |
| 02 | pass 36 urls, carried forward | 1 |
| 03 | pass flagged: manual CSS survey, 30 training pages and 6 held-out pages | 1 and cache |
| 04 | pass flagged: 6 held-out pages available of 12 requested | 1 and cache |
| 05 | pass flagged: 6/6 held-out pages, 12-page target unavailable | 1 and cache |
| 06 | pass 36/36 | Cached links-only replay |

- 36 URLs against 1 REF. Replay found SKU, name and image on 36/36 and dedicated sheet links on 35/36. Zero unmatched pages and zero live replay requests. [Replay summary](06_run/output/caaa.json.log)
- The B15 REF matched by URL, with SKU and image 1/1 and dedicated sheet link 0/1. The resources brochure remains a lead. B15 is the sole detail URL without a dedicated sheet link. [REF comparison](06_run/output/ref-match.md)
- About 2 minutes of active checks. Top gaps are ASP survey classification, the fixed holdout size on small catalogs, and instructions for CSS attribute routes.
- Scorecard (quality/usefulness): manual survey check 4/5, validates common routes despite the automatic classifier. Playbook replay 5/5, matched every page and left B15's missing sheet visible. Chunk runner 5/5, completed one chunk without fetching attachments.

## sample gap run (fixed proxy)

| Stage | check.md |
|---|---|
| 01 | pass, carried forward |
| 02 | gap: pass 1 url (REF B15, live 200) |
| 03-04 | carried forward; page has no description/install/cert blocks to route |
| 05 | gap: pass flagged: 1/1 REF page, 12-page target unavailable |
| 06 | gap: pass 1/1 (page_only) |

- Rows in REF: 1. Outcomes: page_only 1.
- Filled: spec sheet 0, description 0, install guide 0, certificate 0, image 1 (already stored).
- B15 page text: "NO ADDITIONAL PRODUCT INFO AVAILABLE..." (name + image only).
- Time about 1 min, 1 browser load, rung 3 fixed proxy. Blocks: none.
- Top gaps: (1) maker publishes nothing beyond image for B15; (2) shared bracket brochure (TL_AdaptorBroch.pdf) still unverified for B15; (3) 12-page check quota exceeds REF size.
- Results: [gap-results.csv](06_run/output/gap-results.csv)

## sample gap2 run (fixed proxy)

| Stage | check.md |
|---|---|
| 01, 03-05 | carried forward (pass) |
| 02 | gap2: pass 2 urls |
| 06 | gap2: pass 2/2 |

- Rows in REF: 2. Outcomes: page_only 1 (LV-Wiring), not_found 1 (POLESTP).
- LV-Wiring: page offers only the "Wiring Instructions" PDF (recorded as install guide); no spec sheet.
- POLESTP: specpage msi=1547 is an empty shell; STP absent from the Poles listing, so the product is retired.
- Filled: spec sheet 0/1, description 0/1, install guide 1, certificate 0.
- Time about 2 min, 3 page loads, rung 3 fixed proxy. Blocks: none.
- Results: [gap2-results.csv](06_run/output/gap2-results.csv)
