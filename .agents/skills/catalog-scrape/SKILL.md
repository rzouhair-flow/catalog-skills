---
name: catalog-scrape
description: >-
  Scrape a manufacturer starting from nothing but its website URL: honour
  robots.txt, discover product pages (Shopify, WooCommerce, sitemaps), extract
  SKU, name, images, spec sheets and specs, then classify ETIM with cheap
  subagents. Use when asked to "scrape X", "get X's products", or given a
  manufacturer website. No Catalog queue needed.
---

# Catalog scrape (from a website URL)

## Before you start

Rules: [rules.md](../../../_shared/rules.md) (one home: site access, links only, todo list,
logging a gap instead of improvising). Done when: every unit of the request is processed or carries a written reason; outputs named in this skill's Report exist; checks in the procedure passed.

**A manufacturer site to capture in full** (playbook, every product, links): use the
manufacturer workspace, `_templates/manufacturer/` (stage 02 runs step 1 below). This skill is
the generic extractor for a quick pilot on a site with no playbook.

- You need the manufacturer's **website URL**. If you only have a name and
  cannot confirm the site, ask; never guess between similar companies.
- A rep firm is not a manufacturer: ask for its line card instead.
- For an unfamiliar publisher, scan the [publisher recovery patterns](references/manufacturer-recovery.md)
  and identify the available evidence sources before choosing the pilot.

## Procedure

1. **Discover** (no product fetches yet):
   ```sh
   uv run python .agents/skills/catalog-scrape/scripts/scrape.py \
     --url https://www.example.com --run-dir runs/<slug> --discover-only
   ```
   Read `source`, `filter`, `crawl_delay`, `urls_found`, `sample`.
   - Brand hosted on a parent site: use `--include` with the observed brand path.
   - `filter: all_pages` means no product-looking paths were found: inspect
     `sample` and pass an `--include` regex that matches product URLs.
   - `robots_disallow_all` or `urls_found: 0` (exit 2): diagnose using `_templates/manufacturer/02_discover`.
     Apply rules 3.3 and 5.2 to the affected scope. Repair the input or use a permitted method, then rerun. Continue independent work during recovery.
   - `--max-products` also caps discovery (default 20): pass a high value with `--discover-only`.
2. **Pilot** 20 products, then check the summary:
   ```sh
   uv run python .agents/skills/catalog-scrape/scripts/scrape.py \
     --url https://www.example.com --run-dir runs/<slug> --max-products 20
   ```
   For an import or sales handoff, use the [quote-ready criteria](references/quote-ready-products.md).
   Verify all four fields on 2–3 products across the publisher's templates
   before scaling. The extractor's populated-field counters are discovery
   signals. Report verified coverage and the count that passes all four checks.
   - `--fetch-pdf` downloads each primary PDF: only for spec proof in counted scope (rules 2.3).
   - Follow [rules 3.2 and 3.7](../../../_shared/rules.md#3-site-access). Embedded JSON, HTTP,
     Obscura via Playwright MCP, WebKit, Chromium, then visible MCP with an approved proxy.
     Use direct and approved proxies together for parallelism. Respect denials and CAPTCHA under rule 3.3.
3. **Scale**: same command with a larger `--max-products`. robots.txt
   crawl-delay is honoured up to an engine cap of 15 s; a higher delay: open decision D4.
4. **ETIM** (optional), no OpenRouter needed in a harness:
   ```sh
   uv run python .agents/skills/etim-classify/scripts/shortlist.py \
     --extracted-file runs/<slug>/extracted.json --run-dir runs/<slug> \
     --out-name units/classify-unit.json --fetched-only
   uv run python .agents/skills/etim-classify/scripts/chunks.py split \
     --unit-file runs/<slug>/units/classify-unit.json --out-dir runs/<slug>/units/chunks --size 20
   ```
   Then follow `etim-classify` step 4: one cheap subagent per chunk, then
   `chunks.py merge`, then review only the low-confidence clusters yourself.


## Report

Origin, discovery source, products fetched / with SKU / name / image / spec
sheet / 5+ specs, ETIM decided, blockers, and the path to `extracted.json`.
For a coverage target on saved rows, keep the original denominator and report
per-manufacturer counts for each verified field and for rows passing all four
quote-ready checks. Record source absences, access limits, and holds by reason.

## Missing fields

[field-recovery.md](references/field-recovery.md): spec-resolve first, then publisher patterns,
recovery commands and the bounded learning pass.
