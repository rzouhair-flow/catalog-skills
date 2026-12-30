"""Offline review of the current host sample and its linked technical sheets."""

import csv
import json
from collections import Counter

from _tools import discovery_report as dr
from _tools.product_fields import invalid_value


def values(row, key, url):
    raw = row["fields"].get(key)
    items = raw if isinstance(raw, list) else [raw]
    return [
        v.strip() for v in items if isinstance(v, str) and not invalid_value(key, [v.strip()], url)
    ]


def review(o, rows, docs, reason):
    try:
        selected = dr.product_sample(dr.inventory(o))
    except ValueError:
        selected = []
    path = o / "sample.txt"
    current = bool(selected and path.exists() and path.read_text().splitlines() == selected)
    pages = {
        u: rows[u] for u in selected if rows.get(u, {}).get("fields") and not rows[u].get("error")
    }
    identified = (
        current
        and len(pages) == len(selected)
        and all(values(row, "sku", u) and values(row, "name", u) for u, row in pages.items())
    )
    links = {v for u, row in pages.items() for v in values(row, "spec_sheet", u)}
    sheets = {
        u: docs[u]
        for u in sorted(links)
        if docs.get(u, {}).get("text", "").strip()
        and docs[u].get("fields") is not None
        and not docs[u].get("error")
    }
    checked = {"page": identified, "pdf": identified and bool(links) and len(sheets) == len(links)}
    proof = {"G1": "fields.csv: page and PDF rows for all 20 fields"}
    summary = {"reason": reason, "selected": len(selected), "linked_sheets": len(links)}
    routes = []
    results = []
    for source, data in (("page", pages), ("pdf", sheets)):
        counts = {}
        labels = Counter()
        for key in dr.FIELDS:
            hits = []
            for url, row in data.items():
                items = values(row, key, url)
                if items:
                    hits.append((url, items[0]))
                if key == "specs":
                    labels.update({x.partition(":")[0].strip().casefold() for x in items})
            n = counts[key] = len(hits)
            url, example = hits[0] if hits else (next(iter(data), ""), "")
            verdict = "inconclusive"
            gap = "No verified value. Check remaining sources and extraction."
            if not checked[source]:
                gap = "Incomplete sample, identity or linked sheet evidence. " + reason
            elif n:
                verdict = "provides" if 5 * n >= 4 * len(data) else "sometimes"
                gap = (
                    f"{len(data) - n} without extracted value. Check gaps." if n < len(data) else ""
                )
            results.append([key, source, n, len(data), verdict, url, example, gap])
            if n:
                pdf = source == "pdf"
                routes.append(
                    [
                        key,
                        1 + int(pdf and summary["page"]["fields"][key] > 0),
                        "spec sheet text" if pdf else "product page",
                        f"{'sheets' if pdf else 'pages'}.json fields.{key}",
                        "Read linked sheet text" if pdf else "Read product HTML and embedded data",
                        f"{n}/{len(data)}",
                        gap,
                        url,
                    ]
                )
        summary[source] = {
            "read": len(data),
            "fields": counts,
            "spec_labels": dict(sorted(labels.items())),
        }
    with (o / "fields.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(dr.COLUMNS)
        writer.writerows(results)
    with (o / "source-map.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["field", "rank", "source", "where", "how", "coverage", "traps", "evidence_url"]
        )
        writer.writerows(routes)
    text, errors = dr.render(o)
    (o / "field-report.md").write_text(text)
    summary["errors"] = errors
    (o / "field-counts.json").write_text(json.dumps(summary, indent=2) + "\n")
    for i, key in enumerate(dr.FIELDS, 1):
        if all(checked.values()) and not any(e.startswith(key + " ") for e in errors):
            proof[f"P{i}"] = f"field-report.md: {key} page and sheet evidence"
    counts = summary["page"]["fields"]
    if identified:
        if all(counts[k] for k in ("name", "description", "image")):
            proof["C1"] = "fields.csv: name, description and image counts and examples"
        if counts["specs"]:
            proof["C3"] = "field-counts.json: distinct page counts by technical label"
        if counts["variants"]:
            proof["C4"] = "fields.csv: page variant examples"
        if all(counts[k] for k in ("etim_class", "etim_features")):
            proof["C5"] = "fields.csv: page class and feature evidence"
    if not errors:
        proof["C0"] = "source-map.csv: routes for all fields"
        proof["G5"] = "source-map.csv: ranked page and sheet routes"
    return proof
