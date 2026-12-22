# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | scrape.py --discover-only | /en/ product URLs (REF locale) | source woocommerce returns the 72 default-language (Spanish) URLs; `--url .../en/ --include '/en/...'` = 0 | https://www.eltorrent.com/en/wp-sitemap-posts-product-1.xml | fixed here: product-urls.txt = /en/ WP sitemap (72) union /en/ category listings (71), 72/72 HTTP 200. Pack: discovery should follow WPML/hreflang locale sitemaps (`<lang>/wp-sitemap.xml`) and honour 01's `scope paths:` |
| G2 | 02 | robots.txt `Sitemap:` | a sitemap | sitemap_index.xml answers a 404 HTML page; real index is /wp-sitemap.xml (301 from /sitemap.xml) | https://www.eltorrent.com/sitemap_index.xml | used /en/wp-sitemap.xml. Pack: on a 404 Sitemap line try the CMS's stated redirect (/sitemap.xml) |
| G3 | 03 | site_survey survey | sku = printed code | sku "proven" 30/30 from embedded `productId` = WordPress post id (1259, 9020) | https://www.eltorrent.com/en/lamps/wall-lamps/erol/ | set sku not published with proof. Pack: reject `productId`/`postId` numeric keys as sku |
| G4 | 03 | site_survey survey | drawing_cad route by document kind | route `a[href*="/10/"]` = upload month folder (29/30 by chance) | https://www.eltorrent.com/en/lamps/pendant-lamps/aros/ | hand route by link label (3D/2D files). Pack: never build href routes from date-like path segments (/YYYY/MM/) |
| G5 | 03 | site_survey survey | image route | not_found_on_sample (no og:image) though WooCommerce gallery anchors are in HTML | same | hand route `.woocommerce-product-gallery__image > a@href`. Pack: add WooCommerce gallery as a built-in image route |
| G6 | 04 | site_playbook (variant match css) | match on an element present on every product | match css with no text node (`.woocommerce-product-gallery`) never matches: pick_variant reads `text` | engine site_playbook.py pick_variant | matched on nav.woocommerce-breadcrumb. Pack: doc note or match on element existence |
| G7 | 05/06 | catalog_skills.capacity | grant before fetch | 05 ran while capacity granted fetch=0 (my chained command did not gate on grant; 12 pages, 2 s) ; 06 waited until granted | - | process slip, logged. Pack: make `capacity --want` exit non-zero when not granted so `&&` gates |
