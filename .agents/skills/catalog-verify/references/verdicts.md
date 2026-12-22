# Catalog verify: verdicts, rules, spec-sheet ladder, documents

What each verdict and rule means. Used by [07_links](../../../../_templates/manufacturer/07_links/CONTEXT.md) and [08_verify](../../../../_templates/manufacturer/08_verify/CONTEXT.md).

## Verdicts and rules

| Verdict | Meaning |
|---|---|
| `confirmed` | the page states the stored value |
| `corrected` | the page states a different value: `proposed` + evidence |
| `conflict` | they disagree in a way a script must not settle: review |
| `unverifiable` | page not fetched, or it does not state the field |

| Rule | Field | What it means |
|---|---|---|
| `sku_on_own_page` | sku | code printed on its page or in its structured data |
| `page_states_one_identifier` | sku | page's JSON-LD sku/mpn differs (Hubbell page id -> catalog no.) |
| `page_lists_one_part` / `family_page_explode` | sku | row is a family page: its part(s) |
| `sku_only_in_markup` | sku | SKU only in an image name/URL (photo or page id) |
| `stored_name_is_the_code` | name | stored name is the SKU; page name proposed |
| `name_differs_from_page` | name | review |
| `breadcrumb_fills_blank` / `category_differs_from_breadcrumb` | category | |
| `page_primary_image` | image_url | own image vs stored |
| `page_lifecycle_notice` | lifecycle | discontinued/replaced notice naming THIS product |
| `page_not_found` | product_url | dead page |
| `placeholder_row` | identity | fabricated row (`P001`, `example.com`) |
| `product_page_as_spec_sheet` etc. | spec_sheet_url | see "No spec sheet?" below |

### No spec sheet? (rows whose `current_spec_sheet_url` is blank)

In order, first that holds:
1. `spec-resolve` proves a PDF (exact code on a page). A **catalog** counts: the link
   carries `#page=N`, the row's specs come from that page.
2. `page_links_sheet_named_for_sku`: the product page links a sheet whose file name or
   label names this SKU (as a whole token, not inside a longer code).
3. `page_links_sheet_unproven`: the page links a sheet that does not name it: review, or
   run `spec-resolve` to prove it.
4. `product_page_as_spec_sheet`: no sheet published, but the page prints the SKU and
   states 5+ specs itself: the **page** is the spec-sheet link (Catalog's
   `page_fallback`). Never used for a page without specs.
5. `no_sheet_no_page_specs`: nothing to link; next source is a catalog or the maker.

### Other documents

`documents.csv` lists every document each product page links, typed by the site's own
label (`asset_type`, `DocType`) when it states one, else by link text:
`spec_sheet, catalog, installation, manual, drawing_cad, certificate, sds, other`.
`kind` maps to Catalog's `document type` (`spec_sheet` / `other`).

## What to check against: the site's discovery

Before checking a manufacturer, read its survey `manufacturers/<slug>/03_survey/output/<host>.json`
(and playbook `manufacturers/<slug>/04_playbook/output/<host>.json` if any). The fields marked
`proven` / `partial` are what the site publishes: those are the checklist. A field the
site publishes but Catalog lacks is a gap; a field marked `not published` is never
flagged. Rows whose product URL is a category/listing page (`family_pages`, e.g. Hubbell
`/c/<id>`) are flagged `family_landing_page`, not checked as products.
