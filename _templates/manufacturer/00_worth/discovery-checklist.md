# Discovery checklist (mandatory, no questions to the user)

Copy to `output/discovery-checklist.md` and finish every line. `gate.py` keeps 01 closed until all pass.

- Done: `- [x] A1 ... => file.csv: what it shows`. Name at least one file that exists in `output/`.
- Does not apply: `- [n/a] A1 ... => reason`. "Not checked" and "no time" are not reasons.
- Never delete or renumber a line. Decide with the defaults below, record the choice, keep going.

## Defaults instead of questions

| Situation | Do this |
|---|---|
| Fields not named | All fields in sections C to E |
| No budget given | 10% of unique product URLs rounded up, capped at 200. Spec sheets linked by sampled pages, header checks for other files, 0 paid spend, today |
| Capacity refuses a browser | Use plain HTTP. If the site needs a browser, `fail: capacity`, next host |
| robots.txt or agent rules close the pages | Never a stop (rule 3.8). Quote as `robots_flag` or `agent_rules_flag`, open products and documents only |
| Terms ban bots, scraping, commercial use, copying or linking | Never a stop (rule 3.8). Quote the clause in `worth.md` as `terms_flag`, collect facts and links only, flag it before any send |
| The site refuses its first pages | Apply rule 3.3. Record the affected scope and evidence. Continue independent permitted work |
| 401, 403, 429, challenge or CAPTCHA later in the run | Apply rule 3.3 to the affected scope and record blocked resources |
| Database write, upload, send or paid service | Never in discovery. Needs separate approval |

## A. Before the first request
- [ ] A1 Existing holdings checked: both catalog workspaces and the latest coverage export
- [ ] A2 Official host confirmed from the publisher's own page
- [ ] A3 Sitemap hints checked, independent of robots directives
- [ ] A4 Site terms read, limiting clauses quoted
- [ ] A5 Disk and capacity recorded
- [ ] A6 worth-questions.md and pre-run.md filled from the request or the defaults

## B. Find every product
- [ ] B1 Every child sitemap opened and counted
- [ ] B2 Menus, category pages, all-products page and product finder compared with the sitemaps
- [ ] B3 Products separated from projects, news and landing pages, counts for each
- [ ] B4 Discontinued products listed separately
- [ ] B5 products.txt reconciled with filtered sitemap counts and sample.txt checked across families and page types, gaps listed

## Product field checklist

For every item inspect page tabs, structured data and PDFs. Extract all published values and links. Record both sources, counts, examples, URLs and missing reasons in output/field-report.md. Tick only after verification and append => field-report.md.

- [ ] P1 Manufacturer SKU or ordering code (`sku`)
- [ ] P2 Product name (`name`)
- [ ] P3 Short and full descriptions (`description`)
- [ ] P4 Search for optional primary and gallery image URLs (`image`)
- [ ] P5 Technical datasheet URLs (`spec_sheet`)
- [ ] P6 Technical specifications with labels, values and units (`specs`)
- [ ] P7 Manufacturer and brand (`manufacturer`)
- [ ] P8 GTIN, EAN or UPC (`gtin`)
- [ ] P9 Category and breadcrumb path (`category`)
- [ ] P10 Product family and series (`series`)
- [ ] P11 Variant codes, options and exclusions (`variants`)
- [ ] P12 Dimensions and net weight with units (`dimensions`)
- [ ] P13 Materials, finish and colour (`material`)
- [ ] P14 Published ETIM class codes and releases (`etim_class`)
- [ ] P15 Published ETIM feature IDs, values and units (`etim_features`)
- [ ] P16 Other classifications including ECLASS and UNSPSC (`classifications`)
- [ ] P17 Certifications, compliance and declarations (`certifications`)
- [ ] P18 Manuals, installation guides, drawings, CAD, BIM and IES links (`documents`)
- [ ] P19 Order units, minimum quantity and packaging (`ordering`)
- [ ] P20 Availability, discontinuation and replacement SKU (`lifecycle`)

## C. Read the pages
- [ ] C0 Map all required product fields (see _shared/rules.md) in fields.csv and source-map.csv, including unavailable fields
- [ ] C1 Name, description and image counted, values read and not just present
- [ ] C2 SKU, model or order code searched in text, tables and embedded JSON, and proven to belong to this product (not a menu, featured or related product repeated on many pages)
- [ ] C3 Specs counted per field (size, weight, power, voltage, output, ratings)
- [ ] C4 Variants and options found on the page (tables, selectors, configurator data in page JSON)
- [ ] C5 ETIM class and features searched
- [ ] C6 Hidden content opened (tabs, accordions, script-built sections)

## D. Find every document
- [ ] D1 Document links read from every sampled product page, bare ids and cross-references in page JSON resolved, products with no spec sheet explained
- [ ] D2 Family, support, download and resource pages swept for more documents
- [ ] D3 Every type counted: spec, install, wiring, IES, BIM/CAD, certificate, warranty, brochure
- [ ] D4 Each document mapped to its products, shared and unassigned files flagged
- [ ] D5 Every link's status checked, dead links listed
- [ ] D6 Login-only and click-generated documents flagged, not opened

## E. Read the spec sheets (rules 2.5)
- [ ] E1 Spec sheets linked by sampled pages opened, with family coverage recorded
- [ ] E2 SKU, catalog number and sample order code extracted per sheet
- [ ] E3 Configuration matrix recorded: base code, options, exclusions, no generated SKUs
- [ ] E4 Specs and certifications found only in the PDF listed, including logos, which text extraction misses
- [ ] E5 Sheets with no text layer read with OCR (`pdftoppm -r 200` then `tesseract`), broken columns viewed as images, OCR part numbers checked by eye
- [ ] E6 3 sheets or all if fewer compared by eye with the extracted values
- [ ] E7 Text, hash, URL and date kept, PDF files deleted

## F. Choose the method
- [ ] F1 Plain HTTP tested and compared with the browser on the same pages
- [ ] F2 Embedded JSON and structured data tested
- [ ] F3 Published feed or open API noted, login-only ones not used
- [ ] F4 Every method has a result and the reason it worked, failed or was not tested, an inaccessible site has every way in tested (rules 3.7)
- [ ] F5 First qualified method that returns every mandatory field named, with time per page
- [ ] F6 Model test (rule 4.6): 10 products read by each model and effort from the same saved text, `model-bench.md` names the cheapest setting that passes
- [ ] F7 Record the host's Obscura original HTML comparison or justified skip in worth.md, including field agreement, performance, selected settings and fallback (rule 3.2)
- [ ] F8 Record the temporary outage signature or absence of one, retry policy and offline worker isolation test in worth.md before parallel capture (rule 3.3)

- [ ] F9 Test in order on the same products and save each outcome in routes.json and explain in worth.md — direct HTTP, fixed proxy HTTP if enabled by questionnaire, Obscura, visible Playwright MCP. Include route eligibility and any access holds.
- [ ] F10 Prove the requested concurrency or the highest clean width per rule 3.7 in capacity.json with per-worker trial evidence and record measured overlap, failures and timing in worth.md.
- [ ] F11 Before visible MCP, verify clean and warm same-host Obscura loads in obscura.json and routes.json. Check native user agent, platform, locale, viewport, first-party cookie counts, hydration and missing fields. Never save cookie values. Block on absent proof.

- [ ] F12 Run Obscura with Chrome 143 first. After a successful clean load, overlap the warm load with the isolated CatalogSkills control on the same sampled product. Compare clean and warm HTTP status, timing, cookies and missing mandatory fields in obscura.json and routes.json before visible MCP. No exemptions. Apply rule 3.3 to failed resources.

## G. Report
- [ ] G1 fields.csv has a page row and a pdf row for every field
- [ ] G2 worth.md lists documents, page data, PDF data, methods, blocks and what was not checked
- [ ] G3 Every "missing" field was searched on the page and in the PDF
- [ ] G4 Recommendation written: pursue, pursue named fields only, or skip
- [ ] G5 source-map.csv written (rules 2.7): every field found, every source that has it, best first
- [ ] G6 Host row in known-sites.md added or updated, linking the source map (name source-map.csv as proof)
