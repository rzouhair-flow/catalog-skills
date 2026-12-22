# Lessons: SKUs, names, families and brands

What a code, name or family on a page really is; variants; shared storefronts.

- example feed image data was a size-to-URL object. A URL-frequency check found the mismatch. Inspect feed field types before projecting them into scalar export fields.
- Some storefront schemas use hash-like internal IDs as SKUs. Preserve such IDs in publisher metadata and keep the import SKU field empty unless the orderable identity is grounded.
- Verify site-specific detail headings before assigning product names. Altman uses the collection as H1 and the actual product as the H2 inside its detail section. Merge authoritative listing names with richer detail evidence when they identify the same canonical URL.
- LiteSheet's archive listed six products in an HTML attribute and repeated their family codes on individual pages. For older catalogs with sparse structured data, verify linked manufacturer headings and published codes directly. Record current availability separately.
- PDF performance rows duplicated switchable settings while Barron's product pages listed the actual part numbers in a dedicated section. Check the manufacturer's order list and compare distinct, family-linked codes against the exported identifiers before expanding a PDF fallback.
- A shared storefront exposed cloned hash IDs and gave multiple brands the same canonical product URLs. Check publisher brand and source ownership before assigning a SKU. A filled PDF catalog field can still be a configuration prefix or sample.
- Cooper product families exposed stock numbers only after rendering the public stock table. Check that table and compare its count with saved variants before treating an empty SKU as missing publisher data. Check a separate service host's crawl rules before replaying a browser request.
- Saving a product's variant array did not create orderable child rows in the flat handoff. Verify the export contains child identities, family links, and the publisher's reported variant totals where available.
- The same ordering row can print conflicting specifications. Preserve the supported SKU and hold conflicting fields. Check parallel catalog columns independently. Verify the full CSV cell size after adding large families so verification can read their complete arrays.
- Archipelago's `Copy` toolbar was serialized as a SKU. Check the publisher selector and field position. Keep the text in the original source record, and hold it in the normalized SKU field.
- Elite lists FPR3-LED in both Fusion and Maxilume with the same PDF and stock code. Check shared-storefront duplicates across brand lanes before counting a code under either line. Hold assignments when the issuer gives no unique brand evidence.
- DuraGuard names contained literal HTML entities, which made inch marks and dashes interfere with exact PDF matches. Decode publisher text during matching and export. Keep original source strings for replay.
- A prior audit can confirm that collection metrics are non-product rows. Replay those holds when reporting every product field, including images and technical labels. Keep the original rows and denominator intact.
- Family rows (example, 2026-12-09): nVent "SKUs" like PH39331/39331 are the product PHOTO file name; TE CAT-* and ABB series names are family ids. A spec sheet never prints them, so exact verification fails by design. Rule: before resolving a manufacturer, check what the SKU is (grep it on its own product page); if it is a page/photo/family id, explode the page's parts table (family_explode.py) first.

## One linked part is not a family
- Failure: survey called 27/30 TE pages families (each linked one alternative part).
- Rule: family = 2+ children listed, or no single id + range heading. Related products = accessories.

## Families without a list
- Hubbell Hawke publishes a part-code grammar (segments + example), Chalmit a CAT NO. table + suffix options.
- Rule: record kind (listed / pdf_listed / configurable); configurable children = real SKUs that fit, never generated.

## Shopify variants are configuration codes, not a family
- Colour x pack variants each have their own SKU + sheet: children_kind "variants" (parent = the product), not a "listed" family sheet.

## Two real identifiers per page
- TE JSON-LD productID = TE number (sku), mpn = brand number (factory_part_number). A step reading mpn passed 12/12 "non-empty" while 4/12 were the wrong id: verify values, not presence.
