# Manufacturer workspace: one host, ten checked stages

One job: turn one manufacturer host into a proven site playbook, a links-only replay of every
product, and checked findings, using only engine commands.

## Start

1. `cp -R _templates/manufacturer manufacturers/<slug>` (slug = host without `www.`, e.g. `creelighting.com`).
   One workspace per host: a brand on another host gets its own copy.
2. All commands run from the repo root. In every contract `<M>` means `manufacturers/<slug>` and
   `<host>` the host (e.g. `www.creelighting.com`).
3. Status at any time: `uv run python _tools/gate.py --status <M>`.

## Mandatory stage checks

Follow [rule 5.7](../../_shared/rules.md#5-how-work-is-done) throughout. Run `uv run python _tools/gate.py <M>/<stage>` and read the checklist it prepares before starting or resuming. After each verified substep save the tick immediately and run `uv run python _tools/gate.py --progress <M>/<stage>`. Read the counts and open IDs before choosing the next action.

Use output/discovery-checklist.md for 00 and output/checklist.md for 01–09. Add host-specific substeps as `- [ ] H1 ...`, H2 and so on before work. Keep existing IDs and text. Append `=> filename: finding` to each completed line, mark `[x]` and save proof in output/. Use `[n/a] => reason` only for genuinely inapplicable branches. Repair missing evidence and recheck on resume. Run `uv run python _tools/gate.py --status <M>` after each stage, including the last.

## The line

| Stage | Command or step | Leaves in `output/` |
|---|---|---|
| [00_worth](00_worth/CONTEXT.md) | check holdings, sample and set limits | `fields.csv`, `worth.md`, answers |
| [01_scope](01_scope/CONTEXT.md) | browser/read step: official host, brand map, rows | `scope.md`, `origin.txt`, `rows.csv`? |
| [02_discover](02_discover/CONTEXT.md) | `scrape.py --discover-only` + status probe | `product-urls.txt` |
| [03_survey](03_survey/CONTEXT.md) | `catalog_skills.site_survey survey` / `check` | `survey.json`, recipe `<host>.json` |
| [04_playbook](04_playbook/CONTEXT.md) | copy closest playbook, write steps + instructions | `check-12.txt`, playbook `<host>.json` |
| [05_check_12](05_check_12/CONTEXT.md) | `catalog_skills.site_playbook check --html-only` on 12 unseen | `report.json`, `values.md` |
| [06_run](06_run/CONTEXT.md) | `sh _tools/run_chunks.sh` | `c###.json`, `unmatched.tsv` |
| [07_links](07_links/CONTEXT.md) | `catalog_skills.links_only` | `documents.csv`, `summary.json` |
| [08_verify](08_verify/CONTEXT.md) | `catalog_skills.verify` | `quality.json`, `spot-check.md` |
| [09_etim](09_etim/CONTEXT.md) | `catalog_skills.etim_local` (needs only 06) | `classes.csv`, `summary.json` |

Every stage starts with `uv run python _tools/gate.py <M>/<stage>` and ends by writing
`output/check.md` (`pass` or `fail: <why>`). Apply rule 5.2 on every failure. Repair and rerun the Check automatically.
Keep independent work moving. A failed prerequisite blocks only steps that require its result.

## Also in this folder

- [skill-gaps.md](skill-gaps.md): every issue met, how it was fixed for this manufacturer, and the
  fix proposed for the pack (rule 5.2 in [rules.md](../../_shared/rules.md): fix here, then log).
- [REPORT.md](REPORT.md): filled at the end from the stage outputs.

Everything learned about this manufacturer stays here (recipe in `03_survey/output/`, playbook in
`04_playbook/output/`), except this host's row in [known-sites.md](../../_shared/known-sites.md).
