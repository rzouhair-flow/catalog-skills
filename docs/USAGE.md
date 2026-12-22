# Pick a task and copy its prompt into your assistant (1 min)

Open the project folder in your assistant first. Replace words in brackets with your details. For a first visit, use [setup](../setup/START-HERE.md). See the [glossary](GLOSSARY.md) for unfamiliar terms. All six examples use fictional data.

[Discover sites](DISCOVER.md) · [Choose fields and limits](AFTER-DISCOVERY.md) · [Size parallel work](PARALLEL.md) · [Pick a skill](SKILLS.md)

Not sure which task? Describe the job in your own words: [what to ask](ASK.md).

## Status

Find the first unfinished step in about 1 minute.

1. Ask “Run catalog-status for [job]. Read local files only.”
2. Look for the first missing or failed check.
3. Read that step’s `check.md` if present.

[See a stopped job](examples/status.md)

## Worth it

Decide whether a site publishes what you need. Allow about 10 minutes for 30 pages.

1. Ask “Is [manufacturer website] worth checking for [missing fields]? Check saved data and permission first. Sample only.”
2. Set limits for pages, time, money and assistant use.
3. Compare the counts in `00_worth/output/fields.csv` with your needs.
4. Read the cost estimate in `worth.md` beside it.
5. Choose the fields to pursue or skip the site.

[See a sample decision](examples/worth.md)

## Fill gaps

Allow 5 minutes to set limits. The sample estimate gives the remaining time.

1. Ask “Fill only [firm]’s missing [fields] from its saved product links. Stop before sending.”
2. Provide the firm’s current list of manufacturers and divisions.
3. Set page, budget, deadline and browser limits.
4. Read the audit in the job’s `05_audit` folder under `runs/`.
5. Check the dated files in `deliverables/gap-fill/` after step `06_package`.

[See two product rows](examples/fill-gaps.md)

## ETIM

ETIM assigns standard codes to product types and features. Allow 5 minutes to start.

1. Ask “Run ETIM for [makers] using [dated product file]. Stop at the offline package.”
2. Set a budget for testing assistants against known answers.
3. Check that two independent assistants agree on each proposed value.
4. Review the sample in `04_review/output/audit.csv` for each maker. Check 20 products per 5,000, or all if fewer than 20 remain.
5. Read `05_package/output/manifest.md` for approved and excluded counts.

[See a class and a feature](examples/etim.md)

## Data packs

A pack is a ZIP file of results. Allow 2 minutes for a small pack from a trusted source.

1. Extract the ZIP into a new empty folder outside this project.
2. Open Terminal in the folder containing `SHA256SUMS`.
3. On Mac run `shasum -a 256 -c SHA256SUMS`. On Linux use `sha256sum -c SHA256SUMS` instead.
4. Stop if any file fails or is missing. Request a fresh copy.
5. Open `deliverables/SUMMARY.md` inside the extracted pack to find what is ready.

[See an opened pack](examples/open-pack.md)

## Prepare a send

Allow 2 minutes for a small dry run. This checks files offline.

1. Get approval for the exact batch list.
2. Ask “Run catalog-ingest-pack on [approved folder]. Dry run only. Do not send.”
3. Compare the item and batch counts with the approved list.
4. Keep the local ZIP in `runs/` for review.

A real transfer needs separate approval and a fresh check that every destination field is still empty.

[See a dry run](examples/dry-run.md)
