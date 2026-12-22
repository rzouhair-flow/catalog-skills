# 02_discover - list real product URLs

One job: get the product URLs the site itself publishes, and tell a block from an empty site.

## Inputs
- Working (this run): `<M>/01_scope/output/origin.txt`
- Reference (every run): `_shared/rules.md` (section 3)
- Reference (every run): `_shared/lessons/site-access.md`

Do NOT load: the scrape skill's recovery references, other runs.

## Process
1. `uv run python _tools/gate.py <M>/02_discover`; non-zero exit: stop.
2. `uv run python -m catalog_skills.capacity --want fetch=1`; start only if granted.
3. Status probe (rung 1), one line each into `output/probe.txt`:
   `curl -sS -o /dev/null -w '%{http_code} robots\n' -A 'Mozilla/5.0' "$(cat <M>/01_scope/output/origin.txt)/robots.txt" >> <M>/02_discover/output/probe.txt`
   and the same for `"$(cat <M>/01_scope/output/origin.txt)/"` (label `home`).
   `curl -sS -A 'Mozilla/5.0' "$(cat <M>/01_scope/output/origin.txt)/robots.txt" | grep -i crawl-delay >> <M>/02_discover/output/probe.txt`
4. Discover (no product fetches; `--max-products` also caps discovery, so set it high):
   `uv run python .agents/skills/catalog-scrape/scripts/scrape.py --url "$(cat <M>/01_scope/output/origin.txt)" --run-dir <M>/02_discover/output --discover-only --max-products 100000 > <M>/02_discover/output/summary.json; echo "exit=$?" >> <M>/02_discover/output/probe.txt`
5. `filter: all_pages` in `summary.json`: read its `sample`, re-run step 4 with
   `--include '<regex of the product paths those URLs show>'` (observed, never composed).
6. `jq -r '.urls[]' <M>/02_discover/output/discovered.json > <M>/02_discover/output/product-urls.txt`
7. Every sitemap ([rules 3.11](../../../_shared/rules.md#3-site-access) item 2): list each child sitemap of the index robots.txt names in
   `probe.txt` with its URL count and what it holds (products, documents, pages); add product pages
   from any of them. Open the category/listing pages and the product finder or selector tools the site
   states; add product pages they link that the list lacks, and write `sitemap vs listing: <n> added`
   to `probe.txt`.

## Outputs
- `discovered.json`, `summary.json`, `probe.txt`, `product-urls.txt` -> `output/`

## Check
Write `output/check.md`, first matching line wins:
- any probe code 401/403/429, `exit=2`, or `"blocked": true` in `summary.json` (its `http_status` is
  what the engine's own client got): blocked at rung 1 (curl can pass where the engine's client is
  refused: the engine's result decides).
  Update the host's row in `_shared/known-sites.md`, then **redo discovery now in the Playwright
  MCP browser** (rules 3.2 rung 2): open the sitemap (an XSL-styled sitemap renders as a table:
  read its links) or the product menus and category pages the site shows, write `product-urls.txt`,
  add `source: browser` to `probe.txt` (`discovered.json` stays the blocked output), and re-run this Check. Only a rung-2 failure stays
  `fail: blocked <code> at rung 2 (<denied|captcha|block page>)`.
- `Crawl-delay` above 15: the engine cannot crawl this host; write it in `probe.txt` and do the
  host's page steps on rung 2 at the browser's human pace (rule 3.1, D4). Not a fail.
- `exit=` not 0 or `product-urls.txt` empty: `fail: 0 urls, not blocked` + a skill-gaps row
  (the sitemap or menu the site shows, and what discovery returned).
- `filter: all_pages` still: `fail: no product paths recognised`.
- otherwise open 2 of the `sample` URLs; both product pages: `pass <n> urls`.
Before `pass`: move family, category and landing pages the list mixes in to `family-urls.txt`, and
drop URLs matching 01's `scope paths:` line; note both counts in `probe.txt`.
`probe.txt` lists every child sitemap and the `sitemap vs listing` line (step 7).
