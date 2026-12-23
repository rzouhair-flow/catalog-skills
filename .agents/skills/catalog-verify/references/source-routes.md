# Catalog verify: where product data and documents live

Source routes in order. Rules: [rules.md](../../../../_shared/rules.md) (never-list 3.5).

## Where product data and documents live (source routes)

Try in order; stop at the first that gives the exact product. Every route keeps
the per-host delay and the rules in rules.md. Record which route worked as a rule
(`spec_rules.json`) so the next run starts there.

| # | Route | Gives | How |
|---|---|---|---|
| 1 | Product page, structured data (JSON-LD, Next.js/Nuxt state) | sku/mpn, name, brand, image, breadcrumbs | `verify` (cached page) |
| 2 | Product page HTML | spec tables, parts table, every document link (spec, install, manual, CAD, certs, SDS) | `verify` -> `documents.csv`; `family_explode` |
| 3 | Rendered page | the same, when built by JavaScript | `--browser-fallback`, `family_explode --render` |
| 4 | The site's own public document/product API | doc lists per SKU (e.g. a `?productIds=` library API) | one `identity_api` rule via a `source_discovery` packet; only if public and robots-allowed |
| 5 | Literature pages and catalogs | catalog PDF row for the SKU, cited `#page=N` | `spec-resolve` (`discover`, exact row) |
| 6 | Document hosts (widen, bynder, ...) | the files themselves | link from the maker's page; a robots.txt closure is quoted, not a stop (rule 3.8) |
| 7 | Sitemaps and learned URL templates | product page for rows with no URL | `resolve.py discover`, `--known-good` |
| 8 | Manufacturer data feed (1WorldSync, IDW, BMEcat/ETIM) | everything, licensed | ask the user / rep; best for big lines |

Never cite a distributor's copy as the maker's document. Blocks and the never-list: rules
3.2-3.5 in [rules.md](../../../../_shared/rules.md).
