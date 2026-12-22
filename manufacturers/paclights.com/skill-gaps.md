# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 03_survey | site_survey survey | WooCommerce /product/ pages classed product | all 30 `other`, sample_size 0, every field no_product_pages_in_sample | https://www.paclights.com/product/bw-led-light-bulb/ | here: hand-wrote CSS routes (product_meta .sku, h1.product_title, .woocommerce-breadcrumb, gallery a@href, /uploads/spec/ links), proved by site_survey check 30 + 20 unseen. pack: treat `/product/` + `.product_meta`/h1.product_title as product pages |
| G2 | 03_survey | site_survey check | CSS comma union with @attr (`a@href, meta[...]@content`) reads either side | image 0/30 with the union; 30/30 as two separate routes | https://www.paclights.com/product/bw-led-light-bulb/ | here: two routes. pack: split unions on `,` before parsing `@attr`, or document one attr per union |
| G3 | 03_survey | (none) | DLC QPL certificate and IES rows readable from HTML | DLC QPL is a wpDataTables server-side AJAX table; newer IES = OpenLumen JS widget | https://www.paclights.com/product/fsta-series-led-roadway-lights/ | here: certificate not published; photometrics partial (static /uploads/ies/ links only). pack: none (internal endpoints not called, rules 3.5) |
| G4 | 06_run | run_chunks.sh | chunk outputs `c###.json` (contract) | named `caaa.json`, `caab.json` (split suffixes) | - | here: none needed (globs `c*.json` still match). pack: say `c*.json` in the contract |
| G5 | 02_discover | (comparison) | REF short links land on /product/ pages | 5 of 50 go.paclights.com links land on WP landing pages (/fdls/, /fdlr/, /flna/, /flnt-ambt/, /flnt-task/) that link their /product/ page; LE-KEILTON -> /networked-lighting-control/ | https://go.paclights.com/LE-FDLS | here: mapped via the landing page's own /product/ link (ref-map.tsv). pack: comparison step should follow one stated link from a landing page |
| G6 | 09 | catalog_skills.etim_local | group tier excludes retrofit kits | group tier propagated EC001744/EC002892 to LED retrofit kits (RKLN linear retrofit kit, RKTF troffer retrofit kit; 2/5 wrong in group) | https://www.paclights.com/ | marked group untrusted; Pack: exclude retrofit kit tokens from inheriting luminaire classes via group tier |
