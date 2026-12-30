# Run `sh setup/doctor.sh` from the project folder (1 min)

First visit? Complete [setup](../setup/START-HERE.md). See the [glossary](GLOSSARY.md) for terms.

## Size the next batch (2 min)

1. Read the browser limit from [doctor.sh](../setup/doctor.sh).
2. Run `df -h .` to check for at least 10 GiB free disk.
3. Run `uv run python -m catalog_skills.capacity --want browser=1 subagent=1` with the actual counts for **all** simultaneous work.
4. Record the results, remaining assistant quota and spending limits in `pre-run.md`.
5. Repeat before each batch. Stop if any required job is queued, quota is unknown or a limit would be exceeded.

> Check local capacity for two sites with one browser and one assistant each. Show disk, CPU, quota and granted jobs. If the two pairs won’t fit, check one pair. Plan only.

## Run concurrently

1. Record requested runs, browsers and tabs per host. Complete [F9 and F10](../_templates/manufacturer/00_worth/discovery-checklist.md) before scaling.
2. Launch all granted sessions together. Use [shared browser capture](../_tools/browser-capture.md). Claim the next eligible page as soon as a tab is free.
3. Compare requested and active counts at launch, every 15 minutes, each batch and on resume. Repair failed workers and report capacity or access holds.

## Qualify each host

Test direct HTTP including embedded data, fixed proxy HTTP when enabled in setup, Obscura and visible Playwright MCP in order. Save outcomes and the highest clean browser count per [rule 3.7](../_shared/rules.md#3-site-access).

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
