# Lessons: PDFs, ZIPs, images and document identity

PDF/ZIP/image evidence: what a file proves, hashes, pages, downloads.

- A Cut Sheet control can open a normal HTTP PDF in Chromium's PDF viewer. Check network responses, popups, and downloads before calling the control broken. Save the actual PDF response and verify its printed identity.
- Poppler's bounding-box XML can retain invalid control characters. Strip the non-text controls before parsing and retain an individual hold if malformed XML remains. A malformed page must leave the other source records reviewable.
- A PDF label can point to a generic homepage, and a ZIP can contain multiple products or regional editions. Verify the exact document bytes and printed model before assigning an installation guide. Preserve the original ZIP and check each assigned member against its stored PDF hash.
- An Evergreen download named with a revision suffix printed the original configuration in its title block. Check the actual PDF identity before promoting a download label to a new variant. Preserve attachments used as ordering evidence under their observed document kind.

## Publisher attachment URLs without extensions

- Failure: ZIP downloads from Cooper's asset CDN were marked unsupported when the URL omitted a suffix.
- Signal: Responses with ZIP media types appeared in the unsupported-file ledger.
- Prevention: Validate the ZIP structure when the response declares a ZIP and keep the source URL and content hash.
- A PDF could arrive after text extraction and before packaging. Verify downloaded hashes and text coverage independently, and count those files as pending extraction until the next refresh.
- A fresh Crenshaw response can change independently of its URL. Store raw response bytes under their SHA-256 and use the stored path and digest together when replaying any field proof.
- Liton's native PDF bounding boxes split some model tokens into several words. Reconcile both native text modes and retain the exact per-model cell, so a neighboring model or shared option range cannot supply conflicting specifications.
- PHOS's PDF download check compared a five-byte slice with a four-byte marker. Check the complete PDF signature, then verify the cover identity. A successful button response and declared MIME alone cannot validate the file.
- PHOS serves several different PDFs from the same product URL. Compare the actual download control and file hash before joining receipts. Use the URL, method, and exact control ID to identify files from public page actions.
- Identical DuraGuard PDFs appeared under several distinct publisher URLs. Join prose evidence by URL and hash together so the verifier preserves the correct source without losing duplicate bytes.
- A generic Lumenwerx wiring PDF inflated installation-guide coverage. Compare the named product, mount, and actual procedure to the issuer's fixture index before giving a stored PDF installation credit.
- A reused verified PDF can still point to a staging path. Normalize staged receipts to content-addressed archive paths even when the digest is already in the ledger. Rebase exported text and spec references to the actual archived file using the digest. Check path counts before rebuilding the ZIP.
- Preserve blank and image-only PDF pages when splitting native text. For page-specific evidence, independently replay the claimed page with Poppler and visually check any title lost to an incomplete font mapping.
- Preserve individual object denials on a public document index. For a bundle on S3, confirm that a denial is an object response and leave that URL untouched. Verify a small sample of separately listed and previously unrequested objects before continuing. Stop on an origin restriction.
- Verifying downloaded bytes by URL does not prove every product that names that URL owns the PDF. Reconcile all existing source-to-file links against the exact model and mount proofs when a previously unavailable publisher batch starts returning files.
- SGM evidence page numbers shifted when native text extraction skipped raster-only pages. Preserve every physical page boundary and replay each cited quote with `pdftotext -f/-l` before handing off the patch.
- First-page images include compliance badges, shadows and adjacent artwork. Inspect the native raster object on the exact product sheet. Hold visually ambiguous mounts and replay the original PDF hash, page and image object.
- Image receipts need decoded dimensions and the verified rendition URL as well as file bytes and hash. Validate these fields before staging the archive.
- A Filamento shortcut named one accessory and opened a bundle whose first page named a different accessory. Review every physical page for the exact title and literal order-table row before holding the association. Preserve the matching page number against the original PDF.
- Icon's numbered perimeter assembly figures lacked enough text for the procedure detector. View the original page to confirm the fixture, width, mount and physical steps. Preserve the printed figure labels and page as evidence.
- Strong Connect text extraction surfaced Pantheon from a group footer and missed the Nordeon masthead. Render the cover and verify the primary issuer before assigning a document to any brand in a group logo strip.
- The pilot ZIP filter hit the standard CSV field length on large serialized variant arrays. Apply the bundle verifier's raised CSV field limit before reading the original spreadsheet export.
- Failed attachment records can omit the local file key. Count saved guides only when a manifest row has a file and preserve the failed row for review.

## Oversize files downloaded in full, every time
- Failure: non-example pass pulled 37 GB over 942 requests (2h45m); >40 MB catalogs were read whole, dropped, not remembered, refetched per product.
- Rule: stream with a cap, stop at the limit, remember too_large in the cache meta (Fetcher._capped_get).
