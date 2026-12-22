# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 02 (sample gap) | REF scope | every row has a product_url | 4/8 REF rows have product_url null | https://iaq.na.panasonic.com/sitemap.xml | matched by name to sitemap.xml stated URLs (Swidget On/Off Switch, WhisperValue contractor pack); no URL composed |
| G2 | 01 (sample gap) | REF data | sku = part number | 3 Swidget rows carry spec labels as sku (Input Power Rating, Flammability, Wiring Type); page model is S16001WA | https://iaq.na.panasonic.com/smart-controls/swidget/on-off-switch | filled from the product page, flagged in evidence; sample should merge/delete these 3 rows |
| G3 | 03-05 (sample gap) | site_survey / check_12 | sample >= 25, 12 unseen pages | scope is 6 URLs; survey kept 1 as product | - | hand-wrote playbook from all 6, replayed 6/6; contracts need a small-scope rule (<12 URLs: replay all, flag) |
| G4 | 06 (sample gap) | no engine writer | gap-results.csv per REF row | no command joins replay JSON to REF rows | - | joined by URL in a read-only one-off; accessory pages' submittal sheets are for the parent ERV FV-10VE1, left out |
| G6 | 02-06 | browser capture | HTML-dir replay | no --html-dir | - | imported captures with import_browser_pages.py |
| G7 | 02 (sample gap2) | REF data | REF name matches the SKU | 8 rows named "BalancedHome ERV Replacement Filter – MERV 13" carry ERV unit SKUs (FV-16VEC1T…FV-12VE1S); filter page model is FV-FL1316VE1 | https://iaq.na.panasonic.com/sitemap.xml | matched by exact SKU to sitemap /erv/<sku> pages; sample should fix the stored names |
| G8 | 06 (sample gap2) | browser capture via proxy | page loads < 60 s | many pages took > 60 s to domcontentloaded (status 0) and some returned a ~20 KB head-only shell | - | capture.js waits for 'commit' (90 s) then the title (90 s); shells dropped before import and recaptured |
| G9 | 04 (sample gap2) | playbook route | one Resources layout | /hvac/ pages file sheets under "Product Sheets" / "Manuals"; low-profile-ducted lists 4 capacity sheets on one page | - | union selectors filtered by href (Submittal / Install); merge picks the row's capacity sheet by `_<n>K_` in the href |
| G10 | 06 (sample gap2) | no engine writer | gap2-results.csv per REF row | still no command joins replay JSON to REF rows (G4) | - | 06_run/output/gap2-capture/merge.py (read-only join) |
| G11 | 09 | catalog_skills.etim_local | descriptive names for HVAC/IAQ SKUs | `gap2-results.csv` has only bare SKU codes (`FV-*`, `RG-*`, `PC-*`) and empty descriptions, so 150/150 returned empty or spurious candidates (`model_none`) | https://iaq.na.panasonic.com/ | logged gap; Pack: extract product title from URL slug or capture JSON when `gap2-results.csv` lacks descriptions |
