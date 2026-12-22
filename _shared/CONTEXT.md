# _shared: the factory

Stable reference every run reads from and learns into. Tracked in git. Nothing run-specific
lives here: each manufacturer's work, recipe and playbook live in `manufacturers/<slug>/` (tracked), page caches, browser profiles and
`proxy.json` to `runs/_cache/` (ignored).

| File | What | Read by | Written by |
|---|---|---|---|
| [rules.md](rules.md) | every rule, once; open decisions | every stage and skill | the user (rules change here only) |
| [lessons/](lessons/CONTEXT.md) | mistakes + prevention, by topic | the stage that names the topic | anyone, after a correction |
| [known-sites.md](known-sites.md) | per-host ladder rung and known failures | 01_scope, 02_discover | each run, one row per host |
| [neon.md](neon.md) | read-only export guide | 01_scope | - |
| `domain-profiles.json` | per-domain proxy / JS / API / block memory | engine | engine (`DomainMemory`) |
| `spec_rules.json` | resolver rules answered once (identity APIs, prefixes, holds) | `spec_resolve` | decision packets |
| `etim-taxonomy.json` | official ETIM classes, synced read-only | ETIM skills | `etim_taxonomy` sync |

Playbook examples by site shape (in `manufacturers/<slug>/04_playbook/output/`): Hubbell = JS app, nVent = family tables, TE = JSON-LD,
Artika = Shopify variants, PECO = legacy ERP, LumenTruss = Vue app, Cree = Gatsby HTML tabs,
Lumenpulse = embedded JSON.
