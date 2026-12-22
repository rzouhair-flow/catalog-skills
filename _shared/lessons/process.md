# Lessons: Process and user corrections

How runs go wrong: stopping early, scope, surveys on bad samples, shell pitfalls, unchecked counts.

- Match the approved tenant and domain before reporting completion. Check brand URLs on the parent manufacturer before interpreting a zero on a standalone brand ID.
- Editing a running Bash wrapper changed the unread script contents and caused a parse error after the fast download pass. Use a frozen script body for long-running jobs and resume from the durable file ledger.
- User correction (example, 2026-12-09): "why do you stop after some trials". A new resolver step (product pages) was added but earlier batches were never re-run with it, and I kept asking "should I...?" between runs. Rule: after adding a step, re-run every unresolved row through the full ladder before reporting; report rows checked vs rows verified separately; only stop to ask for spend, writes, or scope the user owns.
- User correction (example, 2026-12-09): spec-resolve treated 403/Cloudflare as "refused" and moved on, though AGENTS.md says blocked sites fall back to Playwright in a harness. TE (403 to plain HTTP) was skipped for that reason. Rule: a new tool must honour the pack's existing rails; check AGENTS.md rails before reporting a site as blocked.
- Line-card scope (example): line cards hide behind differently named pages and JS widgets (lighting.exchange). Rule: enumerate every card page, render JS cards, and match on logo alt text + link URLs before calling a maker out of scope.
- Data-quality rules need a precision audit before use (example pilot, 2026-12-09): first pass flagged site boilerplate as names ("Powered By INxSQL"), nav menus and other parts' notices as lifecycle, a table header as a part. Rule: after any verify run, sample 5 findings per correcting rule; fix the rule + add a regression test, never edit rows by hand.

## Survey on non-product URLs reads as an empty site
- Failure: PECO/Milbank/LumenTruss recipes came back 0/0 fields and "proven" (0 >= 0.9*0).
- Signal: page_kinds all "other"; sample URLs are category/family/legal pages.
- Rule: empty sample = status `no_product_pages_in_sample`, never proven; feed real product URLs (`--urls` from the export) or walk the site in the browser to find them first.

## Subagent counts need a code cross-check
- nVent playbook agent reported family sizes 105/29 from exploration pages; check set had 45 children.
- Rule: compare replay children with family_explode.page_parts on cached HTML before reporting (matched 14=14, 6=6).

## zsh does not split $VAR: two URLs became one request
- Failure: `U=$(sed -n '1p;300p' file); script $U` passed both URLs as ONE argument joined by a newline; the browser requested a malformed URL (likely 404).
- Rule: pass URL lists as a file, or `${(f)U}` in zsh. Never feed a variable holding several URLs to a fetcher.
