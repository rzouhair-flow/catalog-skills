# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

| # | stage | issue | fix here | proposed pack fix |
|---|---|---|---|---|
| G1 | 02 | sitemap lists 103 products; /products/ listing + /f<id> family pages link 70 more ids (65 of them 302 to home = retired). Discovery reads only the sitemap. | read /products/ and the 47 family pages at 2 s with curl, union /p<id> links, status-probe, keep 200s | discovery: optional `--listing <url>` that also harvests links from stated listing pages |
| G2 | 02 | two slugs for one id (p276) | kept the canonical slug | dedupe discovered URLs by `<link rel=canonical>` |
| G3 | 03 | DOWNLOADS column built by JS from inline `let attachedFiles = {...}` (escaped hrefs); plain HTML has no document links; json_select cannot walk dict-of-index groups ("SPEC": {"10": {...}}) | captured all 108 pages in the Playwright MCP browser (11 batches of <=10, GAP 5 s, 1 tab, 0 blocks), imported, ran survey/check/replay on the cache | json_select: `*` wildcard over dict values; or an `extract` + JSON-unescape option for script text |
| G4 | 03 | survey classed 18/30 product pages "other" and reported sample_size 12; its "specs" route was COMPANION PRODUCTS tiles (div.figcaptions) | hand-wrote css routes, proved with site_survey check (sample 30, unseen 20) | survey: treat pages with a stable h1 + document list as product; flag routes inside "related/companion" sections |
| G5 | browser | browser_run_code_unsafe `filename` only reads under the project workspace | wrote batch scripts to .playwright-mcp/lfi-js/, deleted after | document allowed roots in browser-capture.md |
| G6 | lighting | runs/_cache held 0 of 107 rendered pages (evicted), so the gap pass could not replay from cache; rendered DOM is needed only for the JS-built DOWNLOADS column | fetched the 94 gap pages by plain HTTP (2.5 s, 96x 200, 0 blocks), read doc groups from the inline `attachedFiles` JSON, replayed the playbook on a private cache (0 live requests); plain HTML kept OUT of runs/_cache so later 06 replays still get rendered pages | playbook: a `json` step that reads a script variable (`attachedFiles.BROCHURE.*.href`), so html-only replays work on this host |
| G7 | lighting | sku extract missed codes after one leading all-caps word ("JULIE TRA19B", "VAV VF150 Series Downlight", "VAV VF300 ...") | extract now allows `^(?:[A-Z]{2,}\s+(?=[A-Z]+[0-9]))?` before the code (group 1 unchanged); 05 lighting check 14 pages: sku 12/14 (orig 12: 10/12, was 9/12), 0 requests | - |
