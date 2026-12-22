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
| 01_scope | fail: HTTP 200 serves a JavaScript shell with no catalog links; headless Playwright MCP requires approval and approvals are disabled |
| 02_discover | Gated |
| 03_survey | Gated |
| 04_playbook | Gated |
| 05_check_12 | Gated |
| 06_run | Gated |

- Rung 1 HTTP and 2 attempted. Discovery unmeasured URLs against 40 REF rows.
- 06 replay and per-field coverage (SKU, spec sheet, image) unmeasured unless listed below.
- New sheet links confirmed through replay: 0. REF rows pending full replay: 40. See [40 list](01_scope/output/sample-unresolved-ref.tsv).
- Block or gap: HTTP 200 serves a JavaScript shell with no catalog links; headless Playwright MCP requires approval and approvals are disabled. Elapsed 29 s. See [skill gaps](skill-gaps.md).
- Commit status: pending write access to the shared Git index.

## sample visible-browser resume, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 | pass | 1 then 2 |
| 02 | fail: gap sample-2: 0 standalone product URLs; 1 family URL publishes all 40 exact variants | 1 then 2 |
| 03–06 | Gated by 02 | — |

- The rendered [catalog](https://linearsolutionsinc.com/products) lists 22 families. Only [PVC Elbows](https://linearsolutionsinc.com/products/PVC%20Elbows) is in scope. Its 40 technical rows have no child links or row controls.
- Discovery comparison against 40 REF rows: 40/40 exact SKUs at the REF family URL, 0/40 published child URLs, 0/40 SKU-specific images, 0/40 spec-sheet links. The family page has five filter illustrations. See [parts](02_discover/output/family-parts.csv) and [SKU comparison](02_discover/output/sku-differences.txt).
- Sheet status: 0 recovered, 40 absent from the published family table and [technical specification index](https://linearsolutionsinc.com/technical-specs). The index lists PVC Conduit and other elbow families but no PVC Elbows sheet. Full catalog was listed and left unopened under links-only rules. The 40 affected rows are in [REF ledger](01_scope/output/sample-unresolved-ref.tsv).
- 06 comparison unavailable. Visible-browser access succeeded; the remaining gate is the absence of standalone pages. Discovery catalog and technical index capture took 10.5 s at 5 s pacing.
- Gaps: HTTP shell conceals links, product discovery requires standalone URLs, HTML replay requires an import. See [skill gaps](skill-gaps.md). Coordinator owns the commit.

| Contract and command | Quality / usefulness (1–5) | Observation |
|---|---|---|
| 01 Scope and visible Playwright | 5 / 5 | Rendered the official publisher and exposed the Products menu. |
| 02 Discover and scrape.py | 2 / 2 | Correctly showed zero HTTP links; the family-only catalog has no route through the standalone-page gate. |
| Browser capture and family_explode | 5 / 5 | Extracted all 40 printed variants from one saved browser page. |

## sample family-page decision rerun, 2026-12-11

| Stage | Check | Rung |
|---|---|---|
| 01 | pass, carried forward | HTTP then visible browser |
| 02 | pass 1 url (family page, 40 published variants) | Prior visible browser proof |
| 03 | pass flagged: family page, 1/1 in-scope URL and 40 printed SKU rows | Cached browser HTML |
| 04 | pass flagged: family page, 1 available check URL | Cached browser HTML |
| 05 | pass flagged: family page, 1/1 replayed, 12/12 sampled SKU values agree | Cached browser HTML |
| 06 | pass 1/1 (family page, 40/40 REF SKUs) | Offline replay |

- One scoped family URL serves all 40 REF rows. The replayed SKU and description pairs agree with all 40 REF values. The exact child ledger is [family-parts.csv](06_run/output/family-parts.csv).
- Page coverage: SKU, description and family image 1/1 each. The image is the Type filter's PVC Elbows illustration. REF coverage: 40/40 SKU and description pairs, 0/40 row-level images and 0/40 direct sheet links.
- All 40 REF rows still lack a verified sheet. The family table and technical index exposed no PVC Elbows sheet, and the sitewide catalog was left unopened. See the [40 rows](01_scope/output/sample-unresolved-ref.tsv).
- The scope contains one URL, so 05 reused it and checked 12 table values against independent extraction. There were no unseen pages. The offline replay made zero network requests. No browser block occurred.
- The rerun took about 2 minutes including checks. Main gaps were the static HTTP shell, minimum-page checks for a one-family scope, and plain-table child extraction. See [skill gaps](skill-gaps.md). The coordinator owns the commit.

## sample gap2 run (fixed proxy)

| Stage | Check |
|---|---|
| 01–05 | pass, reused (family-page playbook, no route changes, so no 05 re-proof) |
| 06 | 177/177 REF rows written to [gap2-results.csv](06_run/output/gap2-results.csv), [summary](06_run/output/gap2-summary.json) |

- Scope: 177 REF rows, all `gap = no_spec_sheet`, 0 `url_note`. They sit on 9 family pages. PVC Elbows (40 rows) was reused from the first-run cache. The other 8 were captured live in a rendered browser at a 10 s pace: lead 2 pages, s2 2, s3 2, s4 1, s5 1. Plus 1 lead probe load. 0 blocks, 0 captchas.
- Outcomes: found 27, page_only 150, not_found 0. 177/177 REF SKUs appear verbatim in their family tables.
- Filled: spec sheet 27, description 0 (no row needed one), install guide 0, certificate 0, image 0.
- The 27 found rows are all Galv Elbows. They point to the family-level "Download Rigid Elbow Spec Sheet (PDF)" link (`/assets/90___degree_rigid_elbow__2_-DFMqs6yt.pdf`), one PDF for the whole family. The file name says 90° rigid elbow, but the page shows it as the sheet for every elbow angle and sweep.
- No spec, install or certificate link on the other 8 families. The page images are filter illustrations (Color, Degrees, Type), not row images, so image_url was left blank (REF already has one).
- Per split: lead 96 rows (Colored EMT 69, Galv Elbows 27), s2 24, s3 14, s4 1, s5 2, cache 40.
- Time about 20 min. Top gaps: (1) no engine route for family-level "category-resources" PDFs, so the result was built with a one-off parse; (2) PVC Elbows came from cache, not reloaded; (3) the site-wide catalog PDF in the nav is not a per-family sheet and was not counted.
