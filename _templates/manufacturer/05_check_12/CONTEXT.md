# 05_check_12 - prove the playbook on 12 unseen pages

One job: replay the playbook on the 12 check pages, links only, and compare values with what
each page prints.

## Inputs
- Working (this run): `<M>/04_playbook/output/check-12.txt`
- Used by the command, do not load: `<M>/04_playbook/output/<host>.json`
- Reference (every run): `_shared/rules.md` (sections 1-3)
- Reference (every run): `_shared/lessons/identity.md`

Do NOT load: the replay of other hosts, the playbook reference (04 owns edits).

## Process
1. `uv run python _tools/gate.py <M>/05_check_12`; on failure repair the prerequisite and rerun the gate (rule 5.2).
2. `uv run python -m catalog_skills.capacity --want fetch=1`; start only if granted.
3. `uv run python -m catalog_skills.site_playbook check --playbook <M>/04_playbook/output/<host>.json --urls <M>/04_playbook/output/check-12.txt --limit 12 --html-only --delay <D> --out <M>/05_check_12/output/<host>.json > <M>/05_check_12/output/report.json; echo "exit=$?" > <M>/05_check_12/output/exit.txt`
   Never drop `--html-only` (rules 2.2; D3).
4. Value check: open 3 of the 12 pages (cached HTML or the page) and write `output/values.md`, one
   row per page and field (sku, name, category, spec_sheet): replay value, value the page
   prints, `ok` / `wrong`.
5. A failing field: fix the playbook in 04 (re-run 04's Check), then repeat step 3. Follow rule
   5.2 while a distinct repair remains. Record unresolved fields and evidence in skill-gaps.md.
   Keep dependent replay closed until the required checks pass.

## Outputs
- `<host>.json`, `<host>.agent-tasks.jsonl`, `<host>.families.csv`, `report.json`, `exit.txt`, `values.md` -> `output/`

## Check
Write `output/check.md`, `pass` only if all hold, else `fail: <first that fails>`:
- `exit.txt` says `exit=0` (2 = engine stopped on a block or cool-down).
- `report.json` `pages` is 12 and `unmatched_pages` is empty.
- `missing_instructions` is empty.
- name, sku, and every field the recipe marks `proven`, are at least 11/12 in each variant (a variant
  with fewer than 6 of the 12 pages: all but one of its pages). sku flagged `not published` in 03 is
  skipped; `series` must equal the series code the page prints. Keep 03's flag: `pass flagged: sku <...>`.
- every row in `values.md` is `ok`.
Stop early ([rules 3.11](../../../_shared/rules.md#3-site-access) item 4): a field absent on all 12 pages and in 03's sample: line 2 of `check.md`
`not published: <field>`; 06 records it as such without hunting it page by page.
Fields the engine says need a browser DOM ("requires browser DOM" in the trace) do not block:
list them on the second line of `check.md` as `browser_only: <fields>` and add one skill-gaps row.

**Incomplete data?** Use the host's F7 fallback within rule 3.2 and import verified pages
per [_tools/browser-capture.md](../../../_tools/browser-capture.md). For isolated outages apply F8.
On refusals, challenges or rate limits apply rule 3.3 before further access.

`<D>` = max(2, robots Crawl-delay from 02 `probe.txt`); above 15 use rung 2 at 5 s (rules 3.1, D4).
