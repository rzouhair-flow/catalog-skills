# Report: <slug>

Filled from the stage outputs only; every number names the file it came from.

| Stage | check.md |
|---|---|
| 01-08 | paste `uv run python _tools/gate.py --status <M>` |

- **Hosts and brands:** from `01_scope/output/scope.md`.
- **Playbook check:** k/12 per field from `05_check_12/output/report.json`; value check from `values.md`.
- **Products found vs baseline:** replayed pages and matched variants from `06_run/output/`; baseline rows in `01_scope/output/rows.csv`.
- **Field coverage:** per field from `06_run/output/c###.json` reports.
- **Documents:** `07_links/output/summary.json` `documents_by_type`.
- **Findings:** `08_verify/output/quality.json`; untrusted rules from `spot-check.md`.
- **Blockers and gaps:** failed checks and [skill-gaps.md](skill-gaps.md) rows.
- **Next step:** one line.

There is no engine command yet that flattens the replay JSON into `products.csv` /
`documents.csv` / `families.csv`: hand over the chunk
JSONs, `.families.csv` and `.agent-tasks.jsonl` files instead of writing a converter.

## lighting run (fixed proxy)
- Stages 01-06 pass (gate.py --status). Time about 10 min. Blocks 0 (Cloudflare only on plain HTTP; browser clean).
- Products by category (8 live lines): Linear 2 (Acculine, BeamLine), Linear curved 1 (lasso), Linear wet location 1 (Acculine WL),
  Linear downlight 1, Cove 1 (Covoline), Pool & fountain 1, Strip 1 (EvenGlow). Coreline: password protected (unavailable).
- Models: 27 (series options + EvenGlow codes EGM, EGL, NFWB8, NFUS2, PL02).
- Outcomes: found 8, unavailable 1. Fields: name 8, description 8, image 8, spec 6, install 5, catalog 3, IES 1, cert 0, sku 0.
- Sitemap vs listing: sitemap 42 pages == REST pages == menu; 52 discontinued /product/ URLs all redirect to /product-discontinued/.
- Document types: spec sheet, installation guide, brochure/sales sheet, IES zip, finish chart; legacy brochures on /company/resources/downloads-links/.
- ETIM: not published. Certificates: not published.
- Top gaps: 1) lasso + downlight spec sheets (tiles without links); 2) install guides for lasso, downlights, EvenGlow strip ("Coming soon"); 3) IES only for Covoline.
