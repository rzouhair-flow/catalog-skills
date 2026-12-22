# skill gaps (bega-us.com)
| # | stage | gap | fix-and-log |
|---|---|---|---|
| 1 | 03 | site_survey auto routes miss sku (article no in `td.fixed-side strong`), image (slider `PR_<sku>_S_01.jpg`), specs (article table) on BEGA ASP.NET pages | routed by hand in 04 playbook |
| 2 | 02 | sitemap.xml is an xml-sitemaps.com export capped at 500 URLs (1 of 1,731 article pages) | discovery from category -> family listing pages (lighting-disc/) |
| 3 | 02 | block regex `/captcha/` false-positive on BEGA (`recaptchaPublicKey` in every page) | capture.js uses the strict block list only |
| 4 | 09 | group tier propagated EC001744 Downlight/spot/floodlight to aluminum/wood poles, pole caps, pole mount arms, and concrete protection covers (4/5 wrong in group, 3/5 wrong in EC001744) | marked group and EC001744 untrusted; Pack: exclude pole/accessory/cover tokens from group propagation |
