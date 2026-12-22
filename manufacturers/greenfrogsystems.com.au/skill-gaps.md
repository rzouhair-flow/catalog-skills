# Skill gaps: greenfrogsystems.com.au

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 | probe (curl) | same as engine | curl -A Mozilla/5.0 403 on product pages, engine client 200 | /gfs-200/ | engine decides (rung 1); probe note only |
| G2 | 03 | site_survey survey | accessory pages = product | 3 accessory pages "other" | /anti-climbing-spike-collar/ | none needed (same template) |
| G3 | 04 | jsonld step | html-only Product.image | jsonld steps need browser DOM | /msl-50/ | fixed: read ld+json script text + extract; allow jsonld in html-only |
| G4 | 04 | read extract | no value when regex misses | extract appears case-insensitive: plain-word accessory names pass an upper-case model regex | /solar-panel-stone-guard/ | document extract flags |
| G5 | 09 | `etim_local --workspace` | catch-all Options category does not propagate one item's class | `group` propagated EC002559 Light pole accessory from Hinged Base Plate Pole Adapter across `Options` onto solar panels, stone guards, and a hinged pole | https://greenfrogsystems.com.au/ | here: marked group and EC002559 untrusted in spot-check.md and check.md | pack: never propagate group classes across generic catch-all categories like Options / Accessories / Misc |
