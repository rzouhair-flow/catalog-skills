# Skill gaps: skp-cs.com

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | scrape.py --discover-only | skp product URLs | exit 0, 62 URLs all www.valmont.com (shared Sitefinity sitemap); --include cannot help: link crawl runs only when the sitemap is empty | https://www.skp-cs.com/sitemap.xml | fixed here: menu links read from home + /products; discovery should drop off-host sitemap URLs and fall back to link crawl |
| G2 | 03 | site_survey survey | product pages | all 4 sample pages "other" (pole-type marketing pages); n=16 sample 4 | - | hand CSS |
| G3 | 04 | check-12 | 12 unseen | 9 (n=16) | - | small-site rule |
