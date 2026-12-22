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

## sample lane C, 2026-12-11

| Stage | Check |
|---|---|
| 01_scope | fail: robots.txt requests visits during 00:00-04:30 UTC; current run is outside that window |
| 02_discover | Gated |
| 03_survey | Gated |
| 04_playbook | Gated |
| 05_check_12 | Gated |
| 06_run | Gated |

- Rung 1 HTTP. Discovery unmeasured URLs against 110 REF rows.
- 06 replay and per-field coverage (SKU, spec sheet, image) unmeasured unless listed below.
- New sheet links confirmed through replay: 0. REF rows pending full replay: 96. See [96 list](01_scope/output/sample-unresolved-ref.tsv).
- Block or gap: robots.txt requests visits during 00:00-04:30 UTC; current run is outside that window. Elapsed 95 s. See [skill gaps](skill-gaps.md).
- Commit status: pending write access to the shared Git index.

## sample D8 visible-browser rerun, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 Scope | pass | 2, visible Playwright |
| 02 Discover | pass 37 urls (family pages and live SKU pages) | 2, visible Playwright |
| 03 Survey | pass flagged: sku series on family pages; 25/25 rendered product and family pages checked | Cached browser HTML |
| 04 Playbook | pass | Cached browser HTML |
| 05 Check 12 | pass flagged: sku series on family pages; 12/12 held-out pages, 12/12 compared values | Cached browser HTML |
| 06 Run | pass 37/37 (24 families, 13 SKU pages) | Offline replay |

- The US sitemap returned 27,923 entries, of which 854 shared the stored REF family paths. Discovery validated 37 targeted current URLs in relevant families. It excluded the catalog listings and unverified branch-wide variants. No current main-catalog replay page or listed child URL matched an exact REF SKU or URL. Two same-name strap candidates have different printed model numbers. See the [discovery comparison](02_discover/output/sample-ref-comparison.md) and [REF ledger](06_run/output/ref-match.json).
- Replay collected a SKU or family series code, an image link and a PDF link on 37/37 pages. The playbook identified 440 unique published option links across the family tables. These links represent current options in scope. No PDF or image was opened as part of the links-only replay. See [field coverage](06_run/output/field-coverage.json).
- One of the 96 unresolved REF rows has a confirmed US manufacturer page and sheet link. REF 98109 is SPEC46273, confirmed by the US CableTech heading, construction data and Download PDF control. The separate publisher subdomain is supplementary evidence, outside the 37-page main catalog replay. [US product page](https://cabletechsupport.southwire.com/en/tile/2/spec/46273/?country=US) · [PDF link](https://cabletechsupport.southwire.com/cablespec/download_spec/?spec=46273&country=US).
- The remaining 95 rows comprise 40 branded 404s on the stored US URLs and 55 Canadian REF records with no exact US counterpart and sheet substantiated. Published family links, names, or six-digit stock prefixes are leads for some records. They do not identify the exact requested package. The 10 previously verified rows and four placeholders retain their baseline status. See the [per-row ledger](06_run/output/ref-match.json).
- About 22 minutes elapsed. Visible loading used a single isolated tab and a 10.2-second gap. No browser block occurred. All replay inputs were cached and stage 06 made zero requests. The browser context was closed. See the [capture log](06_run/output/capture.log).

| Contract and command | Quality / usefulness (1–5) | Observation |
|---|---|---|
| 01 Scope and robots | 5 / 5 | D8 preserved the HTTP-only window and allowed the paced visible-browser run. |
| 02 Visible discovery | 4 / 5 | Product sitemap and family rows yielded reproducible current scope. Many REF URLs were stale. |
| 03 Survey and CSS check | 3 / 5 | Automatic classification missed the templates. CSS checks verified the fields in cached HTML. |
| 04 Learned replay | 4 / 5 | Separate part and family routes retained exact identifiers and PDF labels. |
| 05 Held-out replay | 5 / 5 | 12/12 held-out pages passed and 12 source values agreed. |
| 06 Chunked replay | 5 / 5 | One complete chunk, zero unmatched pages and zero replay network requests. |

The top gaps were the HTTP visit-window assumption, stale REF variant URLs, and product classification without the Southwire's SPEC and SKU layout. See [skill gaps](skill-gaps.md). The coordinator owns the commit.

## sample gap run (fixed proxy)

Result: [gap-results.csv](06_run/output/gap-results.csv), 3,098 rows (one per REF row), built from the 06 replay of the browser captures.

| Stage | gap check.md |
|---|---|
| 01 Scope | pass (earlier run; D8: Visit-time binds plain HTTP only; browser at 10.5 s per page = robots Request-rate 1/10) |
| 02 Discover | pass 3098/3098 REF URLs opened; 2,500 unique live pages, 583 dead (branded 404) |
| 03 Survey | pass: same part/family templates; new fields read by hand in the live DOM |
| 04 Playbook | pass: `gap-www.southwire.com.json` adds description, install_guide, certificates routes |
| 05 Check 12 | pass flagged: install_guide 0/12, certificates 0/12 (none on those pages); 12/12 pages, 48/48 values ok |
| 06 Run | pass 2,500/2,500 replayed offline, 0 requests, 1 unmatched (MC15) |

| Outcome | Rows |
|---|---|
| found | 2,470 |
| page_only | 34 |
| unavailable | 11 (10 SPEC family URLs now redirect to one other SKU; MC15 page has no product template) |
| not_found | 583 (branded 404, most after the CA to US locale redirect) |
| not_a_product | 0 (none in REF) |

| Field filled | Rows |
|---|---|
| spec sheet | 1,919 |
| description | 1,853 |
| install guide | 141 |
| certificate (EPD declarations) | 76 |
| image (REF had none) | 2,089 |

| Capture range (D9 split) | Lines | found / page_only / unavailable / not_found |
|---|---|---|
| lead, fixed proxy (incl. 272 recaptured) | 0-1067 + 272 | 1,208 / 19 / 5 / 108 |
| split-2, fixed proxy | 1068-1575 | 440 / 8 / 0 / 60 |
| split-3, fixed proxy | 1576-2083 | 356 / 0 / 0 / 62 |
| split-4, fixed proxy | 2084-2591 | 239 / 7 / 6 / 168 |
| split-5, fixed proxy | 2592-3097 | 227 / 0 / 0 / 185 |

- Time: about 6 h 50 min (2026-12-11 20:32 to 2026-12-12 03:20 UTC), including a 45 min cool-down.
- Block: once. fixed proxy hit a silent block at 01:20-01:41 UTC: every page load timed out, with no block page and no 403. All ranges stopped (D9). After the cool-down, the lead recaptured the 272 open lines alone on fixed proxy, 1 tab, 10.5 s per page, with 0 timeouts. See [skill gaps](skill-gaps.md) sample-6.
- Collision: a duplicate Codex agent worked this host from 20:30 to 21:31 UTC. It left `02_discover/output/gap-browser/`, `gap-status.jsonl` and `gap-batches.tsv`. This run did not write or use them, and no file names collided.
- All CA (`/ca/en-ca/`) REF URLs redirect to the US page on this proxy. The result keeps the US URL as `product_url`.
- Top 3 gaps:
  1. 583 REF URLs are dead (branded 404). The Southwire sitemaps do not list them.
  2. The install-guide label regex first matched a generic CableTech web link and training manuals. It is fixed in the playbook.
  3. Capturing 3,098 pages needed a background loop in the browser plus drains (sample-7). Parallel proxies triggered the silent block (sample-6).

## sample gap2 run (fixed proxy)

Result: [gap2-results.csv](06_run/output/gap2-results.csv) (one line per REF row, last column `gap`) and [gap2-summary.json](06_run/output/gap2-summary.json): 13,860 rows. Built from the 06 replay of every gap2 browser capture (solo/, solo2/, the earlier lead and splits), the engine cache and the first gap run.

| Stage | gap2 check |
|---|---|
| 01-05 | reused from the first gap run (pass); the gap playbook `gap-www.southwire.com.json` is unchanged, so no new 05 proof |
| 02 Discover | 12,711 REF URLs in `gap2-ref-urls.txt`; 326 REF URLs left out by the lead were reused from the cache (271) or the first-run 404 list (55); 630 rows have no URL (url_note) |
| 06 Run | [pass](06_run/output/gap2-check.md) 10,769/10,769 live pages replayed offline, 0 requests, 7 unmatched |

| Outcome | Rows |
|---|---|
| found | 1,308 |
| page_only | 9,966 (live page; the missing field is not published, mostly no Features & Benefits text) |
| unavailable | 6 (SPEC family URL redirects to one other SKU) |
| not_found | 2,580: 1,944 branded 404 (incl. 55 from the first run), 618 url_note, 18 timed out on fixed proxy |

| Gap | Rows | Filled (found) |
|---|---|---|
| no_spec_sheet | 631 | 243 |
| no_description | 13,229 | 1,065 |

| Field filled (all rows) | Rows |
|---|---|
| spec sheet | 11,012 |
| description | 1,082 |
| install guide | 45 |
| certificate (EPD declarations) | 1,932 |
| image | 10,989 |

| Capture source | Rows | found / page_only / unavailable / not_found |
|---|---|---|
| solo, fixed proxy (todo lines 0-6444 + 25 retries) | 6,534 | 1,045 / 4,741 / 3 / 745 |
| solo2, fixed proxy (lines 7700-12710) | 5,112 | 27 / 4,130 / 3 / 952 |
| solo2 todo-b, fixed proxy (handoff, lines 6603-7699) | 1,097 | 4 / 902 / 0 / 191 |
| earlier lead t00 + split-2 + split-3 | 161 | 1 / 141 / 0 / 19 |
| engine cache / first-run 404 | 326 | 231 / 40 / 0 / 55 |
| url_note (no URL) | 630 | 0 / 12 / 0 / 618 |

- Time: fixed proxy solo 2026-12-12 19:19 to 2026-12-13 02:01 UTC, about 6 h 40 min for 6,470 loads (log: `gap2-capture/solo/progress.txt`).
- Method: batch 000 used full render (36 s/page, 25% timeouts). From batch 001 on: same-origin `fetch()` + DOMParser in the open tab, checked field-for-field against the render on 6 pages. See [skill gaps](skill-gaps.md) sample-8.
- Pace followed each user decision: 2 s/4 tabs (001), strict tier 5 s/tabs 1-6 (002-005), then the 2 s test from 006 (PACE-TEST 2s: 100 loads, 0 timeouts, 0 429, 2.3 s/page). Back-off was automatic (timeout raises the level; 50 clean loads step it down).
- Blocks: none. 0 x 403, 0 x 429, 0 captcha on fixed proxy. 25 timeouts or "Failed to fetch" errors were all retried OK (17 x 200, 8 x 404).
- url_note: site search is robots-Disallowed, so these rows were matched against the stock-number grids on the family pages. 12 rows resolved (stock # printed on SPEC44020). The 6-digit REF numbers are not printed on any of the 10,769 pages. See sample-9.
- Top 3 gaps:
  1. 9,966 live pages publish no Features & Benefits text. The description gap stays open for most building-wire SKUs.
  2. 618 url_note rows have no exact evidence on the site. They need the 8-digit Southwire # from catalog.
  3. 18 lines (5085-5119) timed out on fixed proxy and were outside every assigned range, so they were not reloaded.
