---
name: browser-fleet
description: >-
  Coordinate a fleet of hc agents, each driving one isolated direct or proxied
  Playwright browser, to capture product links (spec sheet, description,
  install guide, certificates, image) for MANY rows over MANY manufacturer
  hosts. Use for a rep firm's gap queue, a new product/row list spread over
  several sites, one huge host to split over proxies, or a full-site discovery
  run. For one site's stages alone use the manufacturer line (AGENTS.md).
---

# Browser fleet (coordinator)

You are the **coordinator**: you plan, launch, watch and commit; agents do the browsing.
Every pace, tab, proxy, hand-off and page-economy rule lives in [_shared/rules.md](../../../_shared/rules.md)
sections 3.1–3.7. Use the latest explicit operator settings over repository defaults and saved plans.
Start independent work without a fixed gap. Share 429 and Retry-After across the affected host.

Set two names once and use them everywhere: `RUN=runs/<job>` (git-ignored work folder) and
`JOB=<short tag>` (prefix of every output file, e.g. `gap2`). Agent names start with `<JOB>-`.

## Steps

1. **Input -> per-host queue.** Group the rows by maker host into `$RUN/by-host/<host>.json`
   (keep each row's id, sku, name, category, product_url, the missing fields, and a `url_note`
   when it has no URL). Rows with no known site go to `by-host/no-site.json`; find the site from
   the maker's own pages or a web search, confirm it by matching product names, never guess.
   Write `$RUN/QUEUE.md`: one line per host with rows, page URLs, no-url rows, status.
   Done when every row sits in exactly one host file and QUEUE.md totals equal the input count.
2. **Routes and configs.** Use [Obscura setup](../../../setup/START-HERE.md) for each MCP server.
   Save the direct config as `$RUN/mcp/proxy-0.json`, and one per approved fixed route as
   `$RUN/mcp/proxy-N.json`. Use a private launcher for credentials. Keep secrets out of configs.
   Follow rule 3.2 for method order. Use the existing visible proxy template only for final review.
3. **Brief and launch, biggest hosts first.** Per host pick a mode, copy its brief from
   `references/` into `$RUN/` once, and launch with [scripts/launch.sh](scripts/launch.sh):

   | Host shape | Mode | Brief |
   |---|---|---|
   | large (more than about 300 pages) | 1 lead (01-05, URL list, capture method), then range agents per bot tier | [brief-lead.md](references/brief-lead.md) + [brief-split.md](references/brief-split.md) |
   | medium | 1 lead does everything | brief-lead.md (no split) |
   | many small hosts (under about 50 rows each) | run independent hosts together | [brief-small.md](references/brief-small.md) |
   | "find every product", new maker | full-site discovery, then capture | [brief-fullsite.md](references/brief-fullsite.md) |

   **Model:** `launch.sh` starts the agent that won the host's test, on its runner model (rule 4.6);
   product data is read on the tested model
   (`HOST=<slug>`, rule 4.6) and refuses a host without one. Agents that walk several small hosts: group
   hosts with the same setting and pass one of them.
   Use direct plus approved fixed proxies. Before each wave run `sh setup/doctor.sh`.
   Apply explicit settings or use all eligible work. Use zero start gap. Share rate responses across workers.
   Launch all granted browsers together. Apply F9–F12 from the [host checklist](../../../_templates/manufacturer/00_worth/discovery-checklist.md). Mark F11 and F12 active before Obscura. Use Chrome 143 first. Test CatalogSkills in a fresh session on that same URL. Honor rate holds. Record failed resources individually. Check F12 only after the gate verifies both sets of timings and field gaps. Check the clean and warm loads in obscura.json against routes.json before visible MCP. Tick F11 only when the gate verifies the native profile, cookie counts, readiness and field comparison. Record failures as blocked.
   Use explicit requested counts or size the run to eligible work. At launch, every batch, every 15 minutes and on resume, report requested vs live runs, browsers, busy tabs and eligible work. Investigate shortfalls immediately and refill healthy slots. Track successes, failures and seconds per route. Adjust under rule 3.7.
   Done when every launched agent shows `working` in `hc ls` and QUEUE.md says RUNNING.
4. **Watch.** Set `JOB`, `TARGET_RUNS` and `TARGET_BROWSERS` from the request or saved host plan. Start [scripts/watch.sh](scripts/watch.sh) in the background; it exits on an
   agent's DONE, BLOCK, READY, question or failure. Handle the event (step 5), then restart it.
   Report progress from `manufacturers/STATUS.md` / `runs/status.html` (`_tools/status.py`, refreshed by
   the watcher every 15 min and on each commit) and the agents' `progress.txt` lines, never from memory.
   Briefs require the rules 5.9 progress format.
5. **Act on each event** with the messages in [references/messages.md](references/messages.md):
   - `READY FOR SPLITS <n>`: compute ranges (`scripts/remain.py`), launch range agents.
   - Apply rule 3.3 to the affected scope. Never reassign a refusal. For an isolated timeout,
     browser crash or verified temporary outage, defer only that URL and keep healthy workers running.
   - Apply continuous work stealing under rule 3.7. Check all eligible queues before retiring a worker.
     Use an exclusive hand-off of unstarted rows for manual ranges without atomic queue support.
   - Use the first qualified capture method. Extend a timeout only after failure.
   - Check queue advancement as well as process health. Distinguish scheduled waits from stalls.
     Apply rule 5.2 automatically, verify new saves and restart the watcher after each event.
     Report a terminal blocker only for the affected scope, including its resume condition.
6. **Merge and commit.** When every range of a host is DONE, tell the lead to merge (all split
   folders included), check `<JOB>-results.csv` has one line per row, `hc kill` the host's
   agents, update QUEUE.md, then `git add manufacturers/<host>` and commit
   `"<JOB> <host>: <rows> rows (found <n>, page_only <n>, not_found <n>), <browsers/proxies>, <blocks>"`.
   Done when the host's line in QUEUE.md says DONE (committed).
7. **Report** one table: domain, rows, progress, found, blocks. Then the next host or job.

## Fewer pages first (rule 3.11)
Before launching a big host, check each item: it cuts more time than any extra browser.
- **Feed first:** ask for the maker's or a distributor's product export (the user or rep firm asks).
- **Every sitemap**, the category pages and any product finder (models), in 02.
- **Listing first:** fields stated on listing/family pages come from there; JSON in the page first.
- **Coverage:** verify all mandatory fields on the 10% sample (maximum 200). Recheck absences against the source map. Seek images and report their coverage separately.
- **Cheap pages:** same-origin `fetch()` capture; never load a page twice.
- Classify document pages (spec/product bulletin, install guide, manual, certificate, article)
  and attach them to their product; articles are not products.

## Hard lines
Links only (no downloads); never compose URLs; never solve a captcha; never switch or rotate a
proxy inside a range; Neon and Proflowsion are read-only; credentials never printed or stored
outside the keyring; agents never commit (the coordinator does).
