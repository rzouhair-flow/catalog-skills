"""Create and check the per-host discovery report without network access."""

import csv
import hashlib
import sys
from pathlib import Path
from urllib.parse import urlsplit

# Keep the offline gate independent of the installed package and browser dependencies.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src/catalog_skills"))
from product_sample import product_sample
from spec_values import is_identifier, is_store_field

FIELDS = {
    "sku": "Manufacturer SKU or ordering code",
    "name": "Product name",
    "description": "Short and full descriptions",
    "image": "Primary and gallery image URLs",
    "spec_sheet": "Technical datasheet URLs",
    "specs": "Technical specifications with labels, values and units",
    "manufacturer": "Manufacturer and brand",
    "gtin": "GTIN, EAN or UPC",
    "category": "Category and breadcrumb path",
    "series": "Product family and series",
    "variants": "Variant codes, options and exclusions",
    "dimensions": "Dimensions and net weight with units",
    "material": "Materials, finish and colour",
    "etim_class": "Published ETIM class codes and releases",
    "etim_features": "Published ETIM feature IDs, values and units",
    "classifications": "Other classifications including ECLASS and UNSPSC",
    "certifications": "Certifications, compliance and declarations",
    "documents": "Manuals, installation guides, drawings, CAD, BIM and IES links",
    "ordering": "Order units, minimum quantity and packaging",
    "lifecycle": "Availability, discontinuation and replacement SKU",
}
COLUMNS = ["field", "source", "found", "sampled", "verdict", "evidence_url", "example", "reason"]


def read(path):
    if not path.is_file():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def init(out):
    out.mkdir(parents=True, exist_ok=True)
    with (out / "fields.csv").open("x", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for key in FIELDS:
            for source in ("page", "pdf"):
                writer.writerow({"field": key, "source": source})


def link(value):
    try:
        u = urlsplit(value)
        return u.scheme in ("https", "http") and bool(u.hostname)
    except ValueError:
        return False


def inventory(out):
    path = out / "products.txt"
    if not path.is_file():
        raise ValueError("missing products.txt")
    urls = {line.strip() for line in path.read_text().splitlines() if line.strip()}
    if not urls or not all(link(url) and not any(c.isspace() for c in url) for url in urls):
        raise ValueError("products.txt needs one valid product URL per line")
    return urls


def sample(out):
    urls = product_sample(inventory(out))
    (out / "sample.txt").write_text("\n".join(urls) + "\n")
    return urls


def validate(row, selected=None):
    try:
        found, sampled = int(row["found"]), int(row["sampled"])
    except ValueError:
        return "missing or invalid counts"
    if not 0 <= found <= sampled:
        return "inconsistent counts"
    if not link(row["evidence_url"]):
        return "missing source URL"
    if selected and row["source"] == "page":
        if sampled != len(selected):
            return f"expected {len(selected)} sampled products"
        if row["evidence_url"] not in selected:
            return "page evidence outside sample.txt"
    if found and not row["example"]:
        return "missing extracted example"
    if found and row["field"] == "specs":
        label = row["example"].partition(":")[0]
        if is_identifier(label) or is_store_field(label, row["example"]):
            return "expected a technical specification"
    if found and row["field"] in ("image", "spec_sheet") and not link(row["example"]):
        return "missing extracted asset URL"
    if (
        found
        and row["source"] == "page"
        and row["field"] in ("image", "spec_sheet")
        and row["example"] == row["evidence_url"]
    ):
        return "product page used as asset"
    if not found and row["example"]:
        return "example contradicts zero found"
    status = row["verdict"]
    if status in ("click_only", "shared_link", "blocked", "inconclusive"):
        if status in ("click_only", "shared_link") and not sampled:
            return "missing sample"
        if not row["reason"]:
            return "explain exception"
        if status in ("blocked", "inconclusive"):
            return "unresolved"
    else:
        if not sampled:
            expected = "no_document" if row["source"] == "pdf" else "inconclusive"
        elif not found:
            expected = "never" if selected or sampled >= 30 else "inconclusive"
        else:
            expected = "provides" if found * 5 >= sampled * 4 else "sometimes"
        if expected == "inconclusive" or status != expected:
            return f"expected {expected}"
    if (not found or found < sampled) and not row["reason"]:
        return "explain missing values"
    return ""


def render(out):
    records = {}
    errors = []
    for raw in read(out / "fields.csv"):
        row = {k: (raw.get(k) or "").strip() for k in COLUMNS}
        pair = row["field"], row["source"]
        if pair in records:
            errors.append(f"duplicate {pair}")
        records[pair] = row
    routes = {}
    for r in read(out / "source-map.csv"):
        if (r.get("source") or "").strip() and link(r.get("evidence_url") or ""):
            routes.setdefault(r.get("field"), []).append(r["source"].strip().lower())
    lines = [
        "# Product discovery checklist",
        "",
        "Checked means the evidence was recorded. Counts are separate by source.",
        "",
    ]
    selected = []
    try:
        urls = inventory(out)
        selected = product_sample(urls)
        path = out / "sample.txt"
        if not path.is_file() or path.read_text().splitlines() != selected:
            errors.append("missing or stale sample.txt — run discovery_report.py sample")
        digest = hashlib.sha256("\n".join(selected).encode()).hexdigest()
        lines.extend([f"Sample · {len(selected)} of {len(urls)} products · SHA256 {digest}", ""])
    except ValueError as error:
        errors.append(str(error))
    for key, label in FIELDS.items():
        lines.extend([f"## {label} (`{key}`)", ""])
        positive = False
        for source in ("page", "pdf"):
            r = records.get((key, source))
            problem = validate(r, selected) if r else "not checked"
            if not problem and int(r["found"]):
                positive = True
            if problem:
                errors.append(f"{key} {source} {problem}")
            text = f"- [{' ' if problem else 'x'}] {source.upper()}"
            if r and any(r[col] for col in COLUMNS[2:]):
                text += f" — {r['found']}/{r['sampled']} found · {r['verdict']}"
                for col in ("example", "evidence_url", "reason"):
                    if r[col]:
                        text += " · " + " ".join(r[col].split())
            if not problem:
                text += f" · {int(r['sampled']) - int(r['found'])} missing"
            if problem:
                text += f" · OPEN — {problem}"
            lines.append(text)
        sources = routes.get(key, [])
        if not sources or (
            positive and all(s in ("none", "not published", "n/a") for s in sources)
        ):
            errors.append(f"{key} missing source map evidence")
            lines.append("- [ ] OPEN — missing source map evidence")
        lines.append("")
    if errors:
        lines.extend(["## Open checks", ""] + ["- " + e for e in errors])
    return "\n".join(lines).rstrip() + "\n", errors


def check(out):
    text, errors = render(out)
    if errors:
        return errors[0]
    path = out / "field-report.md"
    if not path.exists() or path.read_text() != text:
        return "missing or stale field-report.md"
    return ""


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("init", "sample", "report"):
        sys.exit("usage: discovery_report.py init|sample|report <manufacturer workspace>")
    out = Path(sys.argv[2]) / "00_worth/output"
    if sys.argv[1] == "sample":
        try:
            print(out / "sample.txt", len(sample(out)), "products")
        except ValueError as error:
            sys.exit(str(error))
        sys.exit(0)
    if sys.argv[1] == "init":
        init(out)
    report, errors = render(out)
    (out / "field-report.md").write_text(report)
    print(out / "field-report.md", len(errors), "open checks")
    sys.exit(int(bool(errors) and sys.argv[1] == "report"))
