# Publisher recovery patterns

Identify the evidence the site exposes before selecting an extractor. Open a
few known products across different templates, including one configurable
family and one difficult download. Record which source proves each field.
Scale a method only after its counts and sample identities agree with the publisher.

| Case | Recovery route | Evidence to verify |
|---|---|---|
| Storefront or public feed exposes variants | Follow the storefront feed or public product JSON. Join variants by the published SKU and product identity. | The labeled SKU or factory order field and applicable market. Internal record IDs remain source metadata. |
| Public listing contains only families | Read the detail page and look for stock tables, quick-ship lists, price books, and ordering matrices. | One explicit orderable code per configuration. Keep the family as provenance and hold unresolved required options. |
| Stock data appears only after rendering | Capture the visible table or its public response. Replay all pages and reconcile the publisher total. | The order-code column, exact family ID, variant URL, and count of distinct codes. |
| Product form has a variant matrix | Inspect embedded product data or the public variant form responses. Match the selected attributes and SKU. | Finish, voltage, mount, size, and market where they affect the quoted code. Hold generated combinations without published evidence. |
| Products come from a rep line card | Reconcile listings and counts by line and territory. Use the feed to discover candidate URLs and images. | Publisher identity, exact product and regional scope before accepting order numbers or attachments. |
| Shared storefront hosts several brands | Scope each extraction to the exact brand and model. Group evidence by canonical issuer for duplicate checks. | Publisher brand, heading and order source agree. Hold codes shared between unrelated brand entries unless a reviewed source resolves them. |
| Categories or search results resemble products | Sample detail pages and inspect headings, item controls, and canonical URLs. Exclude category headers and related items. | Product-local title and quoteable identity. A shared category URL cannot resolve individual variants. |
| Public download control generates a file | Capture the real response of the product's visible control with its selected configuration. | Control label or ID, final file, hash, and printed product on a page. Different controls on the same URL can produce different files. |
| Asset URL is extensionless or a ZIP | Inspect bytes and content type. Index bounded ZIP members by checksum. | Selected PDF opens, has the expected document role, and identifies the exact product. No credit for a filename alone. |
| Download points to a different model or document type | Check the printed cover, ordering region, and revision. Compare exact mount, size, voltage, and market. | An original spec sheet for the intended product. Certificates, wiring diagrams, install guides, and generic submittals remain separate artifacts. |
| Exact file is absent from the current site | Look at manufacturer technical indexes, native asset stores, and authorized archives of manufacturer originals. | Proven issuer, model, revision and regional scope. Preserve both original publisher and mirror provenance. |
| Ordering table has native but scrambled text | Extract with layout and read its title block and labeled rows. Recheck the physical page with the printed code. | One literal complete code with its associated dimensions or options. Ignore examples, component lists, and adjacent table columns. |
| PDF is a scan | Read native text first, then OCR only the relevant page or crop. Recheck ambiguous characters and punctuation in the original. | Independent ordering evidence for an OCR-only SKU before import. Save page, crop, and exact quote. |
| Missing or misleading product image | Check the exact product gallery and authorized asset indexes. Inspect embedded images from a reviewed product PDF as a fallback. | Decodable image, correct fixture and variant, dimensions and checksum. Exclude logos, badges, silhouettes of accessories, and unrelated imagery. |
| Identical bytes serve different products | Deduplicate downloaded bytes by hash. Keep distinct source-to-file associations. | Verify coverage for each SKU separately. A verified file does not establish its scope for other products. |
| Publisher explicitly blocks or withholds evidence | Stop on denied paths. Keep the recorded access limitation. Try an authorized source or request the manufacturer or dealer export. | Distinguish inaccessible, unavailable, and unverified evidence. No readiness credit for a guessed code or asset. |

For a new case, save a small fixture and the exact failure, identify how to
recognize the pattern, and record a validation and stop condition. Keep
publisher-specific selectors, domains, and evidence in the run record or a
local recipe. Add the general detection and verification rule to this guide.
