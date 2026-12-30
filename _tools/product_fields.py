"""Minimum manufacturer capture contract. Shared by stage checks and chunk replay."""

import json
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

if __package__:
    from . import discovery_report
else:
    import discovery_report

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src/catalog_skills"))
from spec_values import is_identifier, is_store_field

REQUIRED = ("sku", "name", "description", "spec_sheet", "specs")


def discovered(root):
    return {
        r["field"]
        for r in discovery_report.read(root / "00_worth/output/fields.csv")
        if r.get("source") == "page"
        and (r.get("found") or "").strip().isdigit()
        and int(r["found"]) > 0
        and r.get("field") in discovery_report.FIELDS
    }


CHUNKS = "c[0-9a-z][0-9a-z][0-9a-z].json"


def invalid_value(key, values, url):
    if key == "specs" and values and all(
        isinstance(v, str) and is_identifier(v.partition(":")[0])
        for v in values
    ):
        return "identifiers alone are not technical specifications"
    for value in values:
        if not isinstance(value, str) or not value.strip():
            return f"invalid {key}"
        if key in ("image", "spec_sheet") and (
            not discovery_report.link(value) or value.strip() == url
        ):
            return f"invalid {key} URL"
        if key == "specs":
            label, _, data = value.partition(":")
            if not label.strip() or not data.strip():
                return "expected specification label and value"
            if is_store_field(label, data):
                return "store control or offer in specs"
    return ""


def check_rows(rows, *, sample=False, published=()):
    keys = (*REQUIRED, *sorted(set(published) - set(REQUIRED) - {"image"}))
    unresolved = set(keys)
    matched = 0
    for row in rows:
        if "variant" not in row:
            return "missing variant on product row"
        if not row.get("variant"):
            continue
        matched += 1
        url = row.get("url")
        if not url:
            return "missing product URL"
        fields = row.get("fields") or {}
        for key in keys:
            values = fields.get(key)
            if not isinstance(values, list):
                return f"{url} missing list fields.{key}"
            if not values:
                reason = (row.get("missing_fields") or {}).get(key)
                if not isinstance(reason, str) or not reason.strip():
                    return f"{url} unexplained empty {key}"
                if key not in published and reason.strip().lower() in {
                    "not published",
                    "series only",
                }:
                    unresolved.discard(key)
            else:
                unresolved.discard(key)
            if error := invalid_value(key, values, url):
                return f"{url} {error}"
        images = fields.get("image")
        if images and (not isinstance(images, list) or invalid_value("image", images, url)):
            return f"{url} invalid image URL"
    if not matched:
        return "no matched products"
    if sample and unresolved:
        return "no sample evidence or confirmed absence for " + ", ".join(sorted(unresolved))
    return ""


def check_stage(stage):
    out = stage / "output"
    if stage.name == "00_worth":
        return discovery_report.check(out)
    if stage.name in ("05_check_12", "06_run"):
        pattern = "*.json" if stage.name == "05_check_12" else CHUNKS

        def results():
            for path in out.glob(pattern):
                if path.name == "report.json":
                    continue
                data = json.loads(path.read_text())
                if isinstance(data, dict):
                    yield from data.get("results", [])

        return check_rows(
            results(), sample=stage.name == "05_check_12", published=discovered(stage.parent)
        )
    return ""


def audit(root, paths):
    """Compare all saved rows with the discovery inventory, including failed captures."""
    inventory = root / "02_discover/output/product-urls.txt"
    urls = inventory.read_text().splitlines() if inventory.is_file() else []
    expected = {url.strip() for url in urls if url.strip()}
    seen = Counter()
    counts = {key: {"valid": 0, "missing": 0, "invalid": 0} for key in (*REQUIRED, "image")}
    errors = []
    unmatched = malformed = complete = total = 0
    published = discovered(root)
    for path in sorted(paths):
        try:
            chunk = json.loads(path.read_text())
        except (OSError, ValueError):
            errors.append(path.name)
            continue
        rows = chunk.get("results") if isinstance(chunk, dict) else None
        if not isinstance(rows, list) or not rows:
            errors.append(path.name)
            continue
        for row in rows:
            total += 1
            if not isinstance(row, dict):
                malformed += 1
                continue
            url = row.get("url")
            if not isinstance(url, str) or not discovery_report.link(url):
                malformed += 1
                continue
            seen[url] += 1
            if not row.get("variant"):
                unmatched += 1
                continue
            fields = row.get("fields")
            if not isinstance(fields, dict) or not isinstance(row.get("missing_fields", {}), dict):
                malformed += 1
                continue
            valid = not check_rows([row], published=published)
            for key, stats in counts.items():
                values = fields.get(key)
                if values is None or values == []:
                    status = "missing"
                elif not isinstance(values, list) or invalid_value(key, values, url):
                    status = "invalid"
                else:
                    status = "valid"
                stats[status] += 1
                if key in REQUIRED and status != "valid":
                    valid = False
            complete += int(valid)
    return {
        "manufacturer": root.name,
        "domains": sorted({urlsplit(u).hostname for u in expected if discovery_report.link(u)}),
        "checked": total - malformed - unmatched,
        "expected": len(expected),
        "rows": total,
        "complete": complete,
        "unmatched": unmatched,
        "malformed": malformed,
        "missing_urls": len(expected - seen.keys()),
        "unexpected_urls": len(seen.keys() - expected),
        "duplicate_rows": sum(seen.values()) - len(seen),
        "bad_files": errors,
        "fields": counts,
        "ready_for_ingestion": bool(expected)
        and not errors
        and total == complete == len(expected)
        and seen.keys() == expected,
    }


def audit_workspace(root, paths):
    out = root / "06_run/output"
    result = audit(root, paths or out.glob(CHUNKS))
    text = json.dumps(result, indent=2) + "\n"
    out.mkdir(parents=True, exist_ok=True)
    (out / "readiness.json").write_text(text)
    print(text, end="")
    return 0 if result["ready_for_ingestion"] else 1


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "audit":
        sys.exit(audit_workspace(Path(sys.argv[2]), [Path(p) for p in sys.argv[3:]]))
    if len(sys.argv) != 3:
        sys.exit(
            "usage: python _tools/product_fields.py sample.json <workspace> "
            "| audit <workspace> [results.json ...]"
        )
    root = Path(sys.argv[2])
    if problem := check_stage(root / "00_worth"):
        sys.exit(problem)
    data = json.loads(Path(sys.argv[1]).read_text())
    problem = check_rows(data["results"], sample=True, published=discovered(root))
    if problem:
        sys.exit(problem)
    print("Required product fields checked")
