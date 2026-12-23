# 06_run - replay every product, resumably

One job: run the proven playbook over every product URL in chunks of 50, links only.

## Inputs
- Working (this run): `<M>/02_discover/output/product-urls.txt`
- Used by the command, do not load: `<M>/04_playbook/output/<host>.json`
- Reference (every run): `_shared/rules.md` (section 3)
- Reference (every run): `_shared/lessons/site-access.md`

Do NOT load: survey or playbook references; earlier chunk outputs beyond their reports.

## Process
1. `uv run python _tools/gate.py <M>/06_run`; non-zero exit: stop. Require [worth answers](../00_worth/worth-questions.md) and current pre-run.md in 00_worth/output before any replay. Apply their field, spend, page, proxy and browser limits above all fleet defaults.
   For a new workspace without a lock, follow [method pick](../../../_templates/firm-gap-fill/03_method_pick/CONTEXT.md) with RUN=runs/<slug>-methods. Copy passed worth output to $RUN/03_discover/<host>/ and use the same host key as the recipe. Require a passing lock before replay.
2. `uv run python -m catalog_skills.capacity --want fetch=1`; start only if granted.
3. Rung 2 host (02 or 03 used the browser, or plain HTTP returns 401/403/429): capture every product
   page first per [_tools/browser-capture.md](../../../_tools/browser-capture.md), until
   `uv run python _tools/import_browser_pages.py --missing <M>/02_discover/output/product-urls.txt`
   prints nothing (404s excepted: list them in `output/dead-urls.txt` and drop them from the run).
   Run it as simultaneous as the host's `bot tier:` in `01_scope/output/scope.md` allows
   ([rules 3.9](../../../_shared/rules.md#3-site-access)): open = 5 browsers (one per proxy, split by
   index range, D9) x 2-6 tabs at 2 s; guarded = 3 x 1-6 at 5 s; strict = 1-2 browsers x 1-6 tabs at 5 s
   (tabs earned on clean pages, rule 3.6).
   Capture by same-origin `fetch()` in the open host tab when it returns the same HTML (cheap pages,
   [rules 3.11](../../../_shared/rules.md#3-site-access) item 5); skip pages already captured. A browser that finishes its range early takes half of
   another range's remaining lines ([rules 3.10](../../../_shared/rules.md#3-site-access)).
   Log each batch (time, pages, tier, browsers, tabs, gap, method, blocks) in `output/capture.log`.
4. `DELAY=<rung 1: crawl-delay from 02 probe.txt, at least 2; rung 2: 0> sh _tools/run_chunks.sh <M> <host>`
   (resumable: finished chunks are skipped; never edit or copy the script). On rung 2 every page is
   cached, so the replay makes no requests.
5. `STOP at c###`: read its `.log`. A 403/challenge or cool-down hold: rules 3.4 (cool down
   45 min, then step 3 again). Anything else: a skill-gaps row and stop.
6. Unmatched pages with their HTTP status:
   `jq -r '.results[] | select(.variant == null) | [.url, (.http_status // "")] | @tsv' <M>/06_run/output/c*.json > <M>/06_run/output/unmatched.tsv`
   Sample 20 across the file before naming a cause (404 = dead source link, 200 = layout or category page).
7. `.venv/bin/python _tools/follow_map.py pages <slug>`: logs every page field of the discovery map. It names mapped
   fields the playbook has no step for: add the step in 04, rerun.

## Outputs
- `chunks/`, `c###.json` (+ `.agent-tasks.jsonl`, `.families.csv`, `.log`), `unmatched.tsv` -> `output/`

## Check
Write `output/check.md`: `pass <matched>/<urls>` only if all hold, else `fail: <first that fails>`:
- `ls <M>/06_run/output/c*.json | wc -l` equals `ls <M>/06_run/output/chunks | wc -l`, and no `*.stopped` file exists.
- `unmatched.tsv` lines are under 10% of the URLs, or the 20-line sample shows they are 404s / non-product pages (say which on line 2).
