# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 02 | scrape.py --discover-only | sitemap URLs | engine client 403 on home + sitemap (curl -A Mozilla 200) | https://americanglowlighting.com/xmlsitemap.php | browser read /xmlsitemap.php?type=products&page=1 (229) and captured all pages | - (ladder worked) |
| 03 | site_survey survey | 30 product pages | all 30 cached pages "bot screen": is_cloudflare_or_waf_html matches "challenge-platform" (Cloudflare bot-management precursor script /cdn-cgi/challenge-platform/scripts/precursor/ on every normal page) | /product/the-colonial/ | recipe hand-written, routes proved with site_playbook check --html-only on 30 sampled pages | domain_memory.is_cloudflare_or_waf_html: count "challenge-platform" only with a challenge title/status, not the precursor script |
| 03/05 | sku | orderable code per page | SKU: row empty on 32/229 option-driven products (set by JS on option choice) | /product/azuria-premium-fire-glass/ | sku optional, flagged partial | record option SKUs only via browser step (not attempted: no clicks on cart forms) |
| tooling | .playwright-mcp scripts | batch files stay | another agent removed my cap-*.js files from the shared .playwright-mcp folder mid-run (3 calls failed, 0 loads lost) | - | per-agent subfolder .playwright-mcp/b2zk/ | browser-capture.md: per-agent subfolder for scripts/dumps |
| 09 | catalog_skills.etim_local | group tier excludes pole bases | group tier propagated EC000061 Light pole to Pedestal Base and Patio Base (2/3 wrong in group) | https://americanglowlighting.com/ | marked group untrusted | exclude base/pedestal accessory tokens from Light pole group propagation |
