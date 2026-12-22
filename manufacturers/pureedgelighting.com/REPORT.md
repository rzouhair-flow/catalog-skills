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

## lighting run (fixed proxy, TBD lead, 2026-12-13)
- Brand Pure Lighting -> www.purelighting.com 302 -> www.pureedgelighting.com (PureEdge Lighting). Bot tier open. 0 catalog REF rows: every product is new.
- Stages: 01-05 pass, 06 pass (see check.md). Discovery: sitemap 548 + 40 listing pages 560 -> 624 URLs (76 listing-only, 64 sitemap-only).
- Capture: 5 browsers planned, 3 used (lead p1 lines 0-215 + hand-off 600-623, split-2 p2, split-5 p5); same-origin fetch, 2 s gap, tabs 2 -> 6; 624 page loads, 0 reloads, 0 blocks; about 15 min wall time.
- Outcomes (621 URL keys): found 618, unavailable 3 (HTTP 500: dali_2, flow_pipe_suspension, pdw-96w-48vdc), page_only 0, not_found 0.
- Fields (618): sku 618 (page slug), name 618, description 617, image 618, spec 615, install 250, IES 266, catalog 0, cert 0.
- Categories: Suspension 154, Recessed 130, Ceiling 83, Wall 65, LED strips/extrusions 56, power/controls 50, outdoor 31, accessories 24, other 25.
- Models: 48 accessory items on the 13 legacy /edge/products pages (models.csv).
- Top gaps: (1) no catalog numbers on pages (ordering codes only in spec PDFs) -> ask PureEdge for a feed; (2) certificates = Title 24 icons, no documents;
  (3) install guide on 250/618 only (not published on the rest: no Installation button).
