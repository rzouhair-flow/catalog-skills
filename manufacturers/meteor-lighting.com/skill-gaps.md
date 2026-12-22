# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 03_survey / 04 | site_survey survey, site_playbook check --html-only | download links of every Downloads tab readable at rung 1 | Meteor (Nuxt) renders only the open tab ("Product Specification"); Installation Guide / Photometric Files / REVIT Files are JS tabs (file id + fileName in __NUXT_DATA__, URL built client-side: composing forbidden) | https://www.meteor-lighting.com/product/rev-6 | fixed here: browser capture clicks each Downloads tab and copies its links into an appended #captured-downloads > #captured-<tab> block before saving HTML; playbook reads those ids. Pack: a `click_tabs` option in browser-capture.md / import (G6 stopgap) so captured HTML carries every tab |
| G2 | 04_playbook | 04 Check (12 unseen) | 12 unseen after survey sample 30 + re-check 20 | site has 43 products: sample 30 + 13 re-check left 0 unseen | - | fixed here: survey re-run cache-only at --sample 25, re-check left to 05 (rung-2 clause). Pack: scale sample/re-check when products < 62 |
| G3 | 03_survey | site_survey survey | parts-table children | 13/30 "children" hits are the Related Products strip | https://www.meteor-lighting.com/product/rev-flex-4 | recipe children = not published. Pack: exclude "Related Products" sections from child_links |
| G4 | 04/06 | site_playbook check --html-only | all spec tabs | specs read only the open Electrical tab (2-4 rows); Physical/Photometric/Mounting/... are JS tabs (text in __NUXT_DATA__ specifications) | https://www.meteor-lighting.com/product/rev-6 | left partial. Pack: read embedded-state specs in html-only (survey already finds them 30/30) |
