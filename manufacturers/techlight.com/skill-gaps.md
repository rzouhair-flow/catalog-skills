# Skill gaps: techlight.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | scrape.py --discover-only | Find the bracket catalog links | Generic discovery found 0; sitemap 404 | https://www.techlight.com/showproducts.asp?amenu=1335 | Collected 36 literal product anchors from the publisher's scope listing and checked 2 detail pages. Add scoped listing support for classic ASP query routes. |
| G2 | 03 | site_survey survey/check | Recognize the ASP detail pages and prove the routes | Survey marked 30/30 and then 25/25 as other with zero fetch failures. Manual CSS check found SKU and name on 30/30, image on 0/30. | https://www.techlight.com/specpage.asp?msi=1514&amenu=1335 | Preserved candidate selectors and their check output. Let a scoped selector identify classic product-detail pages and read image attributes. |
| G3 | 04/05 planning | Unseen sample quotas | Minimum 25 survey pages and 12 unseen check pages require at least 37 in-scope pages before additional learned pages, while the listing publishes 36 | https://www.techlight.com/showproducts.asp?amenu=1335 | Kept the discovery scope. Add an explicit small-catalog validation path. |
| G4 | 03 | site_survey check | Read the product image src | CSS route attribute must be written as selector@attribute | https://www.techlight.com/specpage.asp?msi=1514&amenu=1335 | Used img.specsheetdivshowprodimage@src, proved at 6/6 on URLs outside the initial sample. Add the attribute syntax to the checklist. |
| G5 | 03–05 | site_survey check / site_playbook check | Verify manual ASP routes and keep a separate holdout | 36 published pages leave six after the original 30-page survey | https://www.techlight.com/showproducts.asp?amenu=1335 | Used all six held-out pages and checked source values on three. Recorded the reduced holdout explicitly before replaying all 36 URLs. |
