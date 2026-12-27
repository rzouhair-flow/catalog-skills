# firm-gap-fill: fill a rep firm's catalog gaps from the product links we already hold

One job: for every manufacturer on one rep firm's line card, find the products missing any core field,
scrape ONLY those products' own pages, classify ETIM, and package fill-only send files.
A run = `cp -R _templates/firm-gap-fill runs/<firm>-gaps-<date>`; `RUN` below is that folder.

## Gap = any of (counted like the Catalog showcase page)
`image_url` null, `spec_sheet_pdf_url` null, `description` null/blank, `etim_class_id` null,
`etim_features_json` null or `{}`. Live products only. Use only saved product links. Never crawl a site to find products here.

## Stages (each ends at `$RUN/<stage>/output/check.md`, first line `pass` or `fail: <why>`)
1. **01_gaps** (the read-only database, SELECT only). Firm makers = rows of the latest
   `runs/rep-firm-coverage-*/per-firm-manufacturer.csv` for the firm, one per catalog-id set.
   Per maker: `gap-urls/<host>.csv` = `url,products,missing` (distinct `product_url`, http only;
   `products` = live products on that page; `missing` = space-separated field names) + `queue.csv`
   (`host,catalog_ids,gap_urls,gap_products,miss_image,miss_spec,miss_desc,miss_class,miss_feat,playbook`
   ranked by gap_products; `playbook` = path of an existing `manufacturers/<host>/04_playbook/output/*.json` or empty).
   Check: sum of gap_products per maker = the read-only database count for the same predicate.
2. **02_bakeoff** (models, before any fleet). See "Models" below. Output `bakeoff.md` with match % per model.
3. [03_discover](03_discover/CONTEXT.md) per host. Check existing data, sample, record worth decision and pre-run caps. Resolve shared links through [03_held_resolve](03_held_resolve/CONTEXT.md) where needed.
3a. [03_method_pick](03_method_pick/CONTEXT.md) mandatory for each pursued host.
4. **04_scrape**: require current pre-run.md, passing worth and method checks, a fresh lock and approved field list. Queue only missing approved values on proven product URLs, never held conflicts. Populate manufacturer product-urls.txt and replay with the locked method per 03_method_pick. Recheck resources before each wave. Apply rules 3.3 and 5.2 to the affected scope. Continue eligible rows during recovery.
   **Before DONE, AUDIT-10** (added 2026-12-20 after two false DONEs): 10 random gap URLs, read each live page,
   list which of image / spec sheet / description / specs it visibly has, compare with our row. A field the page
   has but we returned empty on >= 2 of 10 = repair the selector and re-run. Gap URLs that are not product pages
   (datasheet, listing, search) need a mapping step to the real product page first. Write `05_audit/<host>.md`.
   A low fill count is a reason to audit, never a reason to stop.
5. **05_etim**: follow [ETIM](../../_templates/etim-run/CONTEXT.md) through reviewed fill-only packaging.
6. **06_package**: fill-only files in `deliverables/gap-fill/` (dated, CARD updated). Sending is a
   separate, user-approved step (Catalog token); nothing is sent from this pipeline.

## Models (user preference 2026-12-20; the bake-off decides, record the winner in `bakeoff.md`)
- ETIM class + features: candidates gemini-4-helium (agy), claude-haiku-5-5, claude-sonnet-5-5 (claude),
  gpt-6-luna, gpt-6.1-terra (codex). Preferred default if within 2 points of best: gemini-4-helium.
  Golden set: 200+ products whose class and features came from the MANUFACTURER (ETIM sheet / BMEcat /
  manufacturer data source column), never from one of our model runs; spread over 20+ classes and 10+ makers.
  Input = name, description, category, specs with class and features removed. Score: class exact %,
  features: % of golden feature codes returned with the same value (units normalised).
- Discovery: candidates gpt-6.2-sol (codex), claude-opus-5-5 (claude), gemini-4-neon (agy); preferred default
  gemini-4-neon. Same 3 hosts (one rung 1, one rung 2, one awkward) each; score = fields filled correctly
  on 12 held-out gap URLs checked by hand-read of the page, then wall time.
- All subagents run through `hc run --bg --no-parent --label run=<job>`.
  A model name the CLI refuses: report it in bakeoff.md and go on with the others; never swap silently.

## Fleet capacity
Apply [resource and access limits](../../_shared/rules.md). Multiple hosts may run within grants. Never assume proxy access.

## Hard lines
Links only, never compose URLs, no captchas, the read-only database and Catalog read-only, credentials stay in the keyring,
never stop or touch terminals this run did not start, agents never commit (the lead commits per host).

## Spec sheets generated on click

If a host's spec sheet only exists after a click (the button builds the PDF on demand, no static link in the page), do not click, capture or replay it. Write one row per affected product to `deliverables/gap-fill/<date>-spec-sheet-on-demand.csv` (site, url, sku, button_label, request_pattern, products_affected), note "flag for Catalog: spec sheet generated on demand" in the gap-fill CARD.md, mark spec = flagged and finish the host's other fields (AUDIT-10 on those fields). User decision 2026-12-20.
