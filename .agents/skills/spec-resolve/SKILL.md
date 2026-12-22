---
name: spec-resolve
description: >-
  Find spec sheets for a LIST of products (SKU, part number, product URL) with
  page-level exact-row evidence, using free deterministic steps and zero model
  calls. Use for "get spec sheets for these products", a rep firm's missing-sheet
  queue, or a coverage target on existing rows. For scraping a whole site from a
  URL use catalog-scrape instead.
---

# Spec resolve (product list -> verified spec sheets)

## Before you start

Rules: [rules.md](../../../_shared/rules.md) (one home: site access, links only, todo list,
logging a gap instead of improvising). Done when: every input row is in `verified.csv` or `unresolved.csv` (sum = input); every verified row passed the resolver matcher; refusals tried with `--browser-fallback` before being reported.

## The thing to understand first

**The model writes rules, not rows.** The resolver decides every row it can
with deterministic checks. You only read what it could not decide, and every
answer you give is saved as a rule in `_shared/spec_rules.json`, so the
next run decides that kind of row itself. Never read PDFs or HTML in bulk
yourself; read `summary.json` and the decision packets.

## Procedure

1. **Run it** (read-only, cached, honours robots.txt and a per-host delay):
   ```sh
   uv run python .agents/skills/spec-resolve/scripts/resolve.py resolve \
     --input queue.csv --run-dir runs/<job> \
     --known-good already-verified.csv --exclude already-verified.csv \
     [--browser-fallback]   # in a harness, when the site refuses plain HTTP
   ```
   Input columns: `product_id, manufacturer, sku`; optional
   `manufacturer_id, factory_part_number, product_name, product_url`.
   `--known-good` teaches URL templates from links whose URL embeds the SKU.
2. **Read `summary.json` only.** It gives verified counts by method and by
   manufacturer, unique documents, refusals (403/robots), and unresolved reasons.
3. **Work the decision packets** in `decision_packets.jsonl`, smallest first:
   * `source_discovery`: no PDFs found but the site's JS exposes API paths.
     Pick ONE endpoint that answers a SKU query, test it once, and save it as
     `identity_api: {"url": "...{sku}..."}` under the manufacturer in
     `spec_rules.json`. Or save `literature_pages` / `pdfs` you found.
   * `row_review`: the exact code is printed but the line has no ratings.
     Answer `{"product_id", "verdict": "accept"|"reject", "reason"}` per line in
     an answers file, then
     `... resolve.py apply-decisions --run-dir runs/<job> --answers answers.jsonl`.
     These are yes/no reads of one printed line: give them to the cheapest
     model, not to yourself. Check the benchmark first:
     `uv run python -m catalog_skills.model_choice --task spec-review`.
     If it says `unbenchmarked`, use the smallest available model (in Claude
     Code: a subagent with `model: haiku`), label the choice provisional, and
     send at most 10 packets per call, packet JSON only. Escalate only its
     rejects and low-confidence answers, once, to a stronger model; you
     review only the final accepts. Report packets, model per stage, tokens.
4. **Re-run** step 1. Saved rules and cached downloads make it cheap. Stop
   when a re-run moves nothing.

## Other commands

* `resolve.py discover --url https://www.maker.com/` - literature pages, PDFs
  and JS API candidates for one site (observations only).

## Report

Verified unique products and unique documents (a `#page=` fragment is not a
new document), counts by method and manufacturer, held-by-rule count,
refusals, decision packets left, and the path to `verified.csv` /
`unresolved.csv`. Model calls inside the resolver are always 0; report the
packets you answered instead.

## References (load only the one you need)

- [unresolved-routes.md](references/unresolved-routes.md): symptom -> cause -> route for rows that will not resolve.
- [resolver-behaviour.md](references/resolver-behaviour.md): matcher rules, title-block drawings, URL-pattern breaker, links first.
- [scanned-pages.md](references/scanned-pages.md): vision transcripts for image-only PDF pages.
- [browser-ladder.md](references/browser-ladder.md): proxy save command, dialog handling, per-site results.
