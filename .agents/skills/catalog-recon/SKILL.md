---
name: catalog-recon
description: >-
  Claim a Catalog manufacturer recon job (`kind=recon`), probe free crawl
  platforms (`shopify-json`, `woocommerce`, `direct`), enforce no-Firecrawl
  configs, run and check a 20-product pilot for SKU/name/image/spec collisions,
  and submit or report blockers cleanly. Use when onboarding or reconfiguring
  a manufacturer website.
---

# Catalog recon (free strategies only)

Configure ONE manufacturer to scrape cleanly for free and prove it with a
pilot run. Never spend Firecrawl credits (`static`, `spa`, `firecrawl_map`,
`ctx.render`).

## Before you start

Rules: [rules.md](../../../_shared/rules.md) (one home: site access, links only, todo list,
logging a gap instead of improvising). Done when: every unit of the request is processed or carries a written reason; outputs named in this skill's Report exist; checks in the procedure passed.

## Procedure

1. Claim the next recon job and run free platform probes (`robots.txt`, Shopify
   JSON, WooCommerce Store API, sitemaps):
   ```sh
   uv run python .agents/skills/catalog-recon/scripts/claim_and_probe.py \
     --worker recon-skills-1 --run-dir runs/recon-session
   ```
   - If `probe.recommended_strategy == "blocked"` (`robots`), skip piloting and
     submit a `blocked` outcome with exact evidence.
2. Read `job_path` (`instructions`, `context`, `feedback.mine`), `probe_path`,
   and any cached domain playbook in `_shared/domain-profiles.json`
   (`uv run python scripts/replay_sample_100.py domains`) to see whether the
   domain needs proxy routing, a discovered public JSON API, JS rendering,
   PDF datasheet parsing, or is Cloudflare-blocked.
3. Draft a free declarative YAML config (`shopify-json`, `woocommerce`, or
   `direct`) in `runs/recon-session/units/<slug>-config.yaml`.
   - If the site requires JS rendering, login, or a custom Python extractor not
     solvable declaratively in v1, submit a blocker or release with the reason.
4. Validate no-Firecrawl rules, save config, run pilot, poll `/wait`, and run
   automated checks for SKU validity, repeated names or assets, and missing
   product fields:
   ```sh
   uv run python .agents/skills/catalog-recon/scripts/pilot_and_check.py \
     --slug <slug> \
     --config-file runs/recon-session/units/<slug>-config.yaml \
     --run-dir runs/recon-session
   ```
   - Exit code `2` lists exact config or pilot collision failures. Fix the YAML
     and re-pilot until clean (or report a genuine blocker).
5. Check the site for competitor cross-reference tables/PDFs/tools, write your
   final recon JSON (`outcome`, `summary`, `pilot_run_id`, `enumerators`,
   `grain`, `cross_references`, `cross_reference_search`, `feedback`), and
   submit (or `--release` if blocked):
   ```sh
   uv run python .agents/skills/catalog-recon/scripts/submit.py \
     --item-id <id> --worker recon-skills-1 \
     --proposal-file runs/recon-session/units/recon-<id>-proposal.json \
     --run-dir runs/recon-session
   ```

## New site: survey and playbook

For a manufacturer site (not a queue job) use the manufacturer workspace
(`_templates/manufacturer/`, stages 03-05). Checklists:
[site survey](references/site-survey.md), [playbook](references/playbook.md).
