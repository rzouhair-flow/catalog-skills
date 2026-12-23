# Run `sh setup/doctor.sh` from the project folder (1 min)

First visit? Complete [setup](../setup/START-HERE.md). See the [glossary](GLOSSARY.md) for terms.

## Size the next batch (2 min)

1. Read the browser limit from [doctor.sh](../setup/doctor.sh).
2. Run `df -h .` to check for at least 10 GiB free disk.
3. Run `uv run python -m catalog_skills.capacity --want browser=1 subagent=1` with the actual counts for **all** simultaneous work.
4. Record the results, remaining assistant quota and spending limits in `pre-run.md`.
5. Repeat before each batch. Stop if any required job is queued, quota is unknown or a limit would be exceeded.

> Check local capacity for two sites with one browser and one assistant each. Show disk, CPU, memory, quota and granted jobs. If the two pairs won’t fit, check one pair. Plan only.

[Setup](../setup/install.sh) subtracts 4,096 MiB from installed RAM, divides by 1,332 MiB per browser and rounds down, between 0 and 6. Doctor uses the smaller of this result and your saved allowance.

| Machine RAM (approx. GB) | Setup ceiling | Live reserve (GiB) | Available RAM needed for 1 pair / 2 pairs (GiB) |
| --- | ---: | ---: | ---: |
| 8 | 3 | 6 | 7.5 / 9 (two impossible) |
| 16 | 6 | 6 | 7.5 / 9 |
| 32 | 6 | 8 | 9.5 / 11 |
| 64 | 6 | 16 | 17.5 / 19 |

These examples assume the stated size in GiB. [Live capacity](../src/catalog_skills/capacity.py) reserves the larger of 6 GiB or 25% of total RAM. It counts 1.2 GiB per browser plus 0.3 per assistant. The CPU limit is the logical processor count minus two, bounded to 1–6 jobs. Two pairs need four jobs and at least six logical processors.

## Split work across sites (2 min)

1. Start one coordinated job per site with one isolated browser and one tab. Keep stages in order.
2. Queue three sites by default, six at most. The live check grants **at most two browsers total**. Stagger permitted launches by about 60 seconds.
3. Keep proxies off by default. Allow one browser per approved fixed proxy for its assigned range.
4. Add tabs only after clean pages, up to six per browser. Keep the same site-wide pace.
5. Check memory again before adding tabs. Keep at least 4 GiB available after projected use.

The [fleet](../.agents/skills/browser-fleet/SKILL.md) estimate is about 1–1.3 GB for one browser and its agent. Also check browsers × tabs × 0.5 GB. Two browsers with four tabs each need about 4 GB by that estimate. Use the larger estimate and respect the live grant.

The older six-browser capture plan (one direct plus five fixed proxies) exceeds today's grant. The [method comparison](../_templates/firm-gap-fill/03_method_pick/CONTEXT.md) needs three browsers plus HTTP, so it also stays on hold under this limit. Never split a capacity request to bypass the limit.

> Plan discovery for example-lighting.com and example-controls.com. Use isolated sessions, one tab each and no proxies. Queue any site that won't fit. Show the first step that must wait.

## Choose the cheapest accurate method (about 5 min to review)

Reuse saved evidence, product exports and listings first. Fewer requests save time even on a fast machine. For the gap workflow, rank the permitted methods in this order.

1. **Script** — read structured data already embedded in a page. No extra page load.
2. **Plain HTTP** — request page text without loading images or running page scripts.
3. **Headless browser** — run page scripts without a visible window when text alone lacks values.
4. **Approved proxy** — compare HTTP then headless through a fixed route. Include traffic charges. Skip both without approval.
5. **Visible browser** — use the fully loaded page for comparison. A visible-only winner needs manual capture and review.

> Review saved method results for [site]. Pick the cheapest single method matching all required fields on 12/12 products, including two difficult variants and confirmed absences. Hold if evidence or capacity is missing.

## Slow down or stop (1 min to log)

1. Check robots.txt for delays and time windows before access. Quote closed paths; they do not stop a run (rule 3.8).
2. Space page starts at least 2 seconds apart across the site, including all tabs and workers. Apply stricter site limits. Hold if parallel checks cannot comply.
3. For slow but permitted loads, add 0.5 seconds per slowdown, at most once a minute. Keep the longer gap through 20 clean pages.
4. On 401, 403, 429, CAPTCHA, challenge or denial, stop **every worker on that site immediately**.
5. Mark `check.md` failed with UTC time, status, reason and any `Retry-After` wait. Omit credentials.

> Apply the [site] stop rules. Record the failure locally. Never solve challenges, change routes or reassign refused work.

## Resume from saved progress (2 min to check)

1. Ask for [status](USAGE.md#status) to locate the first failed or unfinished stage.
2. Confirm access is permitted and any required wait has elapsed.
3. Repeat the resource and budget checks above.
4. Resume only missing pages from the saved queue and cache under the [mandatory rules](../_shared/rules.md).

> Run catalog-status for [job]. Check permission, wait time and limits. Resume the first unfinished stage only if cleared. Skip cached pages and stop at the next failed check.
