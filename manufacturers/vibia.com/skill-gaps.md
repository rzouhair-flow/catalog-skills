# vibia.com skill gaps

- Discovery: robots/sitemaps hold only the WordPress editorial site; the Next.js catalog has no sitemap. Fixed here: listing page
  /us/usa/collections + /fetch/downloads-collections (models). Pack fix: 02 should probe the listing/JSON endpoints when sitemaps
  hold 0 product pages.
- Documents live in a public JSON API (api.vibia.com/cms/v1/resources/public-find), not in page HTML. Fixed here: 5 catalog-wide
  calls (one per subtype) replace per-page document hunts. Pack fix: capture contract should allow a recorded "document API" route.
- Spec sheet generated behind login (401): recorded as not published; never log in.
- One curl GET of /us/usa/collections (plain HTTP on a non-sitemap page) during discovery; later redone in the browser. Rule 3: plain HTTP
  only for robots/sitemaps.
- 09_etim: `EC001743` untrusted (2/5 wrong in spot-check) because some `ceiling-fixtures-*` collections carry `category=Pendants` in `06_run/output/products.csv` and inherited EC001743 via group propagation.
