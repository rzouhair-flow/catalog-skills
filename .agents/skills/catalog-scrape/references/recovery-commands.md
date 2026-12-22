# Recover missing catalog evidence

These commands run from an installed catalog-skills wheel or its checkout.
They produce evidence for review. Use the normal quote-ready import checks
after confirming the order code, spec-sheet ownership and image scope.

## Publisher stock and variant tables

Capture the public orderable table for the exact family. Save each rendered
HTML table or its public JSON response and record the source URL and reported
total. Use `--table-heading` for a publisher's different table label.

```sh
python -m catalog_skills.recovery stock --family-url "$FAMILY_URL" \
  --family-id "$FAMILY_ID" --code-field "$PUBLISHED_ORDER_FIELD" \
  --expected-count "$PUBLISHER_TOTAL" captures/*.json > stock.json
```

JSON may be a row array or an object with `results` or `items`. Fields can be
plain values or wrapped as `{"value": ...}`. Use `--family-field` and
`--url-field` if the publisher uses different keys. Set `--family-id` from the
publisher page when the captured ID isn't present as a URL path segment. Use
the explicitly labeled order field, never an internal record ID. If supplied,
the command reconciles `meta.page` pagination against the declared total.
For HTML captures, provide the confirmed family URL and `--expected-count`.
Review `complete` and any holds before calling a family inventory complete.

## Publisher files and ZIPs

```sh
python -m catalog_skills.recovery asset --url "$PDF_OR_ZIP_URL" \
  --approved-host "$PUBLISHER_FILE_HOST" --out-dir evidence/pdfs > receipt.json
```

For a public control that creates an export or routes between hosts, save the
actual downloaded bytes and use `--file capture.bin` with the provenance URL.
The command detects PDF/ZIP from bytes, handles extensionless assets, and
saves bounded PDF entries by checksum. Confirm the selected PDF's printed
model, role, mount, and market before attaching it to a product. Retain the
receipt and ZIP member name as evidence.

## Read one ambiguous PDF page

```sh
python -m catalog_skills.recovery ocr evidence.pdf --page 2 --expected-code 'AX-314'
```

Requires Poppler and Tesseract. The command reads native text first and renders
only the requested page at 350 DPI if native evidence is missing. Use
`--force-ocr` for garbled native text. Use `--mistral` only when authorized to
send this publisher page for paid OCR. It makes at most one cloud request,
using `MISTRAL_API_KEY`, when local text is still missing or lacks the requested
code. Review exact punctuation and option scope on the original page. Keep
OCR-only identifiers held until corroborated by an independent order source.

## Recover a product image from a verified sheet

```sh
python -m catalog_skills.recovery images evidence.pdf --page 1 --sha256 "$REVIEWED_PDF_SHA256"
```

The output lists native PDF images and dimensions. Choose the index after
visual review, then rerun with `--index N --out-dir evidence/images`. Verify
that the extracted image depicts the exact fixture. Review logos, badges, or
adjacent products before selecting an image.

## Reconcile conflicting codes

```sh
python -m catalog_skills.recovery orders --candidates candidates.jsonl \
  --reviewed-orders reviewed-orders.csv > order-review.json
```

Each JSONL candidate has `manufacturer` (canonical issuer), `brand`,
`source_key`, and `code`. Use the same issuer across the brands of a shared
storefront. The optional CSV columns are `manufacturer,brand,source_key,code,evidence`.
An exact manufacturer order list or dealer export can resolve a conflict
when it identifies one matching owner. Conflicts are held if the evidence
still identifies multiple owners or none. Reconciled identities still need
the product name, matching spec PDF, and image checks.
