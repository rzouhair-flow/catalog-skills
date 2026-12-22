# 01_scope - confirm host, brands and rows

One job: name the official host for this workspace, map brands to host paths with proof, and
collect the stored rows to check later.

## Inputs
- Working (this run): the user's request (manufacturer name or site URL, optional baseline CSV)
- Reference (every run): `_shared/rules.md` (sections 1 and 3)
- Reference (every run): `_shared/known-sites.md` (the host's row, if any)
- Reference (every run): `_shared/neon.md` (only when the read-only database is reachable)
- Reference (every run): `_shared/lessons/process.md` (line-card scope)

Do NOT load: other skills, other runs, site recipes or playbooks (later stages read them).

## Process
1. `uv run python _tools/gate.py <M>/01_scope` (require 00_worth pass).
2. Read the host's row in `known-sites.md`. A known block: skip rung 1 and use the Playwright
   MCP browser (rules 3.2 rung 2) for every page step of this manufacturer.
   Write a `bot tier: open|guarded|strict` line in `scope.md` with its evidence (bot/CDN service or
   challenge seen, any 429/`Retry-After`, `known-sites.md` history); it sets browsers x tabs in 06
   ([rules 3.9](../../../_shared/rules.md#3-site-access)). Never from robots `Crawl-delay`.
3. Confirm the official site from the publisher's own pages (never guess between similar
   companies; two companies may share a name, e.g. Current HLI vs Current GLI). Brand pages on
   both a brand subdomain and the parent host: the host holding the product detail pages is this
   workspace; list the other hosts in `scope.md`. Out-of-scope brands: write the path pattern that
   excludes them on a `scope paths:` line in `scope.md` (02 applies it). Brands on a parent site: browser step, open the parent's brand menu or footer
   (rung order in rules 3.2) and record each brand -> host/path with the page that shows it.
   No engine command maps brands yet: if the menu cannot be read, log a gap.
4. Stored rows: with the read-only database, run the query in `neon.md` for this manufacturer into
   `<M>/01_scope/output/rows.csv`; else copy the user's baseline file there unchanged
   (columns `product_id, manufacturer, sku, product_name, product_url`). No rows: say so.
5. Write the origin (scheme + host, no path) as the only line of `output/origin.txt`.
6. Feed first ([rules 3.11](../../../_shared/rules.md#3-site-access) item 1): write a `feed:` line in `scope.md`: a maker or distributor product
   export already in hand, or the request to make (to whom: the user or rep firm asks the maker). Capture
   goes on meanwhile.

## Outputs
- `scope.md` -> `output/` (origin, brand -> host/path + proof URL, baseline row count, out of scope)
- `origin.txt` -> `output/`
- `rows.csv` -> `output/` (optional)

## Check
Re-open every proof URL in `scope.md`. Write `output/check.md`: `pass` if each in-scope brand
maps to this host on the publisher's own page and `origin.txt` holds exactly one origin; else
`fail: <brand or reason>`.
`scope.md` has a `bot tier:` and a `feed:` line.
