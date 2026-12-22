"""Parent/child for family rows, in the catalog's configurator shape:

    part_number = pn_separator.join([pn_stem if pn_include_base] + option codes in
                                    option-group display order)

From a family's known child part numbers (and their specs), infer:

    configurator   {name, pn_separator, pn_include_base}
    base_model     {label, pn_stem, specs (shared by every child), base_product_id}
    option_groups  [{label, kind: REQUIRED, display_order, options: [{code, label}]}]
    selections     [{part_number, option_codes, specs (child-only)}]

A configurator is only returned when it rebuilds EVERY child exactly with that rule
(round trip). Otherwise the family is `enumerated`: a parent with a plain list of children.
Deterministic; no model call. Ordering-guide tables in PDFs (codes never listed as parts)
are a decision packet, not this module.
"""

from __future__ import annotations

from typing import Any

_SEPARATORS = ("-", "/", ".", " ")


def compose(cfg: dict[str, Any], codes: list[str]) -> str:
    """the catalog's engine rule: stem (if included) then non-blank option codes, joined."""
    segs = [cfg["base_model"]["pn_stem"]] if cfg["configurator"]["pn_include_base"] else []
    return cfg["configurator"]["pn_separator"].join(segs + [c for c in codes if c])


def _by_separator(parts: list[str], sep: str) -> dict[str, Any] | None:
    split = [p.split(sep) for p in parts]
    n = len(split[0])
    if n < 2 or any(len(s) != n for s in split):
        return None
    fixed = 0
    while fixed < n and len({s[fixed] for s in split}) == 1:
        fixed += 1
    if fixed == 0 or fixed == n:
        return None
    return {"sep": sep, "stem": sep.join(split[0][:fixed]),
            "codes": {p: s[fixed:] for p, s in zip(parts, split, strict=True)}}


def _by_prefix(parts: list[str]) -> dict[str, Any] | None:
    stem = parts[0]
    while stem and not all(p.startswith(stem) for p in parts):
        stem = stem[:-1]
    if len(stem) < 3 or any(p == stem for p in parts):
        return None
    return {"sep": "", "stem": stem, "codes": {p: [p[len(stem):]] for p in parts}}


def _with_optional_suffix(parts: list[str]) -> dict[str, Any] | None:
    """CWP1J, CWP1JSH, CWP2J, CWP2JSH: stem + required code + OPTIONAL suffix. The catalog skips a
    blank code, so the base variant is the empty option of the trailing group."""
    bases = [p for p in parts if not any(q != p and p.startswith(q) for q in parts)]
    if len(bases) == len(parts):
        return None
    stem = bases[0]
    while stem and not all(b.startswith(stem) for b in bases):
        stem = stem[:-1]
    if len(stem) < 2 or any(b == stem for b in bases):
        return None
    codes = {}
    for p in parts:
        q = max((b for b in bases if p.startswith(b)), key=len)
        codes[p] = [q[len(stem):], p[len(q):]]
    if len({c[1] for c in codes.values() if c[1]}) > 3:
        return None  # many different "suffixes" are not one optional choice
    return {"sep": "", "stem": stem, "codes": codes, "optional_last": True}


def _option_label(group_codes: dict[str, str], specs: dict[str, dict[str, str]]) -> dict:
    """The spec that changes with this position: {code: value} if 1:1 for every child."""
    keys = set.intersection(*(set(specs.get(p, {})) for p in group_codes)) if specs else set()
    for k in sorted(keys):
        by_code: dict[str, set[str]] = {}
        for p, code in group_codes.items():
            by_code.setdefault(code, set()).add(specs[p][k])
        if len(by_code) > 1 and all(len(v) == 1 for v in by_code.values()):
            vals = [next(iter(v)) for v in by_code.values()]
            if len(set(vals)) == len(vals):  # distinct codes -> distinct values
                return {"label": k, "options": {c: next(iter(v)) for c, v in by_code.items()}}
    return {"label": "", "options": {}}


def infer_family(parent: dict[str, str], children: list[dict[str, Any]]) -> dict[str, Any]:
    """parent: family row (product_id, sku, product_name, manufacturer).
    children: [{catalog_number, specs, part_url}] from family_explode."""
    parts = list(dict.fromkeys(str(c["catalog_number"]).strip() for c in children
                               if str(c["catalog_number"]).strip()))
    specs = {str(c["catalog_number"]).strip():
             {k: ", ".join(map(str, v)) if isinstance(v, list) else str(v)
              for k, v in (c.get("specs") or {}).items()} for c in children}
    shared = ({k: v for k, v in specs[parts[0]].items()
               if all(specs.get(p, {}).get(k) == v for p in parts)} if parts else {})
    base = {"product_id": parent.get("product_id", ""), "sku": parent.get("sku", ""),
            "name": parent.get("product_name", ""), "manufacturer": parent.get("manufacturer", ""),
            "children": len(parts)}
    shape = None
    if len(parts) >= 2:
        shape = next((s for sep in _SEPARATORS if (s := _by_separator(parts, sep))), None)
        shape = shape or _with_optional_suffix(parts) or _by_prefix(parts)
    if not shape:
        return {**base, "structure": "enumerated", "configurator": None,
                "selections": [{"part_number": p, "option_codes": [], "specs": specs.get(p, {})}
                               for p in parts]}
    width = len(next(iter(shape["codes"].values())))
    groups = []
    for i in range(width):
        col = {p: codes[i] for p, codes in shape["codes"].items()}
        named = _option_label(col, specs)
        seen = list(dict.fromkeys(col.values()))
        optional = shape.get("optional_last") and i == width - 1
        groups.append({"label": named["label"] or f"Option {i + 1}",
                       "kind": "OPTIONAL" if optional else "REQUIRED",
                       "display_order": i,
                       "options": [{"code": c, "label": named["options"].get(c, c or "(none)"),
                                    "is_default": optional and not c} for c in seen]})
    cfg = {"configurator": {"name": parent.get("product_name") or shape["stem"],
                            "pn_separator": shape["sep"], "pn_include_base": True},
           "base_model": {"label": parent.get("product_name") or shape["stem"],
                          "pn_stem": shape["stem"], "specs": shared,
                          "base_product_id": parent.get("product_id", "")},
           "option_groups": groups}
    selections = [{"part_number": p, "option_codes": shape["codes"][p],
                   "specs": {k: v for k, v in specs.get(p, {}).items() if k not in shared}}
                  for p in parts]
    if any(compose(cfg, s["option_codes"]) != s["part_number"] for s in selections):
        return {**base, "structure": "enumerated", "configurator": None,
                "selections": [{"part_number": p, "option_codes": [], "specs": specs.get(p, {})}
                               for p in parts]}
    return {**base, "structure": "configurator", "configurator": cfg, "selections": selections}


def _code(v: str | None) -> str:
    return "".join(ch for ch in (v or "").upper() if ch.isalnum())


def build(parts_csv: str, input_csv: str, out_dir: str, catalog_csv: str | None = None
          ) -> dict[str, int]:
    """parts.csv (family_explode) + the family rows -> families.jsonl (one catalog
    configurator or enumerated family per parent), children.csv (parent -> child) and
    plan.csv: per unique child, `link` (already a Catalog row: set parent_id) or
    `create`. Existing rows are matched in `catalog_csv` (the full manufacturer export from
    Catalog, the source of truth) on sku AND factory_part_number, ignoring punctuation;
    without it only the input rows are searched and `create` means "not seen", not "missing"."""
    import csv
    import json
    from collections import Counter, defaultdict
    from pathlib import Path

    with open(input_csv, newline="", encoding="utf-8-sig") as fh:  # DB exports carry a BOM
        rows = {r["product_id"]: r for r in csv.DictReader(fh)}
    known: dict[str, list[str]] = defaultdict(list)
    parent_of: dict[str, str] = {}
    with open(catalog_csv or input_csv, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            parent_of[r["product_id"]] = (r.get("parent_product_id") or r.get("parent_id")
                                          or "").strip()
            for col in ("factory_part_number", "sku"):
                c = _code(r.get(col))
                if len(c) >= 3 and r["product_id"] not in known[c]:
                    known[c].append(r["product_id"])
    by_parent: dict[str, list[dict]] = defaultdict(list)
    with open(parts_csv, newline="") as fh:
        for p in csv.DictReader(fh):
            by_parent[p["family_product_id"]].append(
                {"catalog_number": p["catalog_number"], "part_url": p.get("part_url", ""),
                 "specs": json.loads(p.get("specs_json") or "{}")})
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    stats: Counter = Counter()
    plan: dict[str, dict[str, str]] = {}
    with (out / "families.jsonl").open("w") as fj, \
            (out / "children.csv").open("w", newline="") as fc:
        w = csv.DictWriter(fc, fieldnames=[
            "parent_product_id", "parent_sku", "manufacturer", "structure", "pn_stem",
            "option_codes", "child_part_number", "existing_child_product_id", "part_url",
            "specs_json"])
        w.writeheader()
        for pid, kids in by_parent.items():
            parent = rows.get(pid, {"product_id": pid})
            fam = infer_family(parent, kids)
            stats[fam["structure"]] += 1
            stats["children"] += fam["children"]
            fj.write(json.dumps(fam, ensure_ascii=False) + "\n")
            urls = {k["catalog_number"]: k["part_url"] for k in kids}
            stem = (fam["configurator"] or {}).get("base_model", {}).get("pn_stem", "")
            for s in fam["selections"]:
                hits = [h for h in known.get(_code(s["part_number"]), []) if h != pid]
                existing = "|".join(hits)
                key = _code(s["part_number"])
                if key not in plan:
                    plan[key] = {"child_part_number": s["part_number"],
                                 "manufacturer": parent.get("manufacturer", ""),
                                 "action": ("link" if len(hits) == 1 else
                                            "review_duplicates" if hits else "create"),
                                 "existing_product_ids": existing, "parent_product_ids": pid,
                                 "part_url": urls.get(s["part_number"], "")}
                elif pid not in plan[key]["parent_product_ids"].split("|"):
                    plan[key]["parent_product_ids"] += "|" + pid
                w.writerow({"parent_product_id": pid, "parent_sku": parent.get("sku", ""),
                            "manufacturer": parent.get("manufacturer", ""),
                            "structure": fam["structure"], "pn_stem": stem,
                            "option_codes": "|".join(s["option_codes"]),
                            "child_part_number": s["part_number"],
                            "existing_child_product_id": existing,
                            "part_url": urls.get(s["part_number"], ""),
                            "specs_json": json.dumps(s["specs"], ensure_ascii=False)})
    for v in plan.values():  # a row has ONE parent: say when that is already decided
        parents = v["parent_product_ids"].split("|")
        cur = parent_of.get(v["existing_product_ids"], "") if v["action"] == "link" else ""
        v["existing_parent_id"] = cur
        if v["action"] == "link" and cur:
            v["action"] = "already_linked" if cur in parents else "review_other_parent"
        elif len(parents) > 1 and v["action"] in ("link", "create"):
            v["action"] = "review_many_parents"
    with (out / "plan.csv").open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=["child_part_number", "manufacturer", "action",
                                           "existing_product_ids", "existing_parent_id",
                                           "parent_product_ids", "part_url"])
        w.writeheader()
        w.writerows(plan.values())
    stats["unique_children"] = len(plan)
    for v in plan.values():
        stats["plan_" + v["action"]] += 1
    stats["catalog_matched"] = int(bool(catalog_csv))
    return dict(stats)


def main(argv: list[str] | None = None) -> int:
    import argparse
    import json
    ap = argparse.ArgumentParser(prog="parent_child", description=__doc__.split("\n")[0])
    ap.add_argument("--parts", required=True, help="family_explode output CSV")
    ap.add_argument("--input", required=True, help="the family rows (product export CSV)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--catalog", help="full manufacturer export from Catalog (source of "
                                      "truth): product_id, sku, factory_part_number")
    a = ap.parse_args(argv)
    print(json.dumps(build(a.parts, a.input, a.out_dir, a.catalog)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
