# Lessons: Models, OCR and pilots

Vision vs OCR on scanned pages, transcripts, pilot gates.


## Vision model vs tesseract on scanned drawings (2026-12-09)
- Failure: tesseract read 0/10 failing TE codes (0->O, dash lost). Haiku on 150 dpi page images read 6/10 exactly (1 spot-checked by eye: correct row values).
- But only 1/10 reached exact_row: most drawings print the code in the title block only, or a base number without the -N suffix. Reading better != more verified.
- Cost: ~12.5k Claude tokens per drawing -> counts against the 15% weekly cap. Prefer a paid OCR API (Mistral) for bulk; use a vision model only for small audits.

## Vision transcripts: reader-made summary lines faked exact rows (2026-12-10)
- Failure: Haiku wrote "PART NUMBERS: P/N 1-2473514-8 (8POS) | P/N 1-2473514-6 ..." -> matcher scored it exact_row for 6 parts.
- Detection: evidence line held several part codes; spot-check showed the real table row elsewhere.
- Prevention: on OCR/vision pages a line naming other part codes is a mention, never exact_row; brief asks one code per line, tables exactly as printed, no summary lines. Spot-check one transcript per batch against a re-rendered image (apply_vision deletes the queued PNG).

## Lucky pilot; gate must be cumulative (2026-12-10)
- Haiku TE pilot: 9/24 parts (go). Next 80 pages: 9/139 (6.5%). Cumulative 18/163 at ~54k tokens per accepted -> stop.
- Also: OCR/vision rows were passing on sibling-code lists (85196-1 | 85196-2) and item/qty integers; now need no sibling code + one measured value (decimal/unit).
- Rule: re-run `model_choice --pilot` on cumulative numbers after every batch.
