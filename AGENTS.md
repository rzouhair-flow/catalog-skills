# Start with [setup](setup/START-HERE.md)

For every product run, including custom ETIM workers, enforce [required product fields](_shared/rules.md#required-product-fields) before scaling. Deliver the per-host field-report.md checklist during discovery. Repair open checks automatically under rule 5.2. Continue independent work while dependent steps await verified inputs.

**Mandatory live checklist for every agent and worker.** Follow [rule 5.7](_shared/rules.md#5-how-work-is-done). Open and read the saved checklist on start and resume. Work from the next eligible item. Verify and tick each step or substep immediately, then check progress before moving on. Report verified counts, blockers and next ID from disk at every update.

1. Read [replies](_shared/replies.md) and [rules](_shared/rules.md).
2. Run `python3 _tools/share.py status` from the project root.
3. Follow one route below. Load only its contract and named inputs, and save tokens by [rule 5.10](_shared/rules.md#5-how-work-is-done): one host row, not the whole site list; file summaries, not contents.
4. **Repair failed checks, then resume** ([rule 5.2](_shared/rules.md#5-how-work-is-done)). Follow the discovery map in order and invent a new source only after every mapped source failed ([rule 2.8](_shared/rules.md#2-links-only-files-opened-only-for-discovery-reading-or-proof)). After discovery test the site's reading models and use the winner ([rule 4.6](_shared/rules.md#4-spend-and-services)). Log gaps in `skill-gaps.md`.
5. Never send automatically. Require separate approval for writes, fill blanks only, then update the [log](deliverables/INGEST-LOG.md) and category card.

| Request | Route | Stop at |
|---|---|---|
| Setup, install, dependencies, "what do I need" | [Install with agent](docs/INSTALL-WITH-AGENT.md), [requirements](docs/REQUIREMENTS.md) | `sh setup/doctor.sh` clean for the role; ask before each install |
| A job in plain words ("products missing X from the database, scrape their sites", "fill rep firm X's gaps") | [Ask guide](docs/ASK.md) to map it, then the matching route below | Confirm source, scope, fields, limit, stop point |
| Resume | [Status](_shared/skills/catalog-status/SKILL.md) | First unfinished stage |
| Before scraping | [Check holdings](_shared/skills/catalog-check-existing/SKILL.md) | Unresolved rows |
| Manufacturer | [Worth](_templates/manufacturer/00_worth/CONTEXT.md) then [stages](_templates/manufacturer/CONTEXT.md) | Each check, budget before bulk |
| Firm | [Firm template](_shared/firms/example-firm.md) and firm's approved line card | Confirmed makers |
| Fill gaps | [Gap run](_templates/firm-gap-fill/CONTEXT.md), [method per host](_templates/firm-gap-fill/03_method_pick/CONTEXT.md) | 06 package |
| Coverage | [Dashboard](_templates/coverage-dashboard/CONTEXT.md) | 03 publish check |
| Pilot | [Scrape](.agents/skills/catalog-scrape/SKILL.md) | Pilot summary |
| Scrape after discovery | [Stages](_templates/manufacturer/CONTEXT.md) from the saved `00_worth/output/`, one fresh session per batch, no agent during 06-08 | One report per batch |
| Multiple hosts | [Fleet](.agents/skills/browser-fleet/SKILL.md) | Per-host checks |
| Spec sheets | [Resolve](.agents/skills/spec-resolve/SKILL.md) | Verified + unresolved = input |
| Check rows or family codes | [Verify](.agents/skills/catalog-verify/SKILL.md) or [families](.agents/skills/catalog-verify/references/families.md) | Findings or plan |
| ETIM classes and features | [ETIM run](_templates/etim-run/CONTEXT.md) or [manufacturer after 06](_templates/manufacturer/09_etim/CONTEXT.md) | Reviewed package |
| ETIM queues | [Classify](.agents/skills/etim-classify/SKILL.md), [mapping](.agents/skills/etim-mapping/SKILL.md), [sheets](.agents/skills/etim-sheets/SKILL.md) | Validated proposal |
| Catalog API jobs | [Recon](.agents/skills/catalog-recon/SKILL.md), [independent audit](.agents/skills/catalog-audit/SKILL.md), [gather](.agents/skills/catalog-gather/SKILL.md) | Local review before writes |
| Final files | [Deliverables](deliverables/AGENTS.md) | Category card |
| Share | [Pack](_shared/skills/catalog-share-pack/SKILL.md) | Local ZIP |
| Prepare send | [Ingest](_shared/skills/catalog-ingest-pack/SKILL.md) | Offline dry run |

Resume existing manufacturer folders with `uv run python _tools/gate.py --status manufacturers/<slug>`.
For a new maker copy `_templates/manufacturer` to `manufacturers/<slug>`.
Isolate each host’s browser state and evidence. Start all eligible hosts concurrently.
Explicit user settings override repository defaults. Otherwise size work to the eligible queue. Keep dependent checks in order.
