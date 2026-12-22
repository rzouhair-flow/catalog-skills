pass
Rung 2: 30 sample pages (8 in-scope brands, 3-4 each) captured in Playwright MCP browser, imported to cache, `site_survey survey` read cache: sample_size 30, fetch_failures {}, page_kinds product 30.
SKU check (3 pages, cached rendered HTML): Series row RSAO / EVO6SQ, EVO6SQSH / QC4, QC5, QC6 -- differs per page, printed on page. (Series = configuration prefix, not full cat. no.)
Hand fixes to survey output (rule 1.5 values, not presence): image og:image = brand logo on 30/30 -> img.pdp-gallery-image; category breadcrumb has no category -> Product Type row; specs routes were the documents table -> table.specifications-table; spec_sheet 13/30 -> document-type "Spec Sheet" 30/30; sku not_found -> Series row 30/30.
Fields: proven sku, name, category, image, specs, spec_sheet; partial+instructions installation 25/30, catalog 15/30, manual 5/30, sds 4/30, drawing_cad 2/30; not published certificate, lifecycle, children (login-gated stocked list + configurator), etim.
Not done: `site_survey check` on 20 unseen (HTTP 403; 05 covers 12 unseen), blind 5-page agent check (G-row).
