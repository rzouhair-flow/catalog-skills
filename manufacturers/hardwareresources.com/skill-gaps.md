# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 01-02 (sample gap) | plain HTTP probe | robots 200 | HTTP 405 "Access from your region is not permitted" (geo block on the machine IP) | https://www.hardwareresources.com/robots.txt | read robots and page in the rung 3 proxy browser (200); add 405 geo text to the block signals |
| G2 | 03-05 (sample gap) | site_survey / check_12 | sample >= 25, 12 unseen | scope is 1 URL | - | hand-wrote playbook from the page; replayed 1/1; contracts need a small-scope rule |
| G3 | 06 (sample gap) | no engine writer | gap-results.csv | no REF join command | - | wrote the 1 row from gap-c001.json; image URL without the resize query |
| G4 | 06 (sample gap2) | capture.js | product block on every 200 page | 1/100 pages (l-ezv2-100pk-wt) captured as a partial render (title only, 93 KB) | https://www.hardwareresources.com/task-lighting-power/led-lighting/flexible-sheet-lighting/l-ezv2-100pk-wt.html | reloaded once with `waitUntil: load` + 8 s; capture should retry when `.product.attribute.sku` is missing |
| G5 | 06 (sample gap2) | REF join | REF SKU = page Part | 95/194 REF rows are child codes of Magento configurable family pages (code only in variant image file names, or not printed) | e.g. .../l-pfap-fr.html | rules 1.3: flagged page_only, family docs named in evidence; a child-variant route (jsonConfig option -> child Resources) would be needed to count them |
