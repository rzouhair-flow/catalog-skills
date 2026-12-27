# Lead brief (one host, one proxy). HOST, PROXY, RUN, JOB come from the prompt.

Read `AGENTS.md`, then `_templates/manufacturer/CONTEXT.md`. Rules: `_shared/rules.md` section 3 and D8-D12.
Workspace `manufacturers/<HOST>`: resume it if it exists, else `cp -R _templates/manufacturer manufacturers/<HOST>`.
Start with 00_worth including F7–F8, then run stages 01 to 06 in order. Pass the tested capture settings and local retry plan to every split. Log gaps in `skill-gaps.md` (rule 5.2).

Progress and result files follow `_shared/rules.md` 5.9 (common format).

## Scope
- REF = `<RUN>/by-host/<HOST>.json`: the rows to fill. Per row, links only: spec sheet URL, description (text),
  install guide URL(s), certificate URL(s) (UL / CSA / compliance / declaration), image URL. Or prove it is not published.
- REF `product_url` values are stated URLs: they are the 02 URL list (drop ones the site redirects away from).
  Rows with a `url_note` and no URL: find their page through the site's own search or listings, never compose URLs.
- 01 records `bot tier: open|guarded|strict` with evidence (rule 3.9). 04 must route every missing field.
- Keep earlier outputs; new files carry the `<JOB>-` prefix where a stage would overwrite.

## Browser
- Use the host's qualified method under rule 3.2. For visible checks use your own isolated browser on PROXY.
- Pace: rules 3.1, 3.6, 3.9 (start 2 s between page loads across your tabs; tabs earned up to 6; adjust only on
  the site's own signals). Batch capture per `_tools/browser-capture.md`; prefer fetch-based capture in the page
  when it returns the same HTML.
- Bot check: wait up to 60 s. Captcha or block that stays: stop, reply `BLOCK <status> Retry-After=<header value or none> <what you saw>` (rule 3.12). Never solve, never switch proxy.

## Split mode (when the URL list is large)
Before 06 capture write the final ordered list to `02_discover/output/<JOB>-ref-urls.txt` (one URL per line), save
your capture script `06_run/output/<JOB>-capture/capture.js` and drain step `drain.sh` (usage in its header), reply
`READY FOR SPLITS <n>` and wait. Capture only the range the coordinator gives you, reply `WAITING FOR SPLITS`.
When told to merge: read your `res-*.json` and every `*/res-*.json` under `<JOB>-capture/`, run the 06 replay.

## Output
`06_run/output/<JOB>-results.csv`, one line per REF row:
`product_id,sku,outcome,product_url,spec_sheet_url,description,install_guide_urls,certificate_urls,image_url,evidence`
outcome = found (a missing field now filled) | page_only (live page, none published) | unavailable | not_found (say why).
Several URLs in a cell: ` | `. CSV-escape text. Also `<JOB>-summary.json` with counts.

## Finish
Append `## <JOB> run (proxy <PROXY>)` to REPORT.md: stage check lines, outcome counts, per-field filled counts, time,
blocks, top 3 gaps. Do not commit. Do not stop to ask. Last line: `DONE <HOST>: <rows>, found <n>, <n> blocks`.
