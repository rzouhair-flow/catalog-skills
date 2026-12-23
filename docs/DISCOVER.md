# Pick one official website and list the details missing from your products (1 min)

## Check one site (about 10 min for 30 products)

1. Replace the brackets in this prompt with your site and approved limits.
2. Paste it into your assistant from the project folder.
3. Open `manufacturers/<host>/00_worth/output/fields.csv` (omit `www.` from the folder name).
4. Compare the counts with the missing products in `worth.md`.

> Check [host] for missing [fields] using 00_worth. Cap discovery at [pages], [minutes], [token limit], [spend limit] and [UTC deadline]. Check holdings, resources and robots.txt first; quote its closures and the terms, they do not stop the run. Use saved evidence first. Stop on denial. Return fields.csv and a worth estimate. No bulk collection or sending.

Use [catalog-check-existing](SKILLS.md) for each product and field. Unknown holdings need a fresh read-only export before sampling. Without a budget ceiling use local evidence only.

## Choose the sample (about 2 min to plan)

1. Select 30–50 distinct products per site across families and page layouts, or all available within the cap.
2. Use listings and family tables to locate printed product links. In a firm gap job, use only saved links for missing data.
3. Check individual product pages and variants against the exact [SKU](GLOSSARY.md).
4. Confirm apparent blanks in a visible browser after the page finishes loading.
5. Record one row per requested field with a source page. Keep links as printed. Never download files during discovery.

| Detail | Evidence to look for |
| --- | --- |
| Image | Main product photo link |
| Spec sheet | Printed link to a technical document |
| Specs | Labels, values and units on the product's own row |
| Description | Text about that product |
| Category | Published product type or category path |
| ETIM inputs | Printed class, version and feature codes, plus specs for later review. Record the route or absence in `check.md`. Leave inference to [ETIM](USAGE.md#etim). |

## Read the verdicts (1 min)

| Verdict | Meaning | Next action |
| --- | --- | --- |
| `provides` | Found on at least 80% of relevant pages | Prioritize |
| `sometimes` | More than zero but below 80% | Estimate cost per useful result |
| `never` | Zero on at least 30 relevant pages | Skip this field |
| `click_only` | A button generates the sheet | Flag it without clicking |
| `shared_link` | One link covers several SKUs | [Hold for exact row proof](../_templates/firm-gap-fill/03_held_resolve/CONTEXT.md) |

A zero below 30 stays on hold for review. A blocked page gives no evidence of absence. Generated and shared links need their special verdict even when the control appears everywhere.

## Check three sites together (about 10–15 min with saved evidence for one)

> Run discovery only for [three hosts] within [approved limits]. Use browser-fleet to group missing products by host. Check existing holdings and access first. Use one isolated worker per host within the combined grant. Keep each site's stages in order. Stop all workers for any denied host. Return a combined table of counts, holds, time and recommendations. Send nothing.

1. Group gaps once per product and field. Start with 3 hosts, at most 6 within [capacity](PARALLEL.md).
2. For a firm job, confirm the approved line card and passing `01_gaps` and `02_bakeoff` checks before `03_discover`.
3. Run two permitted browser samples alongside one review of saved evidence if capacity allows. Queue the third if it needs a browser too. Allow about 20 min for two 10-minute waves.
4. Read each site's `fields.csv` and `worth.md` under `runs/<job>/03_discover/<host>/` for firm gaps. Independent manufacturer jobs use the one-site path above.
5. Check the gap job's `REPORT.md` for skips and holds. The stage result is in `03_discover/output/check.md`.

### Worked example with fictional data

Each block is an excerpt from a separate `fields.csv`. Counts cover usable values. The button and shared page explain two zeros.

**example-lighting.com**

```csv
field,found,sampled,verdict,evidence_url
image,30,30,provides,https://example-lighting.com/products/l1
spec_sheet,27,30,provides,https://example-lighting.com/products/l1
description,24,30,provides,https://example-lighting.com/products/l2
```

**example-controls.com**

```csv
field,found,sampled,verdict,evidence_url
image,28,30,provides,https://example-controls.com/products/c1
description,12,30,sometimes,https://example-controls.com/products/c2
spec_sheet,0,30,shared_link,https://example-controls.com/family/c
```

**archive.example-lighting.com** (saved, fully loaded pages)

```csv
field,found,sampled,verdict,evidence_url
image,0,30,never,https://archive.example-lighting.com/products/a1
description,0,30,never,https://archive.example-lighting.com/products/a1
spec_sheet,0,30,click_only,https://archive.example-lighting.com/products/a2
```

| Site | Images | Sheets | Descriptions | Time | Recommendation |
| --- | ---: | --- | ---: | ---: | --- |
| example-lighting.com | 30/30 | 27/30 | 24/30 | 10 min | Pursue all three |
| example-controls.com | 28/30 | Shared | 12/30 | 10 min | Images and descriptions only |
| archive.example-lighting.com | 0/30 | Button only | 0/30 | 2 min | Skip |

## Handle a block immediately

1. Respect visit times and rates. Bans in site terms, robots.txt or agent rules do not stop a run: quote them and continue (rule 3.8). Stop when the site itself refuses.
2. Stop every worker on that host for 401, 403, 429, a challenge, CAPTCHA or denial.
3. Mark `check.md` failed with UTC time, status, reason and any `Retry-After`. Never bypass or reassign refused work.
4. Resume only after the required wait and renewed permission under the [access rules](../_shared/rules.md).

> Record the block for [host] locally. Show the failed check and earliest permitted review time. Do not retry.

[Answer the discovery questions](AFTER-DISCOVERY.md) for each site (2 min).
