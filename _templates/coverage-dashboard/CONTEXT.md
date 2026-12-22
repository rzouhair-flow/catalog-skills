# Coverage dashboard: what the catalog is missing, by rep firm, as one HTML page

One job: snapshot field coverage from the read-only database and turn it into a self-contained, interactive
`dashboard.html`: overview, rep firms, firm drill-down (heatmap per maker), fix-next queue, not-in-catalog.
Nothing is written to Catalog or the read-only database.

## Start

1. `cp -R _templates/coverage-dashboard runs/coverage-<YYYY-MM-DD>`; in every contract `<R>` is that folder.
2. Commands run from the workspace root.

## The line

| Stage | Command or step | Leaves in `output/` | Check |
|---|---|---|---|
| [01_snapshot](01_snapshot/CONTEXT.md) | Read-only export of `01_snapshot/BRIEF.md` | 4 CSVs + `REPORT.md` | totals vs the read-only database |
| [02_build](02_build/CONTEXT.md) | `python3 -I _tools/coverage_dashboard.py <R>/01_snapshot/output <R>/02_build/output/dashboard.html` | `dashboard.html` | opens, numbers = CSVs |
| [03_publish](03_publish/CONTEXT.md) | copy to `deliverables/coverage/`, update card + index | `check.md` | index 0 problems |

Each stage stops at its `output/check.md` (`pass` / `fail: <why>`). A fail stops the run.
