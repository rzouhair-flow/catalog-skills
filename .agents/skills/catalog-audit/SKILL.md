---
name: catalog-audit
description: >-
  Run blind live-page catalog audits from Catalog's catalog work queue
  (`kind=audit`) with isolated `audit-` worker identity, compact HTML evidence
  extraction, and pre-submit validation. Use when auditing manufacturer product
  pages against live sites.
---

# Catalog audit (blind)

Verify live manufacturer product pages without ever seeing Catalog's stored
rows. Never use a `recon-` worker name for an audit.

## Before you start

Rules: [rules.md](../../../_shared/rules.md) (one home: site access, links only, todo list,
logging a gap instead of improvising). Done when: every unit of the request is processed or carries a written reason; outputs named in this skill's Report exist; checks in the procedure passed.

## Procedure

1. Claim an audit item and fetch ONLY the served live sample URLs into compact
   local JSON files (strips scripts, nav, and footer noise):
   ```sh
   uv run python .agents/skills/catalog-audit/scripts/claim_and_fetch.py \
     --worker audit-skills-1 --run-dir runs/audit-session
   ```
   - If `"item": null`, stop and report (include `"held"` count if present).
   - For local/offline URL batches without claiming a Catalog queue item,
     run the 1-command concurrent extractor (0 LLM tokens, learns & caches
     per-domain proxy / JS-render / discovered-API / PDF-table profiles in
     `_shared/domain-profiles.json`):
     ```sh
     uv run python .agents/skills/catalog-audit/scripts/extract_pages.py \
       --urls-file runs/session/blind-inputs.json \
       --run-dir runs/session --fetch-pdf --playwright-fallback
     ```
     Save a local proxy once with `uv run python scripts/replay_sample_100.py proxy-set <proxy>`
     (or export `CATALOG_HTTP_PROXY`) and inspect learned domain playbooks with
     `uv run python scripts/replay_sample_100.py domains`.
2. Read `job_path` for `instructions`, `response_schema`, and `sample` refs,
   then read each compact evidence file under `runs/audit-session/pages/`.
3. For each sample `ref`, record what the live page actually states:
   - `page_kind`: `product`, `family`, `listing`, `category`, `document`,
     `not_found`, `blocked`, or `other`.
   - `part_numbers`: every part number printed on the page (family pages list all).
   - `sku`, `product_name`, `has_image`, `spec_sheet_url`, `specs`, `notes`.
   - Never fetch or inspect stored Catalog product rows.
4. Save JSON to `runs/audit-session/units/audit-<id>-proposal.json`.
5. Validate locally and submit (use `--dry-run --release-on-dry-run` when testing):
   ```sh
   uv run python .agents/skills/catalog-audit/scripts/validate_and_submit.py \
     --job-file runs/audit-session/units/audit-<id>-job.json \
     --proposal-file runs/audit-session/units/audit-<id>-proposal.json \
     --run-dir runs/audit-session --worker audit-skills-1
   ```

## What to check against: the site's discovery

Before checking a manufacturer, read its survey `manufacturers/<slug>/03_survey/output/<host>.json`
(and playbook `manufacturers/<slug>/04_playbook/output/<host>.json` if any). The fields marked
`proven` / `partial` are what the site publishes: those are the checklist. A field the
site publishes but Catalog lacks is a gap; a field marked `not published` is never
flagged. Rows whose product URL is a category/listing page (`family_pages`, e.g. Hubbell
`/c/<id>`) are flagged `family_landing_page`, not checked as products.
Audit stays blind: use the survey only as the field checklist, never the playbook's
values or selectors (the audit must not repeat the extractor's mistakes).
