# 06_run - replay every product, resumably

One job: run the proven playbook over every product URL in chunks of 50, links only.

## Inputs
- Working (this run): `<M>/02_discover/output/product-urls.txt`
- Used by the command, do not load: `<M>/04_playbook/output/<host>.json`
- Reference (every run): `_shared/rules.md` (section 3)
- Reference (every run): `_shared/lessons/site-access.md`

Do NOT load: survey or playbook references; earlier chunk outputs beyond their reports.

## Process
Once 05 passes, authorized browser capture can continue while method qualification holds replay. Use the existing page, deadline, pacing and access limits, then resume from the saved cache when a passing lock is available.

1. `uv run python _tools/gate.py <M>/06_run`; on failure repair the prerequisite and rerun the gate (rule 5.2). Require [worth answers](../00_worth/worth-questions.md) and current pre-run.md in 00_worth/output before any replay. Apply their field, spend, page, proxy and browser limits above all fleet defaults.
   For a new workspace without a lock, follow [method pick](../../../_templates/firm-gap-fill/03_method_pick/CONTEXT.md) with RUN=runs/<slug>-methods. Copy passed worth output to $RUN/03_discover/<host>/ and use the same host key as the recipe. Require a passing lock before replay.
2. `uv run python -m catalog_skills.capacity --want fetch=1`; start only if granted.
   Apply the host's F7 settings only within the approved method. Verify F8–F10 before parallel launch. Recheck approved routes and requested runs, browsers and tabs against the saved plan.
   For older workspaces record both checks in pre-run.md before scaling. Keep retry queues and
   browser recovery independent under rules 3.2–3.3.
3. Rung 2 host (qualified browser capture for incomplete data): capture every product
   page first per [_tools/browser-capture.md](../../../_tools/browser-capture.md), until
   `uv run python _tools/import_browser_pages.py --missing <M>/02_discover/output/product-urls.txt`
   prints nothing (404s excepted: list them in `output/dead-urls.txt` and drop them from the run).
   Apply the tested per-host method, shared limits and current capacity under rules 3.1–3.3 and 3.7.
   Skip verified captures. Assign only unclaimed work to idle workers. Leave deferred retries
   on their original routes. Use separate checkpoints so a slow range cannot stall other ranges.
   Log each batch (time, pages, tier, browsers, tabs, gap, method, blocks) in `output/capture.log`.
4. `DELAY=<rung 1: crawl-delay from 02 probe.txt, at least 2; rung 2: 0> sh _tools/run_chunks.sh <M> <host>`
   (resumable: finished chunks are skipped; never edit or copy the script). On rung 2 every page is
   cached, so the replay makes no requests.
5. If a chunk exits, inspect its log and checkpoint. Apply rules 3.3 and 5.2 to the cause,
   repair and verify, then resume the command. Keep eligible queues running throughout.
   A skipped chunk or failed check cannot count as complete.
6. Unmatched pages with their HTTP status:
   `jq -r '.results[] | select(.variant == null) | [.url, (.http_status // "")] | @tsv' <M>/06_run/output/c*.json > <M>/06_run/output/unmatched.tsv`
   Sample 20 across the file before naming a cause (404 = dead source link, 200 = layout or category page).
7. Review `output/readiness.json` from run_chunks. Regenerate with `.venv/bin/python _tools/product_fields.py audit <M>` after repairs or append custom results JSON paths. Exit 1 means incomplete data. Repair the flagged rows, rerun and retain field totals. Continue independent document enrichment during repair. Require ready_for_ingestion before handoff, plus ETIM review, dry run and separate write approval.
8. `.venv/bin/python _tools/follow_map.py pages <slug>`: logs every page field of the discovery map. It names mapped
   fields the playbook has no step for: add the step in 04, rerun.

## Outputs
- `chunks/`, `c###.json` (+ `.agent-tasks.jsonl`, `.families.csv`, `.log`), `unmatched.tsv` -> `output/`

## Check
Write `output/check.md`: `pass <matched>/<urls>` only if all hold, else `fail: <first that fails>`:
- `ls <M>/06_run/output/c*.json | wc -l` equals `ls <M>/06_run/output/chunks | wc -l`, and no `*.stopped` file exists.
- `unmatched.tsv` lines are under 10% of the URLs, or the 20-line sample shows they are 404s / non-product pages (say which on line 2).
