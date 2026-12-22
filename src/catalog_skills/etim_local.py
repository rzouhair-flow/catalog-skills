"""Offline ETIM classes for a manufacturer workspace (stage 09), cheapest evidence first.

Tiers: 1 rule (regex rules in _shared/etim-rules on name / description / url),
2 group (an unclassified product takes the class its category or family agrees on),
3 model (left over: written with a shortlist of 10 ranked taxonomy classes plus the core lighting
classes for a batched model pass; decided by etim_consensus votes, D19).
No network, no Catalog writes.

    uv run python -m catalog_skills.etim_local --workspace manufacturers/<slug>
    uv run python -m catalog_skills.etim_local --input products.json --out-dir runs/<job>/etim
    uv run python -m catalog_skills.etim_local --workspace <M> --merge   # after model-decisions.csv
"""

from __future__ import annotations

import argparse
import csv
import glob
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote, urlsplit

from catalog_skills.etim_taxonomy import EtimTaxonomyIndex, default_taxonomy_cache

ROOT = Path(__file__).resolve().parents[2]
RULES_DIR = ROOT / "_shared" / "etim-rules"
FIELDS = ("name", "description", "url")
GROUP_MIN_SHARE = 0.8  # ponytail: majority vote per group; per-spec rules if groups turn out mixed
GROUP_CONFIDENCE = 0.8
RANKED_CANDIDATES = 10
ELECTRICAL_CANDIDATES = 8
MIXED_GROUP_MIN = 25
# Classes lighting products land in most (184-host run, 2026-12-13): always offered, so a bare model name ("LFR-6RDS") still meets its class (D19).
CORE_LIGHTING = ("EC002892", "EC001743", "EC001744", "EC000301", "EC000302", "EC000300", "EC000062",
                 "EC000061", "EC000758", "EC000109", "EC001716", "EC001957", "EC001955", "EC002706",
                 "EC001959", "EC002710", "EC000533", "EC000996")
# Electrical-supply classes (wire, cable, conduit, fittings, boxes, connectors, support, tools):
# always offered too, so SKU-named wiring products meet their class (southwire, hubbell; D19).
CORE_ELECTRICAL = ("EC003248", "EC003251", "EC003250", "EC000837", "EC001576", "EC001173", "EC001174",
                   "EC000939", "EC000936", "EC000937", "EC003024", "EC002320", "EC000363", "EC000454",
                   "EC000441", "EC000113", "EC002600", "EC002601", "EC002319", "EC002638", "EC001050",
                   "EC000276", "EC000046", "EC000047", "EC000022", "EC002912", "EC000167", "EC000493",
                   "EC000506", "EC000253", "EC002109", "EC000149")
# Accessories and classes the 2026-12-14 re-vote found missing (luminaire accessories, light-line
# profiles, light-track, emergency units, ballasts, cable-support accessories, speed controllers; D19).
CORE_ACCESSORY = ("EC002558", "EC002557", "EC002556", "EC002472", "EC002559", "EC000471", "EC001497",
                  "EC002712", "EC000293", "EC000986", "EC000101", "EC002935", "EC002461", "EC000256",
                  "EC002678", "EC000357", "EC010004")
OUT_COLUMNS = ("url", "name", "group", "class_id", "class", "tier", "confidence", "evidence", "rationale")


def text(value) -> str:
    if isinstance(value, list):
        return " ".join(str(v) for v in value if v)
    return str(value or "")


def load_rules(rules_dir: Path = RULES_DIR) -> list[dict]:
    rules = []
    for path in sorted(rules_dir.glob("*.json")):
        for rule in json.loads(path.read_text()):
            rules.append({
                **rule,
                "pattern": re.compile(rule["pattern"], re.IGNORECASE),
                "exclude": re.compile(rule["exclude"], re.IGNORECASE) if rule.get("exclude") else None,
            })
    return sorted(rules, key=lambda r: FIELDS.index(r["field"]))


def products_from_workspace(workspace: Path) -> list[dict]:
    seen, out = set(), []
    for f in sorted(glob.glob(str(workspace / "06_run" / "output" / "**" / "c*.json"), recursive=True)):
        try:
            data = json.loads(Path(f).read_text())
        except (OSError, ValueError):
            continue
        for r in data.get("results", []) if isinstance(data, dict) else []:
            url = r.get("url")
            if not url or url in seen:
                continue
            seen.add(url)
            fl = r.get("fields") or {}
            overview = fl.get("overview") or fl.get("description") or []
            first = text(overview[:1] if isinstance(overview, list) else overview).split(". ")[0]
            out.append({
                "url": url,
                # ponytail: the title often is a catalog code; family + first overview line carry the "what it is"
                "name": " ".join(x for x in (text(fl.get("name")), text(fl.get("family_name")), first) if x),
                "description": " ".join(text(fl.get(k)) for k in ("overview", "description", "highlights", "specs")).strip(),
                "category": text(fl.get("category")) or text(fl.get("subcategory")),
                "family": text(fl.get("family_name")) or text(fl.get("family_parent")),
            })
    return out


def group_key(p: dict) -> str:
    return p.get("category") or p.get("family") or ""


def rule_decision(p: dict, rules: list[dict]) -> dict | None:
    values = {"name": p["name"], "description": " ".join(p["description"].split()),
              "url": unquote(urlsplit(p.get("url") or "").path)}
    for rule in rules:
        if rule.get("manufacturer_ids"):
            continue
        if rule["exclude"] and rule["exclude"].search(values["name"]):
            continue
        m = rule["pattern"].search(values[rule["field"]])
        if m:
            return {"class_id": rule["class_id"], "tier": "rule" if rule["class_id"] else "no_class",
                    "confidence": rule["confidence"], "evidence": f'{rule["field"]}: {m.group(0)[:160]}',
                    "rationale": rule["rationale"]}
    return None


def classify(products: list[dict], rules: list[dict], taxonomy: EtimTaxonomyIndex) -> list[dict]:
    rows = []
    for p in products:
        d = rule_decision(p, rules) or {"class_id": None, "tier": "", "confidence": 0, "evidence": "", "rationale": ""}
        rows.append({"url": p.get("url", ""), "name": p["name"], "group": group_key(p), **d})
    votes: dict[str, Counter] = defaultdict(Counter)
    for r in rows:
        if r["tier"] == "rule" and r["group"]:
            votes[r["group"]][r["class_id"]] += 1
    for r in rows:
        if r["tier"] or not r["group"] or not votes.get(r["group"]):
            continue
        cid, n = votes[r["group"]].most_common(1)[0]
        total = sum(votes[r["group"]].values())
        if n / total >= GROUP_MIN_SHARE:
            r.update(class_id=cid, tier="group", confidence=GROUP_CONFIDENCE,
                     evidence=f'group "{r["group"]}": {n}/{total} rule-classified members',
                     rationale="Same category or family as rule-classified products.")
    for r, p in zip(rows, products):
        if not r["tier"]:
            r["tier"] = "model"
            r["candidates"] = shortlist(taxonomy, p)
        r["class"] = taxonomy.descriptions.get(r["class_id"] or "", "")
    return rows


def shortlist(taxonomy: EtimTaxonomyIndex, p: dict) -> list[str]:
    """10 lighting-ranked + 8 electrical-ranked classes, then the core lighting, electrical and accessory classes not yet offered (a bare model name still
    meets its class; non-lighting items simply pass them over)."""
    item = {"name": p["name"], "category": p.get("category"), "description": p["description"][:600]}
    ranked = taxonomy.rank(item, limit=RANKED_CANDIDATES, industry="lighting")
    have = {c.split()[0] for c in ranked}
    # electrical ranking too, so wire, cable, boxes and fittings meet their classes (southwire, D19)
    ranked += [c for c in taxonomy.rank(item, limit=ELECTRICAL_CANDIDATES, industry="electrical")
               if c.split()[0] not in have]
    have = {c.split()[0] for c in ranked}
    return ranked + [taxonomy.format_candidate(c) for c in (*CORE_LIGHTING, *CORE_ELECTRICAL, *CORE_ACCESSORY)
                     if c not in have and c in taxonomy.descriptions]


def model_keys(rows: list[dict]) -> dict[str, str]:
    """One model decision per group, unless the group is big and mixed (a coarse category such as
    "indoor-lighting" holding poles, downlights and drivers): then one per group + first name word
    (a product line). Mixed = more than MIXED_GROUP_MIN model-tier members and under half share one
    first word."""
    members: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        if r["tier"] == "model":
            members[r["group"]].append(r)
    keys = {}
    for g, rs in members.items():
        first = Counter((r["name"].split() or [""])[0].casefold() for r in rs)
        mixed = not g or (len(rs) > MIXED_GROUP_MIN and first.most_common(1)[0][1] * 2 < len(rs))
        for r in rs:
            word = (r["name"].split() or [""])[0].casefold()
            keys[r["url"]] = (f"{g} | {word}" if g and word else r["url"]) if mixed else g
    return keys


def write(rows: list[dict], out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "classes.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=OUT_COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    keys = model_keys(rows)
    queue: dict[str, dict] = {}
    for r in rows:
        if r["tier"] != "model":
            continue
        key = keys[r["url"]]
        item = queue.setdefault(key, {"key": key, "members": 0, "names": [], "candidates": r.get("candidates", [])})
        item["members"] += 1
        if len(item["names"]) < 3:
            item["names"].append(r["name"][:160])
    with open(out / "needs-model.jsonl", "w") as fh:
        for item in queue.values():
            fh.write(json.dumps(item) + "\n")
    tiers = Counter(r["tier"] for r in rows)
    summary = {"products": len(rows), "tiers": dict(tiers),
               "model_calls_needed": len(queue),
               "no_model_share": round(1 - tiers.get("model", 0) / max(len(rows), 1), 3),
               "groups": len({r["group"] for r in rows if r["group"]})}
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    return summary


def merge(out: Path, taxonomy: EtimTaxonomyIndex) -> dict:
    """Fold model-decisions.csv (key, class_id, confidence, rationale) into classes.csv.
    key = a needs-model.jsonl key: a group (applies to all its model-tier members) or a url."""
    rows = list(csv.DictReader(open(out / "classes.csv")))
    keys = model_keys(rows)
    decided = {d["key"]: d for d in csv.DictReader(open(out / "model-decisions.csv"))}
    bad = [d["class_id"] for d in decided.values() if d.get("class_id") and d["class_id"] not in taxonomy.descriptions]
    if bad:
        raise SystemExit(f"unknown ETIM classes in model-decisions.csv: {sorted(set(bad))[:10]}")
    for r in rows:
        d = decided.get(keys.get(r["url"], r["group"] or r["url"]))
        if r["tier"] == "model" and d:
            r.update(class_id=d.get("class_id") or "", confidence=d.get("confidence", ""),
                     rationale=d.get("rationale", ""), evidence=d.get("evidence") or "model, shortlist",
                     **{"class": taxonomy.descriptions.get(d.get("class_id") or "", "")})
            r["tier"] = "model" if d.get("class_id") else "model_none"
    return write(rows, out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--workspace", type=Path, help="manufacturers/<slug> with 06_run output")
    src.add_argument("--input", type=Path, help="JSON list of {url,name,description,category,family}")
    ap.add_argument("--rules-dir", type=Path, default=RULES_DIR)
    ap.add_argument("--out-dir", type=Path)
    ap.add_argument("--merge", action="store_true", help="fold model-decisions.csv into classes.csv")
    a = ap.parse_args(argv)
    out = a.out_dir or (a.workspace / "09_etim" / "output" if a.workspace else None)
    if out is None:
        ap.error("--out-dir is required with --input")
    taxonomy = EtimTaxonomyIndex(json.loads(default_taxonomy_cache().read_text())["classes"])
    if a.merge and not out.joinpath("model-decisions.csv").exists():
        ap.error(f"{out}/model-decisions.csv not found")
    if a.merge:
        print(json.dumps(merge(out, taxonomy)))
        return 0
    products = products_from_workspace(a.workspace) if a.workspace else json.loads(a.input.read_text())
    if not products:
        raise SystemExit("no products found")
    rules = load_rules(a.rules_dir)
    assert all(r["class_id"] is None or r["class_id"] in taxonomy.descriptions for r in rules)
    print(json.dumps(write(classify(products, rules, taxonomy), out)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
