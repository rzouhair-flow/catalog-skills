---
name: browser-fleet
description: >-
  Coordinate a fleet of hc agents, each driving one visible proxied
  Playwright browser, to capture product links (spec sheet, description,
  install guide, certificates, image) for MANY rows over MANY manufacturer
  hosts. Use for a rep firm's gap queue, a new product/row list spread over
  several sites, one huge host to split over proxies, or a full-site discovery
  run. For one site's stages alone use the manufacturer line (AGENTS.md).
---

# Browser fleet (coordinator)

You are the **coordinator**: you plan, launch, watch and commit; agents do the browsing.
Every pace, tab, proxy, hand-off and page-economy rule lives in [_shared/rules.md](../../../_shared/rules.md)
sections 3.1, 3.6, 3.9-3.12 and decisions D8-D17: read those before step 3. The fleet is the user's
own navigation in visible browsers, automated: it is not a crawler, so pace comes from the
site's own signals and never from robots `Crawl-delay` (rule 3.1). `Disallow` paths are quoted and opened only for products and documents (rule 3.8).

Set two names once and use them everywhere: `RUN=runs/<job>` (git-ignored work folder) and
`JOB=<short tag>` (prefix of every output file, e.g. `gap2`). Agent names start with `<JOB>-`.

## Steps

1. **Input -> per-host queue.** Group the rows by maker host into `$RUN/by-host/<host>.json`
   (keep each row's id, sku, name, category, product_url, the missing fields, and a `url_note`
   when it has no URL). Rows with no known site go to `by-host/no-site.json`; find the site from
   the maker's own pages or a web search, confirm it by matching product names, never guess.
   Write `$RUN/QUEUE.md`: one line per host with rows, page URLs, no-url rows, status.
   Done when every row sits in exactly one host file and QUEUE.md totals equal the input count.
2. **Proxies and configs.** One MCP config per proxy: copy
   [scripts/mcp-proxy.json.tmpl](scripts/mcp-proxy.json.tmpl) to `$RUN/mcp/proxy-N.json` with
   `N` set. Credentials stay in the keyring (`secret-tool catalog-proxy-N`); configs hold only the
   number. Note which proxies share a subnet: a site that bans one tends to ban its neighbour.
   Check RAM: about 1-1.3 GB per browser+agent; browsers x tabs x 0.5 GB must fit.
3. **Brief and launch, biggest hosts first.** Per host pick a mode, copy its brief from
   `references/` into `$RUN/` once, and launch with [scripts/launch.sh](scripts/launch.sh):

   | Host shape | Mode | Brief |
   |---|---|---|
   | large (more than about 300 pages) | 1 lead (01-05, URL list, capture method), then range agents per bot tier | [brief-lead.md](references/brief-lead.md) + [brief-split.md](references/brief-split.md) |
   | medium | 1 lead does everything | brief-lead.md (no split) |
   | many small hosts (under about 50 rows each) | one agent per proxy walks a host list, one browser per host | [brief-small.md](references/brief-small.md) |
   | "find every product", new maker | full-site discovery, then capture | [brief-fullsite.md](references/brief-fullsite.md) |

   **Model:** `launch.sh` starts the agent, model and effort that discovery tested for that host
   (`HOST=<slug>`, rule 4.6) and refuses a host without one. Agents that walk several small hosts: group
   hosts with the same setting and pass one of them.
   Browsers per host = **6, mandatory** (D21): the lead on the direct browser + one per proxy 1-5,
   kept while lines remain. Stagger launches about 60 s.
   Done when every launched agent shows `working` in `hc ls` and QUEUE.md says RUNNING.
4. **Watch.** Run [scripts/watch.sh](scripts/watch.sh) in the background; it exits on an
   agent's DONE, BLOCK, READY, question or failure. Handle the event (step 5), then restart it.
   Report progress from `manufacturers/STATUS.md` / `runs/status.html` (`_tools/status.py`, refreshed by
   the watcher every 15 min and on each commit) and the agents' `progress.txt` lines, never from memory.
   Briefs require the rules 5.9 progress format.
5. **Act on each event** with the messages in [references/messages.md](references/messages.md):
   - `READY FOR SPLITS <n>`: compute ranges (`scripts/remain.py`), launch range agents.
   - `BLOCK` on one proxy: D10, re-split its lines over the others (hand-off), then start
     [scripts/retry-proxy.sh](scripts/retry-proxy.sh) in the background with the status and
     `Retry-After` the agent reported: it logs `dropped.tsv`, waits (rule 3.12) and re-spawns that
     proxy's browser, which tests 1 page and then takes a hand-off. A second drop of the same proxy, or
     blocks on two proxies inside one wait, stop the host (D9).
   - A browser done with its batch: **hand-off at once** (rule 3.10, D21), the busiest agent of that
     host writes half of its remaining lines to the free agent's todo file. A host never runs under 6.
   - Speed: if a host is slow and clean, test a lower gap on ONE browser for 100 pages, then the
     rest (rule 3.1 steps). Fetch-based capture inside the browser beats full renders.
   - An agent idle between batch timers is normal: check its last line before nudging.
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
- **Stop early:** a field absent on 12/12 check pages is `not published`, not hunted in 06.
- **Cheap pages:** same-origin `fetch()` capture; never load a page twice.
- Classify document pages (spec/product bulletin, install guide, manual, certificate, article)
  and attach them to their product; articles are not products.

## Hard lines
Links only (no downloads); never compose URLs; never solve a captcha; never switch or rotate a
proxy inside a range; the read-only database and Catalog are read-only; credentials never printed or stored
outside the keyring; agents never commit (the coordinator does).
