# 07_links - follow the discovery map to the end, then document links

One job: every field of `source-map.csv`, for every product, read from the place discovery found it. The gate
to 08 runs `follow_map.py check`: a skipped route stops the pipeline, whatever `check.md` says.

**Order, always:** rank 1 of the map -> rank 2 -> ... -> LAST RESORT, a new route, only for a product and field
where every mapped route was tried and failed ([rule 2.8](../../../_shared/rules.md#2-links-only-files-opened-only-for-discovery-reading-or-proof)).

## Inputs
- Working (this run): `<M>/01_scope/output/rows.csv`
- Working (this run): `<M>/00_worth/output/source-map.csv` (fields to read from documents and index pages)
- Reference (every run): `_shared/rules.md` (section 2)
- Reference (every run): `.agents/skills/catalog-verify/references/verdicts.md` (spec-sheet ladder, document types)

Do NOT load: PDFs into your context, the spec-resolve skill. `follow_map.py docs` reads them for you.

## Process
1. `uv run python _tools/gate.py <M>/07_links`; on failure repair the prerequisite and rerun the gate (rule 5.2).
2. Follow the map (all products of 06, stored rows or not):
   a. `.venv/bin/python _tools/follow_map.py plan <slug>` shows each field and its routes in order.
   b. `.venv/bin/python _tools/follow_map.py docs <slug>` reads the document fields with the model tested for this site.
      Add `--cache-only` when the run is restricted to saved evidence. The command reads saved text and leaves unverified document routes open.
   c. Routes marked `hand` (images, configurators, index pages): read them yourself, `follow_map.py log ...` each answer.
   d. `.venv/bin/python _tools/follow_map.py check <slug>`: fix every STOP line and repeat until it prints `map followed`.
   e. LAST RESORT, only for what is still missing after d: look for a new place (another page type, document type, the
      page's own data). It works: add it to `source-map.csv` as the last rank with `how` starting `new route:`, use it on
      every product still missing the field, log it, run d again. Never past a refusal, never a composed URL or built SKU.
   Steps 3 to 6 need stored rows: `rows.csv` missing or only a header, skip to step 7.
3. `uv run python -m catalog_skills.capacity --want fetch=1`; start only if granted.
4. `uv run python -m catalog_skills.links_only --input <M>/01_scope/output/rows.csv --out-dir <M>/07_links/output --delay 0 > <M>/07_links/output/stdout.json`
5. Compare `documents_by_type.spec_sheet` with the spec-sheet count in 06 replays. Far fewer
   (links_only types only `.pdf`-like links): note it on line 2 of `check.md` and add a skill-gaps row; 06 is the better source.
6. **Signed or expiring links** (query holds `X-Amz-`, `Signature=`, `Expires=`, `token=`, `sig=`,
   `Key-Pair-Id`, `Policy=`; or a link that stops working on a re-read):
   `grep -ciE 'X-Amz-|Signature=|Expires=|[?&]sig=|[?&]token=|Key-Pair-Id|Policy=' <M>/07_links/output/documents.csv`
   and the same on 06's replays. Never download to keep a copy: record the product page URL as the
   lasting source and mark the link `signed` in `signed-links.csv` (page URL, field, link); the link is
   re-read from the page when needed. A version stamp (e.g. `?abl_version=`) is not a signature.
7. **Fields only inside documents** are step 2b. It uses the text discovery saved, streams unread PDFs once (40 MB cap),
   keeps the text and deletes the file. Paid OCR is spend (rule 4).

## Outputs
- `summary.json`, `documents.csv` and the per-row files `links_only` writes, `stdout.json` -> `output/`
- `signed-links.csv` (may be empty), `needs-extract.csv` (may be empty)
- `route-log.csv` (every route tried, with its result), `coverage.csv` -> `output/`

## Check
Write `output/check.md`: `pass` only if `follow_map.py check` prints `map followed` and, with stored rows, `summary.json` shows `pdfs_downloaded` 0 and `rows`
equal to the data rows of `rows.csv` (`tail -n +2 <M>/01_scope/output/rows.csv | wc -l`), and both
`signed-links.csv` and `needs-extract.csv` exist; else `fail: <why>`.
Line 2: `signed <n>, needs_extract <n>` (0 is a valid answer).
