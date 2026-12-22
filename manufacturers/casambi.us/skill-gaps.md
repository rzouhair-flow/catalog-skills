# casambi.us skill gaps (lighting 2026-12-13)

1. 05 check batch ran before capture.js read `p.hero__product-code`: 4 of its 12 rows have no stated model (sku empty, not composed from slug).
   Fix here: field added to capture.js for the remaining 47. Pack fix: survey the model-code element before the 05 batch.
2. Under-60 list was first offered for splits; the coordinator kept it on one browser (brief exception). No pack change.
3. 09_etim `etim_local`: `Wireless 2-Button Occupancy Sensor Switch` in `line-voltage-keypads` propagated `EC000133` via `group` to wall switches/keypads, and `sensors` propagated `EC000133` to photodiode light sensors (1/5 `group`, 3/5 `EC000133` OK; `09_etim/output/spot-check.md`). Pack fix: require ≥2 rule hits before propagating `EC000133` across `keypads` categories.
