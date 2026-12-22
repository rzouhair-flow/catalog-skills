# Skill gaps: landscapeforms.com

| Issue | Fix here | Proposed for pack |
|---|---|---|
| 9 lighting sub-listings are JS-built (0 product links in fetched HTML) | category taken from each product page's category link | capture.js pattern: read category from the product page when listings are client-rendered |
| No engine survey/playbook for a server-rendered Craft site with document links behind `actions/download/helper?url=` | capture.js decodes the `url` param twice to get the real file URL | add a `craft-download-helper` link resolver to the playbook steps |
| No SKU or model numbers on pages (only in CAD/SKP finder xls) | sku blank, models.csv not written | optional xls finder parser if models are needed |
| 09_etim `etim_local`: non-illuminated `furniture/bollards` matched `EC000301` (2/5 `rule` and 2/5 `EC000301` wrong) and `group` propagated `EC001744` across `lighting/pole-mounted` and `lighting/catenary-lighting` (0/5 `group`, 3/5 `EC001744` wrong; `09_etim/output/spot-check.md`) | marked `rule,group,EC001744,EC000301` untrusted | require lighting/LED context on `EC000301` bollard rules and map `pole-mounted`/`area light` to `EC000062` instead of `EC001744` |
