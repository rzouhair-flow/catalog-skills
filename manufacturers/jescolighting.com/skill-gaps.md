# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 09_etim | `catalog_skills.etim_local` | Family landing pages (`category="family: ..."`) are not classified as products | `rule` matched `family:` landing pages into `EC001744` (2/5 wrong) and `EC001743` (2/5 wrong, plus recessed `LINSL-D` via `group`) | `manufacturers/jescolighting.com/09_etim/output/spot-check.md` | Skip rows with `category` starting with `family:` or `page` in `etim_local` (or filter non-product family pages in `06_run`) |
| G2 | 03_survey | `catalog_skills.site_survey` | Detect GoodLayers Spec Overview key/value blocks (`div.gdlr-core-port-info` with `span.gdlr-core-port-info-key` / `-value`) and `h4.gdlr-core-title-item-title` SKU heading | Reported `specs: 0/40`, `sku: 1/40`, `name: 3/40` because GoodLayers uses `div`/`span` pairs and `h4` instead of `<table>`/`<dl>`/`<h1>` | `https://www.jescolighting.com/portfolio/l516l/` | Add GoodLayers `.gdlr-core-port-info` key/value and `h4.gdlr-core-title-item-title` probes to `site_survey`; fixed here in `04_playbook/output/www.jescolighting.com.json` |
| G3 | 04_playbook | `catalog_skills.site_playbook check --html-only` | Trailing `optional: true` read step that finds no match should preserve the previous step's value (fallback chain) | Trailing `optional: true` step returning no match overwrote the earlier step's value with `[]` (`description: 0/23`); also `text` filter tested element text instead of `attr="content"` on `<meta>` | `https://www.jescolighting.com/portfolio/l516l/` | Keep prior non-empty value when an `optional: true` read step fails, and apply `text` filter to the selected `attr` value; fixed here using a single comma-separated CSS `read` step per variant |
| G4 | 05_check_12 | `catalog_skills.site_playbook check --html-only` | Inline-spec multi-component pages without `/specsheets/` PDFs (`halogen-xenon-bi-pin-lamps`) should extract description and specs | Fell into `family_or_category` on Round 1 (`description: 0`, `specs: 0`) | `https://www.jescolighting.com/portfolio/halogen-xenon-bi-pin-lamps/` | Fixed here in Round 2 by adding the `multi_component_specs` variant in `04_playbook/output/www.jescolighting.com.json` |

## lighting 2026-12-13 (lead p5)
- browser_run_code_unsafe cannot read files (no require/fs): to re-test a fixed parser on saved HTML without reloading pages,
  inline the saved HTML into a throwaway script under .playwright-mcp/ (deleted after). Proposal: a `drain.sh retest` step.
- Product pages carry related-accessory spec sheets in later icon lists: docs taken only from the first icon list after the sku heading.
