# Playbook: learned steps that replay without a model

Reference for stages 04-06 of the manufacturer workspace ([04_playbook](../../../../_templates/manufacturer/04_playbook/CONTEXT.md)). Rules: [rules.md](../../../../_shared/rules.md).

## Playbook: learned steps that replay without a model

The recipe says where each field is; the playbook says HOW to get it, as steps a browser
runs: `click` a tab, `wait`, `read` a selector (`within` a section, `label`, `pairs`),
`jsonld`, `scroll`, `goto` a link read earlier. Per page variant (single part, family,
configurator). Every field also carries `instructions`: plain text for the visible-browser
agent when the steps fail. `missing_instructions` must be empty.

```sh
uv run python -m catalog_skills.site_playbook check \
  --playbook manufacturers/<slug>/04_playbook/output/<host>.json --urls unseen.txt --limit 12 \
  --html-only --out manufacturers/<slug>/05_check_12/output/<host>.json
```
`--html-only` is required (rules 2.2). Without it the engine uses its own browser and the
code below downloads catalog PDFs; with it, the spec-sheet ladder, `family_pass` and
`--codes` are skipped (logged gaps; open decision D3).
Writes the replay, `.agent-tasks.jsonl` (each failed page+field with instructions, steps
tried and where they broke: the browser agent's queue) and `.families.csv` (parent ->
child rows for `parent_child`). After the steps, code runs:
- spec-sheet ladder: own sheet > family sheet > a catalog printing the code on a row
  (URL + page + the printed row, cited `url#page=N`) > the product page, flagged
  `product_page_as_spec_sheet`
- families: listed / pdf_listed / configurable, and part -> parent from the Series row

### Step vocabulary

| `do` | keys | `--html-only` |
|---|---|---|
| `read` | `css`; `attr` (`text` default, `href`/`src` absolute, any other attribute e.g. `alt`, `data-info`); `all` (every match, else first); `text` (regex the element's text must match); `label` (regex: the element's text, its row text, or the cell before it must match; html-only checks the nearest `tr`/`li`/`div` ancestor's text); `extract` (regex, keeps group 1); `json_select` (`groups`, `label_key`, `label`, `values`: pick from a JSON attribute) | yes |
| `read` + `within` | regex of a heading (`h1`-`h5`, button, tab, summary, legend): read only inside its section | no: needs browser DOM |
| `read` + `pairs` | `[label_css, value_css]` under each `css` match -> `[label, value]`; `pick` takes one side | no: needs browser DOM |
| `jsonld` | `type` (`Product\|ProductModel`), dotted `key` (`itemListElement.name`), `all` | no |
| `click` | `css` and/or `text` regex; never consent/login/cart/quote; `after` ms | no |
| `wait` | `css`, `timeout` ms (8000) | no |
| `scroll` | - (to the bottom, lazy sections) | no |
| `goto` | `from_field`: follow a URL a previous field read | yes |

Any step can be `optional: true` (a failure does not stop the field). In `--html-only` a
step marked "no" fails with `requires browser DOM`: there, write the field as plain `read`
steps (CSS can reach a section without `within`, e.g. `.resources.cut-sheets a.download`).
Variant `match`: `url` regex and/or `css` + `text`. Source: `site_playbook.py` (STEP_JS),
`site_playbook_html.py` (`evaluate_step`).

Learn loop: explore products across categories in the visible browser, write steps +
instructions, replay on 12 unseen products from different categories/brands, fix what
the trace shows, repeat until every field is proven or its agent tasks end in
"not published". Worked examples: `manufacturers/hubbell.com/04_playbook/output/www.hubbell.com.json` (JS app, configurable + pdf_listed families), `manufacturers/nvent.com/04_playbook/output/www.nvent.com.json` (server HTML, listed families in `spec-table` JSON).
