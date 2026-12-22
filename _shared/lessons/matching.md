# Lessons: Resolver matching rules

Why the spec-resolve matcher accepts or rejects a row; URL-pattern guessing.

- The native table parser returned zero candidates for a sheet with a valid standalone part-number label. Check labeled parts against the product heading before treating a zero-table sheet as missing a code.
- TPI's search API returned part descriptions ("FAN BLADE", "MOTOR") in its model field and the parent model a part fits in `table`. Bridging every sibling value matched generic words and tied parts to whole heaters (279 claimed, ~180 wrong). Bridge only identifier-named fields, require a digit, and drop a field that yields more than one value for the SKU.
- A code-and-page-number density rule flagged 11 dense TPI product tables as index pages. Detect index pages by their header ("Product Index Listing", repeated MODEL PAGE columns); keep density only as a high backstop.
- A token boundary that allowed a trailing hyphen let `64337` match `64337-068`. A key must not be followed or preceded by a separator plus an alphanumeric. Hold a bridged row that prints a longer variant of the SKU.
- A kit row (six component codes, three weights) passed the 3-value bar. Require more technical values than other codes on the line, and count spaced model codes (`UHP 24-P`) as codes.
- Field batch (example, 1,000 rows): an index line with dot leaders ("A8110 ..... 74 K5039 ..... 56") passed as a ratings row; its numbers are page numbers. And code-first side-by-side tables lent a neighbour's cells to the key. Reject dot-leader lines; in code-first layouts cut the row at the next code of the same shape.
- TPI discovery ranked 30 instruction sheets above the two real catalogs: the catalog name was only in the link's `title` attribute and the cap was hit first. Rank PDFs by link label + title, and skip instructions/OIPM/owner manuals.

## Dead URL patterns burned 6 h (2026-12-10)
- Non-example run: 8 Hubbell url_templates x 2,552 rows -> 7,105 guesses, 6,908 x 404, at 2 s each.
- Detection: per-domain status counts from the cache (`*.meta.json`), not the run log (it was --quiet).
- Prevention: per-template breaker (>=40 tries, <5% found -> skip), best pattern first; no --quiet on long runs.

## Page-linked spec sheet ignored, then guessed (2026-12-10)
- Hubbell page linked CRT-15S.pdf (drawing, code in name) + BUSH-MER-SF-EN-03933.pdf (spec sheet, opaque). The finder kept only code-named files, then guessed 8 URL patterns: 10,873 x 404.
- Prevention: keep every PDF the page labels as spec/data sheet; guess only after; breaker on patterns.
