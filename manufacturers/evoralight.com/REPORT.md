# Report: evoralight.com

## sample 01–06 run

| Stage | check.md | Rung |
|---|---|---|
| 01 | fail: assigned host redirects home to flexfireleds.com; both Évoralight detail URLs return 404 | 1 |
| 02–06 | Gated by 01 | — |

- REF 2 unresolved. Assigned host pages 0/2. 02 and 06 were not run. 06 matched count and field coverage are unavailable.
- Successor-site evidence: two candidates by name, no REF URL-level redirects and no original SKUs to compare. Candidate coverage: printed SKU 2/2, image metadata 2/2, directly linked PDFs observed 0/2. Both REF rows still lack a confirmed spec sheet. See [scope.md](01_scope/output/scope.md).
- Block: cross-host homepage redirect and 2 detail 404s. Rung 1 probes and follow-up took about 2 minutes, with a 10-second successor-site pace.
- Largest gap: the scope gate has no legacy-to-successor handoff.

## 2026-12-11 resume

| Stage | check.md | Rung |
|---|---|---|
| 01 | fail: assigned host redirects home to flexfireleds.com; both Évoralight detail URLs return 404 | 1, about 15 seconds |
| 02–06 | Gated by 01 | — |

- Rechecked 2/2 original detail URLs. Both returned 404 without redirects, with 0/2 product matches on the assigned host. The homepage alone redirects to Flexfire. [Probe log](01_scope/output/resume-probe.tsv)
- Recovered 0/2 sheets. The prior run identified two successor leads with SKU and image metadata on 2/2 and no PDF on 2/2. Original part equivalence is unconfirmed and 02/06 coverage is unavailable. The successor robots policy disallows all paths for ChatGPT-User. [Scope evidence](01_scope/output/scope.md)
- Top gaps are a homepage-only redirect, two dead detail URLs, and a successor-site robots opt-out.
- Scorecard (quality/usefulness): scope 4/4, clearly separates a homepage redirect from product-level identity. HTTP status probe 5/5, confirms both dead details.

## sample gap run (fixed proxy)

| Stage | check.md |
|---|---|
| 01 | gap: fail: 4/4 REF gallery URLs return 404 in browser |
| 02-06 | gated by 01 (no live pages to scope) |

- Rows in REF: 4 (all `gallery/*` category pages, no SKU). Outcomes: not_found 4.
- Filled: spec sheet 0, description 0, install guide 0, certificate 0, image 0.
- Time about 1 min, 4 browser loads at 5 s pace, rung 3 fixed proxy. Blocks: none (plain 404s).
- Top gaps: (1) host retired, homepage redirects to flexfireleds.com; (2) REF rows are gallery categories, not products; (3) no successor mapping for these rows.
- Results: [gap-results.csv](06_run/output/gap-results.csv)

## sample gap2 run (fixed proxy)

| Stage | Check |
|---|---|
| 01 | gap2: fail: 6/6 REF URLs return 404 in browser |
| 02-05 | gated by 01 (no live pages) |
| 06 | 6/6 REF rows in [gap2-results.csv](06_run/output/gap2-results.csv), all `not_found` |

- Scope: 6 rows, no SKU: 4 `gallery/*` pages (no_description), `photometric-ies-files` and `silicone-sealant-adhesive` (no_spec_sheet).
- Outcomes: not_found 6 (404). Filled: 0.
- 9 browser loads (3 retried once after a socket error / empty-body 404), 0 blocks, about 3 min.
- Top gap: host retired (moved to flexfireleds.com); REF rows are site pages, not products. No successor mapping.
