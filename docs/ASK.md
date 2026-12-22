# Copy the job below that matches yours, fill the <blanks>, paste it to your assistant (1 min)

Say what you want in your own words. The assistant picks the route in [AGENTS.md](../AGENTS.md), asks its questions, and stops at each check. Nothing is sent without your approval.

## Fill gaps from your catalog database

**"Get the <manufacturer> products in our catalog database that are missing <spec sheets>, and find them on <manufacturer>'s website."**
1. Reads the database read-only ([database guide](../_shared/neon.md)): products missing that field, with their saved product links.
2. Checks the site first: does it offer that field? ([discover](DISCOVER.md)). Asks you: pursue, some fields only, or skip ([questions](AFTER-DISCOVERY.md)).
3. Tests the cheapest method on 12 products, then scrapes only the missing ones.
4. Gives you: a fill-only file + `check.md` per stage. Route: [manufacturer stages](../_templates/manufacturer/CONTEXT.md).

## Fill a rep firm's gaps across all its manufacturers

**"Fill the catalog gaps for rep firm <firm>: every manufacturer on its line card, missing images, spec sheets, descriptions and ETIM."**
1. Lists the firm's manufacturers and, per site, the products missing each field.
2. Runs discovery on every site in parallel, then one go/skip table for you to answer.
3. Scrapes the pursued sites with several browsers at once ([parallel](PARALLEL.md)).
4. Gives you: one package per firm + a per-field "goal vs filled" report. Route: [firm gap-fill](../_templates/firm-gap-fill/CONTEXT.md).

## Other jobs you can ask for

| Say | What you get |
|---|---|
| "Which of <firm>'s manufacturers' sites actually have spec sheets and images? Don't scrape yet." | Discovery table per site, with verdicts |
| "Add <manufacturer> to the catalog from scratch." | A new manufacturer folder, pilot first, then the full run |
| "Classify ETIM for the <manufacturer> products missing a class or features." | Model test on known answers, then classes + features, reviewed |
| "Where did we stop, and what's next?" | Status per run, first unfinished step |
| "Pack the finished results for <person> to review." | A dated ZIP with summary and checksums |

## Make the request clear (5 rules)

1. Name the **source**: catalog database, a CSV, or a list of links.
2. Name the **scope**: one manufacturer, one rep firm, or a list.
3. Name the **fields**: images, spec sheets, descriptions, specs, ETIM.
4. Set a **limit**: max pages, time, or cost.
5. Say **stop point**: "discover only", "pilot only", or "full run, package, don't send".

Example combining all five: *"From the catalog database, take <manufacturer> products missing images or spec sheets, check the site first, pilot 50 products, stop before packaging, max 2 hours."*
