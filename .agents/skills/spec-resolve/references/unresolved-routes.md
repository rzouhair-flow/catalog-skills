# Spec resolve: when rows will not resolve

Diagnose from `summary.json`, then take the one route per symptom. Rules: [rules.md](../../../../_shared/rules.md) (blocked-site ladder 3.2, never-list 3.5).

## When rows will not resolve: diagnose, then take the route

Read `summary.json` (`refused`, `unresolved_reasons`) and look at 3 sample rows of the
manufacturer before changing anything. Each symptom has one route; take it, re-run, and
stop when a re-run moves nothing.

| Symptom in the summary or sample | Cause | Route |
|---|---|---|
| `refused: 403/401`, or pages titled "Access Denied" / "Just a moment" | host refuses plain HTTP | re-run with `--browser-fallback` (MCP browser in a harness, Python Playwright elsewhere). Pages only; robots and delay still apply |
| `browser_refused` after the fallback, or every page after the first fails | active bot screen | **stop and ask the user.** Never rotate proxies, solve challenges, or call the site's internal APIs directly to get round it |
| `refused: robots` | the site forbids crawlers on that path | the engine skips it. Open the page or document once with Playwright MCP and quote the closure (rule 3.8). A real refusal still stops the host |
| SKU is not printed on its own product page (photo name like `PH39331`, page id, `CAT-...`, a series name) | row is a **family**, not an orderable part | `uv run python -m catalog_skills.family_explode --input queue.csv --out parts.csv` (reads cached pages: spec tables, HTML parts tables, child product links). `with_parts: 0` on pages that list parts in a browser means the list is built by JavaScript: add `--render`. Resolve the parts, not the family; build the parent/child with `parent_child` ([families.md](../../catalog-verify/references/families.md)). Flag the family row as a Catalog issue |
| product page found, `pdfs_seen: 0`, page is JS-rendered | documents load by JavaScript | `--browser-fallback`; if links still come from an API, save it once as `identity_api` (decision packet `source_discovery`) |
| a found PDF has no text layer (scanned drawing) | image-only pages | automatic, best reader first: **1** Mistral OCR when `MISTRAL_API_KEY` is in env (paid, ~$1-4 per 1,000 pages: say the page count before a large run); **2** a less capable vision model (Haiku) reads the page images the resolver queues ([scanned-pages.md](scanned-pages.md)); **3** `tesseract`, last resort, used only until a transcript exists. Hits are flagged `ocr_text_check_visually` |
| the document prints the code with a maker-specific prefix (TE: `0-338095-4` for `338095-4`) | identity spelling | save `key_prefixes: ["0-"]` under the manufacturer in `spec_rules.json` (with a note why) |
| fake rows (`P001 Product 1`, `example.com`) | placeholder data | leave unresolved as `placeholder`; flag as a Catalog issue |
| manufacturer not on the rep's line card | out of scope | do not resolve for the rep; stage separately if asked |

Check the SKU first, before any of this: `grep` it in the cached product page. A SKU
that appears only in an image name or URL is a family id, and no spec sheet will print it.

Other routes to a product's data and documents (structured data, rendered pages, public
document APIs, catalogs, document hosts, sitemaps, data feeds):
[source-routes.md](../../catalog-verify/references/source-routes.md).
