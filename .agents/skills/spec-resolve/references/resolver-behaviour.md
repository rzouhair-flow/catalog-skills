# Spec resolve: what the resolver does and why

Matcher rules, title-block drawings, URL-pattern breaker, page links before guesses, links first.

## Rules the resolver enforces (do not relax them by hand)

* A key needs a digit and 4+ characters; description words never match.
* A code never matches inside a longer code (`64337` is not `64337-068`).
* Index and contents pages never count as evidence.
* An exact row needs 3+ technical values, more values than other codes.
* Identity bridges use identifier fields only (pcn, part, model, upc...),
  never `table`/`name`/`family`: "fits model X" is not "is model X".
* A bridged row that prints a longer variant of the SKU is held as a conflict.
* Garbled text layers are flagged `pdf_text_layer_garbled_check_visually`.
* `hold_reason` in a manufacturer rule (e.g. brand coverage unconfirmed)
  keeps its rows verified but out of the confirmed count.

## Drawings made for one part: title-block match

A drawing whose own document number (file name, `DocNm`, `DocumentID`) IS the part code,
and which prints that code, is part-specific even without a spec row
(`title_block_match()`). Count it as verified, but always flag how:
`verification_method = drawing_title_block_match`, flag `no_spec_row_title_block_only`,
plus `ocr_text_check_visually` when the text came from OCR or a vision model. Report these
in their own column, never merged into `exact_row` counts.

## Learned URL patterns have a circuit breaker

Each `url_templates` pattern is a guess per row, and every miss costs the polite delay.
The resolver drops a pattern for the rest of the run once it has missed >=95% of at least
40 guesses (`template_skipped_dead` in the summary), and tries the best-paying pattern
first. Before this, 8 Hubbell patterns made 7,105 guesses, 6,908 of them 404s: ~6 h.
Never run a long batch with `--quiet` and no progress line: a stuck pattern looks like work.

## Product page before guessing

The product page is read before any learned URL pattern. A page often links several PDFs:
one named with the product code (a drawing) and the spec sheet under an internal name.
Every PDF the page itself labels "Specifications" / "Spec sheet" / "Data sheet" (link text,
JSON key, or file name) is a candidate, even with an opaque name. Example: Hubbell
`CRT-15S` -> `hubbellcdn.com/specsheet/BUSH-MER-SF-EN-03933.pdf`. Guessing patterns comes
after that, under the circuit breaker.

## Links first, download only for proof

Downloading a PDF is for PROOF, not for collecting. Decide per row before running:

| Row | Mode |
|---|---|
| In the counted scope, needs proof | `resolve`: stream the PDF once per URL (capped at 40 MB, oversize remembered), read the code, keep page text + sha256, delete the PDF |
| Out of scope, staging, or "just collect" | `links_only`: product pages only, every document link typed, fallback ladder, **no PDF opened** |
| Full brand catalogs over the cap | keep the link; look up the page only when a row needs it |

```sh
uv run python -m catalog_skills.links_only --input rows.csv --out-dir runs/<job>/links \
  [--skip-verified runs/<job>/verified.csv]
```
Measured: a sample run verified everything and pulled 37 GB over 942 requests for 220
held rows; links-only reads pages only.
