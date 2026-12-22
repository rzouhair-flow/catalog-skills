# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| 02 | JS listings (brandPageInit) + no sitemap/robots: engine link_crawl 0 urls, exit 2 | listings rendered in browser (brand m=2/3/4 + category pages), 563 URLs | discovery: a `--render` listing mode for JS category pages |
| 03 | survey classes every rendered page `other` (sample_size 0) on cache | hand CSS routes + hand-stratified sample, proved with site_survey check --cache-only | survey: classify cached rendered pages by field hits, not page markers |
| 03/04 | name shares one element with the category (div.txt > div.hybrid-sub-group-name + text node); html-only read joins with spaces | playbook extract regex listing the 17 categories seen | read: an `own_text` attr (text nodes only) |
| 06 | G6 stopgap: 563 pages captured in browser (57 batches, 1 tab, 5 s); waitUntil networkidle timed out on listings: used load + wait for #content text | capture loop kept per-context state on the context object | browser-capture.md: note networkidle hangs; wait for a content selector |
| 05 | configurator (sku) loads seconds after #content; first capture missed it on 128 pages (sku 9/12) | recaptured 102 waiting for `.configurator-groups ul.conf-props`; 26 Nuura pages never load it (60 s) | browser-capture: per-host wait selector for the slowest field |
