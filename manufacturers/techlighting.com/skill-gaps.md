# skill gaps: techlighting.com (lighting TBD lead, fixed proxy, 2026-12-13)

| issue | stage | fix here | proposed for the pack |
|---|---|---|---|
| site_survey found no sku/image/spec routes: spec sheet is `/Products/Pdf?productId=` (no .pdf), image is a carousel img (no og:image), sku is split over item-builder sku-part attributes | 03 | routes written by hand from the 30-page cache | survey: treat links labelled "Spec Sheet" as spec_sheet whatever the URL; read `<meta name="skus">` as a models list |
| playbook `read` cannot join several attributes (TYPE + MODEL sku-parts) | 04 | replay reads the prefix of the first meta sku; capture.js builds the exact series | a `join` step (several reads concatenated) |
| server answers slowly (2 fetch timeouts at 45 s on 14 pages) | 05/06 | fetch timeout 90 s, gap 2.5 s | capture.js template default timeout 90 s |
| sitemap.xml is from 2022: 18 of its listings 404, listings link 269 products it lacks | 02 | listings crawled, union taken | - |
| `etim_local` `group` tier propagated `EC001743` across `Accessories` category to spacers, lens holders, and snouts (2/5 `group` and 3/5 `EC001743` spot-checks wrong; see `09_etim/output/spot-check.md`) | 09 | marked `group,EC001743` untrusted | never propagate luminaire classes across categories named `Accessories` / `Parts` |
