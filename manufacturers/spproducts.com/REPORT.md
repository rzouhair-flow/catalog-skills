# Report: spproducts.com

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

## sample gap-fill, 2026-12-11

- 01 `pass`, rung 1. The SP Products homepage confirms Wire Assemblies and Installed Products.
- 02 `pass 118 urls`, rung 1. Discovery found 123 scoped links, including five family index links kept separately. All six REF rows matched by exact product URL, including all four unresolved rows. REF had no populated SKU for any of the six rows. Discovery enumerated URLs; page-level SKU, sheet and image coverage are measured during survey/replay.
- 03 `fail: survey classified 29 image-based product pages as other (one additional URL returned 404)`, rung 1. The survey has 0 qualifying pages. The product body is an image and the orderable code is absent from the inspected HTML.
- 04–06 gated by 03. Full-run URL match and field coverage are unmeasured. Timing: about 10 seconds for 01, 64 seconds for 02 including proof, and 60 seconds for the survey plus roughly 30 seconds for the six reference pages.
- Reference-page HTML check: six exact URL matches, six product image links, zero orderable SKU values, and five unambiguous page-specific PDF candidates. The sixth PDF control points from IP11d to IP11c and needs document-content verification. The existing IP7 page's PDF control names the product PDF in its click handler and points to an SDS in its anchor; the handler URL is the product candidate.
- Top gaps are image-led pages falling outside survey recognition, PDF link conflicts between image/anchor/click handler, and lack of orderable codes in the inspected HTML.

| Unresolved row | Product page | Publisher's PDF control | Result |
|---|---|---|---|
| 421291 | https://www.spproducts.com/EZ3.html | https://www.spproducts.com/pdfs/EZ3.pdf | Candidate; title differs from the page ID |
| 421292 | https://www.spproducts.com/EZ3a.html | https://www.spproducts.com/pdfs/EZ3a.pdf | Candidate; graphic points to the combined EZ3-3a PDF |
| 421347 | https://www.spproducts.com/IP11d.html | https://www.spproducts.com/pdfs/IP11c.pdf | Ambiguous; button names IP11c, graphic names IP11d |
| 3911126 | https://www.spproducts.com/IP14b.html | https://www.spproducts.com/pdfs/IP14b.pdf | Candidate; page, graphic and button agree |

All four unresolved pages returned HTTP 200. Three page-specific candidates and one ambiguous candidate were recorded. All four require file proof (`needs_file`). No file contents were opened.
- Git staging on sample-runs failed because .git is mounted read-only.
- Scorecard (quality/usefulness out of 5): 01–02 contracts 4/5 for the scoped index and proofs; gate 5/5 for enforcing ordering; discovery 4/5 for finding all reference URLs; 03 contract 3/3 for requiring a valid sample without an image-led route; survey 2/2 for missing live image-led pages.

## sample resume from stage 03, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 | pass (prior) | 1 |
| 02 | pass 118 urls (prior), one subsequently identified dead publisher URL | 1 |
| 03 | fail: classifier recognized 0 of 30 live sampled pages after retry; 25 required | 1 |
| 04–06 | Gated by 03 | — |

- Retried the survey on the discovered detail list after excluding the known dead IP3C source URL from the survey input. All 30 sampled pages loaded. The classifier still marked all 30 other.
- Hand-written CSS route checks found titles on 30/30 and 20/20 pages, graphics on 30/30 and 20/20, and dedicated PDF anchor targets on 26/30 and 19/20 across the sample and unseen sets. The title can carry a repeated page identifier. A route hit counts a link, with conflicting destinations still flagged for file proof.
- Discovery had 6/6 REF URL matches, 0/6 orderable SKUs in the inspected HTML, 6/6 graphics and 5/6 unambiguous page-specific PDF candidates. For the four unresolved rows, EZ3, EZ3a and IP14b still have candidates. IP11d remains ambiguous because its button points to IP11c. No files were opened. Stage 06 coverage remains unmeasured.
- The survey and unseen checks took about 2 minutes at the two-second HTTP floor. Top gaps remain automatic recognition of image-led pages, conflicting PDF links and absent orderable identifiers. Scorecard (quality/usefulness out of 5) 03 contract 3/3, survey 2/2, CSS route check 5/4 for proving reachability on unseen pages.

## sample family-page decision resume, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 | pass (prior) | 1 |
| 02 | pass 116 candidate detail URLs; 2 404 source URLs excluded, 5 family indexes separate | 1 |
| 03 | pass 30/30 manually classified image-led details; 20/20 unseen route checks | 1 |
| 04 | pass 5 learned detail pages; 12 unseen URLs selected | 1 |
| 05 | pass 12/12 unseen detail pages; SKU unpublished in HTML | 1 |
| 06 | pass 116/116 | 1 |

- The five range indexes point to detail pages. The inspection established no HTML ordering table on those indexes. The 30-page classifier still reported zero, while manual title and graphic routes hit 30/30 sampled and 20/20 unseen pages. In 05 the dead IP27b URL was replaced with a fresh unseen page, yielding 12/12 titles, graphics and candidate links. The 12 unseen checks covered Installed Products. Wire Assemblies were included in the 20 unseen survey set and the full replay.
- Stage 06 replayed 116/116 detail pages in 3 chunks, with 116/116 graphic and title values, 103/116 dedicated PDF candidate URLs and 0/116 published HTML SKU values. All 6/6 REF rows matched by exact URL and had graphics. The replay captured 4/6 automated PDF candidates, plus IP7's distinct click-handler candidate, plus IP11d's ambiguous link. Neither of the two dead URLs was a REF target.
- Unresolved REF rows 421291 (EZ3), 421292 (EZ3a) and 3911126 (IP14b) have PDF candidates and require file proof. EZ3 has a conflicting browser title. EZ3a has an additional combined PDF link on its graphic. Row 421347 (IP11d) remains ambiguous because the dedicated control points to IP11c. No document contents were opened.
- The survey and unseen route checks took about two minutes. The 12-page replay and replacement took about 30 seconds. The final replay took about two minutes using the cached checks and 2-second HTTP pacing. The top gaps are the image-led classifier, conflicting document controls and HTML identifiers that cannot establish orderable SKUs. Scorecard (quality/usefulness out of 5) automatic survey 2/2, manual check 5/4, playbook 4/4, chunk replay 5/5.

## sample gap run (fixed proxy)

| Stage | Check |
|---|---|
| 02 | pass 3/3 REF URLs (stated, no redirects) |
| 03 | pass reuse; gap fields checked live 3/3 |
| 04 | pass reuse; description / install / certificates not published on these image-only pages |
| 05 | pass reuse (prior 12/12 unseen); REF = 3, so no 12 unseen REF pages exist |
| 06 | pass 3/3 captured, playwright_proxy browser, 5 s+ between loads |

- Rows in REF: 3. Outcomes: found 2, page_only 1, unavailable 0, not_found 0.
- Filled: spec sheet 2 (IP14b, IP7), description 0, install guide 0, certificate 0; image 3/3.
- Time about 3 min. Blocks: none.
- Top gaps: 1) pages are a single graphic, so no description text exists; 2) IP11d page's PDF button and title name IP11c (left out, needs human check); 3) IP7 publishes an SDS (msds/4-WAY-Fingers-MSDS(rev-2026).pdf), not counted as a certificate.

## sample gap2 run (fixed proxy)

| Stage | gap2 check |
|---|---|
| 02 | pass 135 stated URLs from 993 rows; 288 url_note rows: 96 matched by catalog number in the page graphic, 192 not_found ([map](02_discover/output/gap2-url-note-map.csv)) |
| 03 | pass reuse; description checked live: 0 body text, no meta description |
| 04 | pass reuse; no routes added (description not published) |
| 05 | pass reuse; prior 12/12 stands, no route change |
| 06 | pass 135/135 captured, 0 404, 0 blocks; offline replay 116 graphic_detail + 19 PFA/TE pages from the capture |

- Rows in REF: 1,281 (all `no_description`). Outcomes: found 0, page_only 1,089, unavailable 0, not_found 192.
- Filled: description 0, install guide 0, certificate 0; spec sheet link recorded 1,089, image 1,089.
- Per split (pages / REF rows on them): s1 (fixed proxy) 27 / 27; s2 (fixed proxy) 27 / 325; s3 (fixed proxy) 27 / 260; s4 (fixed proxy) 27 / 286; s5 (fixed proxy) 27 / 191.
- Time: about 20 min (02:19-02:40 UTC 2026-12-12). Blocks: none.
- Top gaps: 1) every page is one graphic + PDF buttons, so the description only exists as words inside the image (not transcribed); 2) 192 url_note rows have generic names (e.g. "Transition Couplings 6\"") that several families fit, and the site has no search; 3) page `<title>` is a stale template on many pages (EZ2 says EZ3-3a, PFA1/2/4/5/6 say PFA3), so matching uses URL and PDF name; EZ2/EZ3a also link EZ3-3a.pdf.
