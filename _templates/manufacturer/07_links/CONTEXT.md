# 07_links - document links for stored rows, no downloads

One job: for every stored row, the document links its product page shows and the spec-sheet
fallback, without opening a file.

## Inputs
- Working (this run): `<M>/01_scope/output/rows.csv`
- Working (this run): `<M>/00_worth/output/source-map.csv` (fields to read from documents and index pages)
- Reference (every run): `_shared/rules.md` (section 2)
- Reference (every run): `.agents/skills/catalog-verify/references/verdicts.md` (spec-sheet ladder, document types)

Do NOT load: PDFs, the spec-resolve skill (downloads are proof, not collection).

## Process
1. `uv run python _tools/gate.py <M>/07_links`; non-zero exit: stop.
2. No `rows.csv` in 01: write `pass skipped: no stored rows` and go to 08.
3. `uv run python -m catalog_skills.capacity --want fetch=1`; start only if granted.
4. `uv run python -m catalog_skills.links_only --input <M>/01_scope/output/rows.csv --out-dir <M>/07_links/output --delay 2 > <M>/07_links/output/stdout.json`
5. Compare `documents_by_type.spec_sheet` with the spec-sheet count in 06 replays. Far fewer
   (links_only types only `.pdf`-like links): note it on line 2 of `check.md` and add a skill-gaps row; 06 is the better source.
6. **Signed or expiring links** (query holds `X-Amz-`, `Signature=`, `Expires=`, `token=`, `sig=`,
   `Key-Pair-Id`, `Policy=`; or a link that stops working on a re-read):
   `grep -ciE 'X-Amz-|Signature=|Expires=|[?&]sig=|[?&]token=|Key-Pair-Id|Policy=' <M>/07_links/output/documents.csv`
   and the same on 06's replays. Never download to keep a copy: record the product page URL as the
   lasting source and mark the link `signed` in `signed-links.csv` (page URL, field, link); the link is
   re-read from the page when needed. A version stamp (e.g. `?abl_version=`) is not a signature.
7. **Fields only inside documents** (the recipe marks them `in_document`, e.g. ordering codes or specs
   printed only in the spec sheet): write `needs-extract.csv` (page URL, field, document URL), only
   for document URLs robots.txt allows (rule 3.1; a disallowed path stays a link). Extraction runs
   for every field `source-map.csv` lists with a document source (rules 2.7), otherwise only when the
   user asks: once per URL, streamed, 40 MB cap; text layer first, OCR only when the
   text layer is empty or garbled (paid OCR is spend, rule 4); keep the extracted text and tables,
   `sha256`, URL and fetch date; then delete the file. A rerun skips an unchanged `sha256`. Today's
   engine (`spec_resolve`) keeps fetched PDFs in `runs/_cache/`: delete them after extraction and log
   a skill-gaps row (no `--delete-after` yet).

## Outputs
- `summary.json`, `documents.csv` and the per-row files `links_only` writes, `stdout.json` -> `output/`
- `signed-links.csv` (may be empty), `needs-extract.csv` (may be empty)

## Check
Write `output/check.md`: `pass` only if `summary.json` shows `pdfs_downloaded` 0 and `rows`
equal to the data rows of `rows.csv` (`tail -n +2 <M>/01_scope/output/rows.csv | wc -l`), and both
`signed-links.csv` and `needs-extract.csv` exist; else `fail: <why>`.
Line 2: `signed <n>, needs_extract <n>` (0 is a valid answer).
