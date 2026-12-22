# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|
| G1 | 06 | lighting drain.sh build (skip captured) | `i` = line number in lighting-ref-urls.txt | build drops captured URLs, so `i` (FROM + index) shifted after a skipped line; 272 lead records carried wrong line numbers and the coordinator's remain list was wrong | res-001.json line 30+ | fixed here: drain rewrites `i` from `ref`; pack: capture.js should carry the line number per URL, not FROM + index |
| G2 | 06 | lighting capture.js kind() | spec sheet titled "Spec for ... External Anchor Bolts" = spec | matched the install rule (anchor bolt) | /Product/borough-10-cast-pole-external-anchor-bolts | fixed here: the site's fileType (3 spec, 4 ordering) decides before title words; pack: classify on the document type field first |
| G3 | 06 | split hand-off | each line loaded once | 30 lines (600-629) loaded twice: split-5 batch 002 already ran 530-629 when the lead was given 600-749 | split-5/notes.md | merge keeps one line per URL key; pack: the coordinator reads split progress/batch files before re-assigning a range |
