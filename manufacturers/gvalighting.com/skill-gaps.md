# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 02 | scrape.py --discover-only | sitemap URLs | exit=2, http_status {}: engine httpx client gets RemoteProtocolError (server disconnect) on every request; curl 200 | https://gvalighting.com/ | read products-sitemap.xml (from sitemap_index) with the probe curl, browser-captured all 54 pages (rung 2) | treat transport errors as a block in http_status (not silent 0) so 02's check routes to rung 2 |
| 03 | site_survey survey | drawing_cad = CAD files | route a[href*="/products/"] picked PH-*.zip photometry; category route = BreadcrumbList (Home > product name) | /products/fl100-gen2-color-changing-om/ | anchor-text routes by hand; category not published | survey: reject a breadcrumb whose last item equals the h1; classify PH-/IES zips as photometry |
| tooling | /tmp helper dir | private scratch | another agent's /tmp/capjs/mk.sh overwrote mine and wrote JS into my URL list (one wasted batch, 0 real loads) | - | moved helpers to a per-agent dir | browser-capture.md: give the batch generator as a pack tool, or say scratch dirs must be per-agent |
