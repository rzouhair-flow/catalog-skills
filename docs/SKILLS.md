# Pick one skill and copy its prompt (1 min)

Replace brackets and fictional sites with your own approved inputs. Use the [glossary](GLOSSARY.md) for terms. The [run rules](../_shared/rules.md) take priority over older skill instructions. Queue examples assume an existing job. Claiming work, starting a server run or submitting results needs separate approval.

## Choose by the result you need

| Skill | When to use | Copy into your assistant | What it writes or shows |
| --- | --- | --- | --- |
| `catalog-status` | Find a stopping point | Run catalog-status for [job] from local files only. | First unfinished stage and delivery records on screen |
| `catalog-check-existing` | Before reading a site | Use catalog-check-existing for [product ID] and image_url. Show held matches too. | Matching files and count on screen |
| `browser-fleet` | Split a list across sites | Use browser-fleet to group [rows] by site. Stop before launch. | `by-host/` files and `QUEUE.md` under the run |
| `catalog-scrape` | Test a site without a saved recipe | Use catalog-scrape for a 20-product pilot on example-lighting.com within approved limits. Stop at the summary. | `extracted.json` and field counts |
| `spec-resolve` | Find sheets for known codes | Use spec-resolve on [CSV]. Account for every row. | `verified.csv`, `unresolved.csv`, `summary.json` |
| `catalog-verify` | Compare stored fields with evidence | Use catalog-verify on [export] with cached pages. Report conflicts. | `quality.json`, findings, corrections, review and document tables |
| `catalog-recon` | Plan how to read a queued site | Use catalog-recon on [saved probe]. Draft a free configuration locally. Stop before the pilot. | Site configuration in `units/`, then a proposal after testing |
| `catalog-audit` | Check pages independently | Use catalog-audit on [blind sample]. Keep stored rows hidden. Save a local proposal. | Page evidence in `pages/` and a proposal in `units/` |
| `catalog-gather` | Preview free server work | Use catalog-gather for a dry run only. Show skipped stages. | `gather-plan.json` |
| `etim-classify` | Choose product types | Use etim-classify on [saved groups]. Leave uncertain classes empty. Validate locally. | Class proposal with reasons |
| `etim-mapping` | Match spec names to features | Use etim-mapping on [saved class job]. Preserve units. Validate locally. | Feature and value code proposal |
| `etim-sheets` | Read stored sheet text | Use etim-sheets on [saved sheets]. Quote each value. Validate locally. | Sheet proposal with shared and product-specific facts |
| `catalog-share-pack` | Share reviewed public results | Use catalog-share-pack for [dated CSV]. Keep the ZIP local. | `runs/pack-*.zip` with checksums |
| `catalog-ingest-pack` | Test approved batches offline | Use catalog-ingest-pack on [approved held-values folder]. Dry run only. | Batch counts and `runs/ingest-*.zip` |

## Write a prompt in 5 steps (2 min)

1. Name the skill.
2. Give the exact input file or confirmed site.
3. List the missing fields.
4. Set limits for pages, time, spending and browsers.
5. Name the result where work should stop.

> Use catalog-scrape on example-controls.com for images and descriptions. After checks pass, cap the pilot at 20 products, 10 minutes, zero paid work and one browser. Stop at the local summary.

## Fill missing fields from saved links (5 min to set up)

Use the [gap run](../_templates/firm-gap-fill/CONTEXT.md) after its scope and model checks pass. Stop at the first failed check.

1. [Discover](DISCOVER.md) available fields on the saved product links after checking existing data.
2. [Decide which fields are worth pursuing](AFTER-DISCOVERY.md).
3. [Pick one method](../_templates/firm-gap-fill/03_method_pick/CONTEXT.md) that matches all required answers on 12 products.
4. Scrape approved gaps with that method.
5. Verify 10 random links before ETIM review and local packaging at `06_package`.

> Continue [gap run] through discovery, worth, method selection, capture, audit and ETIM review. Respect recorded limits. Stop at the first failed check or the local fill-only package.

For a whole site, use the [manufacturer stages](../_templates/manufacturer/CONTEXT.md) starting at `00_worth`. A pilot covers only its sample.

## Review ETIM (5 min to set up)

1. Use `etim-classify` for product types.
2. Use `etim-mapping` for structured specs in each class.
3. Use `etim-sheets` for values supported by exact product codes in stored sheets.
4. Validate each proposal locally.

> Use the three ETIM skills on [saved jobs]. Hold unsupported values. Stop at validated proposals.

For a dated export, follow the [ETIM run](../_templates/etim-run/CONTEXT.md) through independent review and offline packaging.

## Resume and share (about 2 min to check status)

1. Run `python3 _tools/share.py status` from the project folder.
2. Open the first unfinished stage’s `CONTEXT.md`.
3. Recheck [limits](PARALLEL.md) before resuming that stage.
4. Check the selected dated files and `deliverables/SUMMARY.md` for private data.
5. Use `catalog-share-pack` only for reviewed public files.

> Use catalog-status on [job]. Resume at the first unfinished stage if checks pass. Use catalog-share-pack only for [reviewed files]. Stop at the local ZIP.

## Avoid 3 common mistakes

1. Check a fresh read-only export when local results say “unknown.” A missing hit proves nothing about live data.
2. Require exact product evidence before counting a field. A shared link alone leaves the value on hold.
3. Stop all workers for a site on denial. Never switch routes to bypass it.
