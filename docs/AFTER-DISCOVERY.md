# Open one site's `fields.csv` beside `worth.md` (1 min)

## Answer the [worth questions](../_templates/manufacturer/00_worth/worth-questions.md) (2 min per site)

> Read [site folder]/fields.csv and worth.md. Draft worth-questions.md and pre-run.md locally using the assigned limits. Mark defaults, holds and skipped fields. Show the estimated pages, time and cost. Stop before any site access.

| Question | What the answer changes | Suggested answer |
| --- | --- | --- |
| Pursue this host? | Opens or closes the next stage | Pursue, pursue named fields only, or skip using the verdicts below |
| Which missing fields? | Limits what can be collected | Only useful blanks with evidence for the exact [SKU](GLOSSARY.md) |
| What caps apply to pages, minutes, tokens and money? | Stops work before the first limit would be exceeded | Use assigned caps. Without a ceiling, local evidence only and zero paid work |
| What deadline (UTC)? | Sets an absolute stop even if minutes remain | Use the assigned date and time. Hold if missing |
| How many parallel browsers? | Limits simultaneous sessions | Start with one if granted. Zero means no browser |
| Use approved fixed proxies (yes/no and count)? | Controls which routes can be tested | No, 0. Record only the choice and count |

Use the smallest of your browser allowance, the [live grant](PARALLEL.md) and `(available GiB − 4) ÷ 1.3` rounded down.

## Turn verdicts into a decision (1 min)

1. Include `provides` and `sometimes` by default within budget.
2. Skip `never` and flag `click_only` without activating buttons. Skip the site if these are its only results.
3. Hold `shared_link` for [row-level proof](../_templates/firm-gap-fill/03_held_resolve/CONTEXT.md). Keep zeros below 30 relevant pages on hold too.
4. Compare the estimate with every cap. Count distinct affected products per field and unique pages across fields.
5. Mark unattended choices `default` in `worth.md` with reasons for excluded fields.

For example, 60 unique pages at 6 seconds and 100 tokens each take 6 min and 6,000 tokens. Add 10 min and 2,000 tokens for discovery to get 16 min and 8,000 tokens. Record the proposed method and its cost basis. Check paid usage separately.

## Copy the [three-site example](DISCOVER.md) (2 min)

Fictional limits for the full job per site, including discovery. The two active sites have an assumed grant of one browser each. These decisions cover the next checks only.

| Site | Pursue? | Missing fields | Pages / minutes / tokens / spend | Deadline UTC | Browsers | Proxies |
| --- | --- | --- | --- | --- | ---: | --- |
| example-lighting.com | Yes | image, spec_sheet, description | 100 / 25 / 10,000 / $2 | 2027-01-12 15:00 | 1 | No, 0 |
| example-controls.com | Named fields only | image, description. Hold shared sheet | 80 / 20 / 9,000 / $1 | 2027-01-12 14:45 | 1 | No, 0 |
| archive.example-lighting.com | Skip | None. Flag generated sheets | 0 live / 2 / 0 / $0 | 2027-01-12 14:30 | 0 | No, 0 |

## Save one decision per site (2 min)

Use `manufacturers/<host>/00_worth/output/` for a manufacturer or `runs/<job>/03_discover/<host>/` for firm gaps.

1. Save the six answers in `worth-questions.md`.
2. Record the host, fields, caps, deadline, available RAM, grant, browser and proxy counts in `pre-run.md`. Include disk and quota checks.
3. Start `check.md` with `pass` only for a funded, bounded pursuit with evidence and both forms. Otherwise write `fail: skip` or `fail: reason`.
4. For passing gap sites, write approved field names in `fields.txt` separated by spaces. Use only `image spec_sheet documents description specs` as applicable. SKU is always checked.
5. Recheck limits before [method selection](../_templates/firm-gap-fill/03_method_pick/CONTEXT.md) and before capture. The current two-browser ceiling blocks the three-browser comparison even after a worth pass.

> Check [job] locally for missing answers, stale limits and failed checks. List sites ready for the next check and explain every hold. Do not start capture.
