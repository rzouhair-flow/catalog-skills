# Site survey: the recipe for every field

Checklist for stage 03 of the manufacturer workspace ([03_survey](../../../../_templates/manufacturer/03_survey/CONTEXT.md)). Rules: [rules.md](../../../../_shared/rules.md).

## Site survey: the recipe for every field (new site or manufacturer)

Before extracting from a site, write its recipe: for each field, how THIS site states it,
proved on real products, plus plain-language steps a browser agent can follow when the
machine routes fail. Extraction then follows the recipe; nothing is guessed at run time.

```sh
uv run python -m catalog_skills.site_survey survey --site https://www.example.com \
  [--urls product-urls.txt] --sample 30 --render 8 --out manufacturers/<slug>/03_survey/output   # -> <host>.json there
uv run python -m catalog_skills.site_survey check \
  --recipe manufacturers/<slug>/03_survey/output/<host>.json --urls unseen.txt [--cache-only]
```
`--cache-only` (survey and check): read pages only from the page cache, including browser
captures loaded with `_tools/import_browser_pages.py`; never request (blocked hosts).
`check` runs every route as written: CSS routes (hand-added ones too) are applied to the
page; prose routes count only when the engine observes the same route.
`--urls`: prefer the manufacturer's product URLs from the Catalog export (the real
rows); without it the tool discovers them (Shopify, WooCommerce, sitemap, link crawl).

### Survey checklist

- [ ] **Sample**: 30 product pages across categories (`stratified`); the tool tops up with
      URLs shaped like proven product pages. Proof: `sample_size` >= 25.
- [ ] **Page kinds**: product / listing / other. Every catalog row pointing at a non-product
      page goes to `not_product_pages` and is reported as a data-quality issue.
- [ ] **Machine routes per field** (sku, name, category, image, specs, spec_sheet,
      installation, manual, drawing_cad, certificate, sds, catalog, lifecycle, children):
      JSON-LD key, embedded-state key/label, CSS selector, document link pattern. Each with
      `proof` k/n and 3 examples. Proven = >= 90% of the sample.
- [ ] **Rendered discovery** (`--render 8`): a code-driven visible browser (Playwright MCP,
      no model tokens) renders sample products, opens document/spec/ordering tabs and
      accordions (never consent, login, cart or quote controls) and re-reads them. Routes
      that exist only after rendering are added as `browser_css` with what to open.
      Read `rendered_adds_over_static` per field: pages where only the browser found a
      value. Below ~2 in 8, extract with plain HTTP (cheaper, no browser). Hubbell measured
      1/8 (certificate only): its documents are already in the embedded page data.
- [ ] **Walk-through** in the visible Playwright MCP browser for every field that is not
      proven: open 2-3 products where the routes failed and write `browser_instructions`:
      where on the page (section title quoted exactly, with variants), what to click and what
      appears, which label marks the right item, what to ignore. Add `pitfalls` (with an
      example each) and `not_available_when` (what share of products, and the fallback).
- [ ] **Families**: the survey lists `family_pages` (2+ parts listed on the page, or no
      single id and a range heading; ONE linked part is a related part, not a family).
      Open 2-3 in the browser and record which kind each is (`families.py`):
      `listed` (children on the page), `pdf_listed` (codes on rows of the family sheet's
      ordering table, plus suffix options), `configurable` (a part-code grammar: segments,
      options, example). Configurable children are REAL codes that fit the grammar
      (`--codes` from the Catalog export), never codes built from it. Record the
      part -> parent route too (a 'Series' / 'Product Family' spec row). "Related
      products" are accessories, not children.
- [ ] **Blind check**: a fresh browser agent (Haiku/Sonnet per model policy) follows ONLY
      the written instructions on 5 unseen products; its answers must equal the machine
      routes. Plus `site_survey check` on 20 unseen URLs. Fix the text until both agree.
- [ ] **Every field** ends `proven`, `partial` + instructions, or `not published` + reason.
- [ ] **ETIM: record only what the maker's site states** (an ETIM class EC… / feature EF…
      code or "ETIM x.y" on the page or its documents) as field `etim`, with the route. Never
      classify or infer ETIM during discovery; ETIM work is out of scope unless the site says it.
- [ ] **PDF-first sites** (no product pages: the survey says `no_product_pages_in_sample`
      and the site has a literature/catalog page): record `page_type: pdf_first` with the
      literature page, the PDF link pattern and the catalogs holding ordering tables. The
      route is spec-resolve's discover + matcher (code printed on a technical row). A code
      in a FILE NAME is never proof (flagged title-block match at most).

### Rules for the recipe

- URLs, consent banners, bot checks: rules 1.4, 3.3, 3.5 in rules.md.
- Labels quoted exactly as the site shows them; the site's own document type wins.
- Site furniture (a document on >30% of pages: warranty, full catalog) is not a product
  document; the tool drops it and lists it. A route whose value is the same on >=80% of
  sampled products (og:image logo, "Brand > name" breadcrumb, mega menu) gets status
  `site_furniture`, never counts as proof, and is listed in `site_furniture_routes`.
- Re-run `check` before every large extraction: a field that drops >10 points means the
  site changed; re-survey that field before extracting.
- Recipes live in `manufacturers/<slug>/03_survey/output/` and are reused by spec-resolve, catalog-verify
  and scraping. Worked example: `www.hubbell.com.json`.
