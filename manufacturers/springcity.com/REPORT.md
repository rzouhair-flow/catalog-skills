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

## lighting run (fixed proxy, 2026-12-13)
- Stages: 01 pass (bot tier open, IIS/ASP.NET, no CDN), 02 pass (971 /Product/ URLs from 15 /Family/ pages; no sitemap),
  03-05 pass (check 12/12), 06 pass (971/971, GATE PASS). 07-09 not run (lighting scope).
- Fleet: lead p4 784 pages + check 12; split-5 p5 rest (530-599 + 600-749 overlap); 0 blocks; ~25 min capture.
- Products by family: see products.csv `category` (LED Square/Cast-Frame/Eight-Sided/Acorn/Pendant/Conversion/Darksky, posts
  One-Piece/BiMetal/Traffic-Base/Cast-Aluminum, arms Cross-Arm/Wall-Bracket, Bollard, Accessories). models.csv = 971 catalog numbers.
- Outcomes: found 971. Per field: sku 971, image 971, spec sheet 929, ordering sheet (catalog) 932, specs text 954; install 0,
  cert 0, IES file 0, description 0 = not published (IES only via /Photometric request form; accessories carry no spec sheet).
- Sitemap vs listing: no sitemap (robots `#sitemap:` commented, /sitemap.xml 404); 297 /Type/ pages repeat family links.
- Documents: spec (fileType=3), ordering sheet (fileType=4), image (fileType=1), all under robots-disallowed /FileAccess/:
  recorded, never fetched. Literature page: 13 brochures/look books/warranties (site-wide, not per product).
- Blocks: 0. Slow: family listings up to 265 s; product pages 1-20 s (split-5 one at 152 s).
- Top gaps: (1) install guide not published for any product (catalog miss_install 971 stays open: ask Spring City for a feed);
  (2) IES files only on request; (3) 42 pages (accessories, a few brackets/bollards) without a spec sheet.
