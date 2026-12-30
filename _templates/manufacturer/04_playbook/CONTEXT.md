# 04_playbook - steps that replay without a model

One job: the replayable playbook for this host, and 12 product pages it was not learned from.

## Inputs
- Working (this run): `<M>/02_discover/output/product-urls.txt`
- Working (this run): `<M>/00_worth/output/source-map.csv` (every page-sourced field in it gets a step)
- Reference (every run): `<M>/03_survey/output/<host>.json`
- Reference (every run): `.agents/skills/catalog-recon/references/playbook.md`
- Reference (every run): `_shared/rules.md` (sections 1-3)
- Example (optional): the closest playbook in `manufacturers/*/04_playbook/output/` (shapes listed in `_shared/CONTEXT.md`)

Do NOT load: the other playbooks, run outputs of other hosts, engine source code.

## Process
Include all [required product fields](../../../_shared/rules.md#required-product-fields) in each variant.
Use all matching product links for image and spec_sheet. Keep the source map for missing fields.
1. `uv run python _tools/gate.py <M>/04_playbook`; on failure repair the prerequisite and rerun the gate (rule 5.2).
2. No playbook yet: `cp manufacturers/<closest>/04_playbook/output/<closest-host>.json <M>/04_playbook/output/<host>.json`,
   set `site` to this origin, and rewrite variants, steps and `instructions` per field from the
   recipe and a walk-through of 3-6 products across categories (browser step, rung order in
   rules 3.2). Note date, agent and pages in the top-level `learned` string. JSON edits only.
   Fields 03 marked `listing:` are routed from that page type; product pages needed only for them
   drop out of 06 (note how many in `learned`) ([rules 3.11](../../../_shared/rules.md#3-site-access) item 3).
3. Write every page URL used to write or fix the playbook into `output/learned.txt`, one per line
   (exactly as in `product-urls.txt`). An existing playbook with no list: the URLs named in its `learned` note.
4. Replay the learned pages until clean: `uv run python -m catalog_skills.site_playbook check --playbook <M>/04_playbook/output/<host>.json --urls <M>/04_playbook/output/learned.txt --html-only --out <M>/04_playbook/output/learn-replay.json`
5. Seen pages = learned + the survey's sample + its re-check list:
   `{ cat <M>/04_playbook/output/learned.txt; jq -r '.sample_urls[]' <M>/03_survey/output/<host>.json; cat <M>/03_survey/output/unseen-20.txt 2>/dev/null; } | sort -u > <M>/04_playbook/output/seen.txt`
   Check pages: `grep -vxF -f <M>/04_playbook/output/seen.txt <M>/02_discover/output/product-urls.txt | sort -R | head -12 > <M>/04_playbook/output/check-12.txt`
   Swap lines by hand so several categories and page variants are present.

## Outputs
- `<M>/04_playbook/output/<host>.json` (factory)
- `learned.txt`, `check-12.txt` -> `output/`

## Check
Write `output/check.md`: `pass` only if all hold, else `fail: <first that fails>`:
- `jq -r .site <M>/04_playbook/output/<host>.json` equals `origin.txt` (a wrong `site` silently filters every URL out).
- `jq '[.variants[].fields[] | select((.instructions // "") == "")] | length' <M>/04_playbook/output/<host>.json` prints `0`.
- `learned.txt` is not empty, `wc -l < <M>/04_playbook/output/check-12.txt` is 12, and `grep -cxF -f <M>/04_playbook/output/seen.txt <M>/04_playbook/output/check-12.txt` prints `0`.

**Incomplete data?** Use the host's F7 fallback within rule 3.2 and import verified pages
per [_tools/browser-capture.md](../../../_tools/browser-capture.md). For isolated outages apply F8.
On refusals, challenges or rate limits apply rule 3.3 before further access.
