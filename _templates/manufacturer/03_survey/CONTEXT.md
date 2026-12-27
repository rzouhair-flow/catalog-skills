# 03_survey - write or re-check the site recipe

One job: for every product field, the route this site uses, proved on real product pages.

## Inputs
- Working (this run): `<M>/02_discover/output/product-urls.txt`
- Working (this run): `<M>/01_scope/output/origin.txt`
- Working (this run): `<M>/00_worth/output/source-map.csv` (start from its routes, prove them, update it)
- Reference (every run): `_shared/rules.md` (sections 2 and 3)
- Reference (every run): `.agents/skills/catalog-recon/references/site-survey.md` (checklist)
- Reference (every run): `_shared/lessons/identity.md`
- Example (optional): `manufacturers/hubbell.com/03_survey/output/www.hubbell.com.json`

Do NOT load: playbooks, other hosts' recipes beyond the one example, the recon queue procedure.

## Process
1. `uv run python _tools/gate.py <M>/03_survey`; on failure repair the prerequisite and rerun the gate (rule 5.2).
2. `uv run python -m catalog_skills.capacity --want fetch=1`; start only if granted.
3. A recipe already in `<M>/03_survey/output/<host>.json` with `sample_size` >= 25 and no 401/403/429 in
   `fetch_failures`: re-check it on 20 other URLs and skip to Check (any other recipe: rename it
   `old-recipe.json.bak` and survey fresh):
   `sort -R <M>/02_discover/output/product-urls.txt | head -20 > <M>/03_survey/output/unseen-20.txt`
   `uv run python -m catalog_skills.site_survey check --recipe <M>/03_survey/output/<host>.json --urls <M>/03_survey/output/unseen-20.txt > <M>/03_survey/output/survey-check.json`
4. Otherwise survey (writes `<M>/03_survey/output/<host>.json`):
   `uv run python -m catalog_skills.site_survey survey --site "$(cat <M>/01_scope/output/origin.txt)" --urls <M>/02_discover/output/product-urls.txt --sample 30 --delay <D> --out <M>/03_survey/output > <M>/03_survey/output/survey.json`
   Add `--render 8` only when the checklist says fields are built by JavaScript.
5. Work the checklist in `site-survey.md`: walk-through for unproven fields, families, blind check.
   Listing first ([rules 3.11](../../../_shared/rules.md#3-site-access) item 3): open 2 listing/search/family pages; for each field they state, note
   `listing: <field> from <page type>` on line 2 of `check.md` so 04 routes it there. Prefer the JSON the
   page carries (JSON-LD, `__NEXT_DATA__`, embedded state) over rendered text.
   Edits go into the recipe JSON (instructions, pitfalls), never into new scripts.

## Outputs
- `survey.json` or `survey-check.json` (+ `unseen-20.txt`) -> `output/`
- `<M>/03_survey/output/<host>.json` (factory)

## Check
Write `output/check.md`, first matching line wins:
- `jq '.fetch_failures' <M>/03_survey/output/<host>.json` shows 401/403/429: `fail: blocked <code>` (survey reports it as an empty sample).
- `sample` < 25, or `no_product_pages_in_sample` anywhere: `fail: <why>` (a high Crawl-delay is no reason for a small sample: capture the pages in the browser, rule 3.1).
- re-check: a field that dropped more than 10 points from the recipe: `fail: <field> changed, re-survey it`.
- open 3 sampled pages: the recipe's `sku` value differs per page and is the code the page prints (not a label repeated on every page); otherwise `fail: sku route reads <what>` + a skill-gaps row.
  No page prints an orderable code (configurable families, series-only pages): set sku to the printed
  series code (`"sku_kind": "series"`) or mark it `not published` with the 3 pages as proof, and the
  final line becomes `pass flagged: sku <series code|not published>`.
- open 2 sampled pages for every `proven` field: the value is product data, not site furniture (menu,
  logo, footer, a link on every page); otherwise fix the route by hand + a skill-gaps row.
- ETIM ([D18](../../../_shared/rules.md#open-decisions)): `jq '.fields.etim' <M>/03_survey/output/<host>.json`; if the sample had no
  product pages or the pages were captured in the browser, search 3 product pages' HTML / page JSON for
  `EC[0-9]{6}`, `EF[0-9]{6}` or an `ETIM` label. Write `etim: found <route>` or `etim: not published` on line 2 of `check.md`.
- every field `proven`, `partial` + instructions, or `not published` + reason: `pass`.
On a rung-2 host the checklist's blind check and `site_survey check` on 20 may be left to 05's 12
unseen pages: say so on line 2 of `check.md`.

Apply rules 3.3 and 5.2 to failed sources. Continue with permitted evidence. For missing
rendered data, import verified captures per [_tools/browser-capture.md](../../../_tools/browser-capture.md)
and rerun the survey on the cache. Preserve evidence of any unresolved gaps.

`<D>` = max(2, robots Crawl-delay from 02 `probe.txt`); above 15 use rung 2 at 5 s (rules 3.1, D4).
