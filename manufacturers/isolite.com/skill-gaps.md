# Skill gaps: isolite.com

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | scrape.py --discover-only | plain URLs from AIOSEO sitemap | every URL kept `<![CDATA[...]]>` wrapper (discovered.json) | https://isolite.com/sitemap.xml | strip CDATA in sitemap `<loc>` parser; fixed here by sed when writing product-urls.txt |
| G2 | 04 | site_playbook read + extract on script[type=application/ld+json] | category "Drivers & Ballasts" | raw script text keeps HTML entities: "Drivers &amp; Ballasts" (html-only) | https://isolite.com/products/bal1400td/ | html-unescape extract results (or add jsonld to --html-only); left as is here |
| G3 | 05/06 | site_playbook check --delay | contract 05 says --delay 2 | robots Crawl-delay 10 binds rung 1 (rules 3.1): ran --delay 10 in 03/05/06 | https://isolite.com/robots.txt | 05 contract: DELAY = max(2, probe Crawl-delay) as in 06 |
| G4 | 06 (lighting) | site_playbook check without --html-only | plain HTTP fetch as in 06 | Playwright navigation error, empty record (unmatched) | https://isolite.com/products/mvhlw/ | always pass --html-only on rung 1 hosts; reran with it |
| G5 | 09 | `etim_local --workspace` | self-luminous and photoluminescent non-electric exit signs excluded from EC001955 Sign luminaire | `group` propagated EC001955 Sign luminaire across `Exit Signs` onto non-electric self-luminous and photoluminescent signs | https://isolite.com/ | here: marked group and EC001955 untrusted in spot-check.md and check.md | pack: block group propagation of EC001955 onto items matching `photoluminescent|self-?luminous` |
