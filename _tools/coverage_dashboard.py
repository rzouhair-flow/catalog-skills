"""Build one self-contained coverage dashboard (HTML) from a coverage snapshot folder.

usage: python3 -I _tools/coverage_dashboard.py <snapshot_dir> <out.html> [--previous <older_snapshot_dir>]
snapshot_dir holds per-manufacturer.csv, per-firm.csv, per-firm-manufacturer.csv, not-in-catalog.csv
(made by _templates/coverage-dashboard/01_snapshot). Read-only, stdlib only.
"""
import csv
import json
import re
import sys
from pathlib import Path

FIELDS = [  # (key, label, weight in the completeness score)
    ("spec", "Spec sheet", 3), ("img", "Image", 2), ("desc", "Description", 2), ("etim_class", "ETIM class", 2),
    ("etim_feat", "ETIM features", 2), ("cat", "Category", 1), ("sku", "SKU", 1), ("spec_pdf", "Spec PDF", 1),
    ("install", "Install guide", 0.5), ("cert", "Certificates", 0.5), ("other_pdf", "Other PDFs", 0.5),
]
KEYS = [k for k, _, _ in FIELDS]
# The Catalog showcase page's own counters: IS NOT NULL on one column each.
SHOWCASE = [("sc_img", "With a photo", "with_image"), ("sc_spec", "With a spec sheet (link)", "with_spec"),
            ("sc_etim_class", "ETIM classified", "with_etim_class"), ("sc_etim_feat", "Attributes extracted", "with_etim_features")]
WEIGHT = {k: w for k, _, w in FIELDS}
# Line-card rows that are not manufacturers. Flagged, never deleted: the page can show them.
JUNK = re.compile(r"commission|adjustment|warehouse|documents|freight|misc|^other$|^\(|^n/?a$|test|unknown", re.I)


def rows(path: Path) -> list[dict]:
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def num(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def score(pcts: dict) -> float:
    """Weighted % complete over all fields."""
    return round(sum(pcts[k] * WEIGHT[k] for k in KEYS) / sum(WEIGHT.values()), 1)


def load(snap: Path) -> dict:
    makers = {}
    for r in rows(snap / "per-manufacturer.csv"):
        n = int(num(r["live_products"]))
        if n <= 0:
            continue
        pcts = {k: num(r[f"pct_{k}"]) for k in KEYS}
        makers[r["catalog_id"]] = {
            "id": r["catalog_id"], "name": r["name"], "domain": r["domain"], "products": n,
            "pct": pcts, "score": score(pcts), "firms": [],
        }

    # Showcase counts (optional file): exact have/missing per maker, counted the way the showcase counts.
    sc_file = snap / "per-manufacturer-showcase.csv"
    sc = {r["catalog_id"]: r for r in rows(sc_file)} if sc_file.exists() else {}

    def add_showcase(row: dict, ids: list[str]) -> None:
        if not sc:
            return
        got = [sc[i] for i in ids if i in sc]
        n = sum(int(num(g["products"])) for g in got)
        row["sc_products"] = n
        row["have"] = {k: sum(int(num(g[col])) for g in got) for k, _, col in SHOWCASE}
        for k, _, _ in SHOWCASE:
            row["pct"][k] = round(100 * row["have"][k] / n, 1) if n else 0.0

    for m in makers.values():
        add_showcase(m, [m["id"]])

    firm_rows: dict[str, list] = {}
    for r in rows(snap / "per-firm-manufacturer.csv"):
        n = int(num(r["live_products"]))
        if n <= 0:
            continue
        pcts = {k: num(r[f"pct_{k}"]) for k in KEYS}
        firm_rows.setdefault(r["firm"], []).append(
            {"name": r["maker"], "match": r["match"], "products": n, "pct": pcts, "score": score(pcts),
             "catalog_ids": r["catalog_ids"].split()}
        )
        add_showcase(firm_rows[r["firm"]][-1], r["catalog_ids"].split())
        for cid in r["catalog_ids"].split():
            if cid in makers and r["firm"] not in makers[cid]["firms"]:
                makers[cid]["firms"].append(r["firm"])

    # One row per catalog maker: a line card often lists sub-brands (Hubbell - Raco, Hubbell - Bell) that the
    # catalog files under one maker, so they would repeat the same products. Keep the best-matched name, list the rest.
    rank = {"domain": 0, "exact name": 1, "base domain + name": 2, "clean name": 3, "name prefix": 4}
    for firm, mk in firm_rows.items():
        grouped: dict[str, dict] = {}
        for m in sorted(mk, key=lambda m: rank.get(m["match"], 9)):
            key = " ".join(sorted(m["catalog_ids"]))
            if key in grouped:
                grouped[key]["aliases"].append(m["name"])
            else:
                grouped[key] = {**m, "aliases": []}
        firm_rows[firm] = list(grouped.values())

    missing: dict[str, list] = {}
    for r in rows(snap / "not-in-catalog.csv"):
        missing.setdefault(r["firm"], []).append(
            {"name": r["maker"], "domain": r["domain"], "why": r["why"], "junk": bool(JUNK.search(r["maker"].strip()))}
        )

    firms = []
    for r in rows(snap / "per-firm.csv"):
        name = r["firm"]
        mk = firm_rows.get(name, [])
        products = int(num(r["live_products"]))
        # product-weighted % per field over the firm's makers (a maker matched twice counts once per catalog id set)
        seen, tot, filled = set(), 0, {k: 0.0 for k in KEYS}
        sc_n, sc_have = 0, {k: 0 for k, _, _ in SHOWCASE}
        for m in mk:
            key = " ".join(sorted(m["catalog_ids"]))
            if key in seen:
                continue
            seen.add(key)
            tot += m["products"]
            for k in KEYS:
                filled[k] += m["products"] * m["pct"][k] / 100
            if "have" in m:
                sc_n += m["sc_products"]
                for k in sc_have:
                    sc_have[k] += m["have"][k]
        pcts = {k: round(100 * filled[k] / tot, 1) if tot else 0.0 for k in KEYS}
        extra = {}
        if sc:
            pcts.update({k: round(100 * v / sc_n, 1) if sc_n else 0.0 for k, v in sc_have.items()})
            extra = {"sc_products": sc_n, "have": sc_have}
        real_missing = [x for x in missing.get(name, []) if not x["junk"]]
        firms.append({
            "name": name, "line_card": int(num(r["line_card_makers"])), "in_catalog": int(num(r["in_catalog_distinct"])),
            "not_in_catalog": len(real_missing), "junk": len(missing.get(name, [])) - len(real_missing),
            "products": products, "pct": pcts, "score": score(pcts), **extra,
        })

    total = sum(m["products"] for m in makers.values())
    overall = {k: round(sum(m["products"] * m["pct"][k] for m in makers.values()) / total, 1) for k in KEYS}
    return {"makers": list(makers.values()), "firms": firms, "firm_makers": firm_rows, "missing": missing,
            "overall": overall, "total_products": total, "total_makers": len(makers)}


def main() -> None:
    args = sys.argv[1:]
    if len(args) not in (2, 4) or (len(args) == 4 and args[2] != "--previous"):
        raise SystemExit(__doc__)
    snap, out = Path(args[0]), Path(args[1])
    data = load(snap)
    data["previous"] = None
    if len(args) == 4:
        prev = load(Path(args[3]))
        data["previous"] = {"overall": prev["overall"], "total_products": prev["total_products"],
                            "firms": {f["name"]: f["pct"] for f in prev["firms"]}, "label": (re.findall(r"\d{4}-\d{2}-\d{2}", str(Path(args[3]).resolve())) or [Path(args[3]).name])[-1]}
    data["fields"] = [{"key": k, "label": label, "weight": w} for k, label, w in FIELDS]
    totals = snap / "showcase-totals.json"
    data["showcase"] = json.loads(totals.read_text()) if totals.exists() else None
    data["sc_fields"] = [{"key": k, "label": label, "col": col} for k, label, col in SHOWCASE] if data["showcase"] else []
    dated = re.findall(r"\d{4}-\d{2}-\d{2}", str(snap.resolve()))
    data["snapshot"] = dated[-1] if dated else snap.resolve().name
    html = (Path(__file__).with_name("coverage_dashboard.html")).read_text()
    out.write_text(html.replace("/*DATA*/null", json.dumps(data, separators=(",", ":")).replace("</", "<\\/")))
    print(f"{out}: {data['total_makers']} makers, {data['total_products']:,} products, {len(data['firms'])} firms")


if __name__ == "__main__":
    main()
