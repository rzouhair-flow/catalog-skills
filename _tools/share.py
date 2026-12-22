"""Offline catalog handoff commands. Run from repository root."""

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

if __package__:
    from . import gate
else:
    import gate

DATA = Path("deliverables")
SUMMARY = DATA / "SUMMARY.md"
csv.field_size_limit(sys.maxsize)


def status():
    for root in (Path("manufacturers"), Path("runs")):
        for job in sorted(root.glob("*")):
            if not job.is_dir() or job.name.startswith(("_", ".")):
                continue
            stages = gate.stages(job)
            for stage in stages:
                result = gate.verdict(stage)
                if not gate.passed(result):
                    print(stage, result)
                    break
            else:
                print(job, "passed" if stages else "no numbered checks")
    for path in [DATA / "INGEST-LOG.md", *sorted(DATA.glob("*/CARD.md"))]:
        print(path, path.read_text(), sep="\n")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        if path.suffix == ".jsonl":
            yield from (json.loads(line) for line in f if line.strip())
        else:
            yield from csv.DictReader(f, delimiter="\t" if path.suffix == ".tsv" else ",")


def check(product, field):
    hits = 0
    for path in sorted(DATA.rglob("*")):
        if path.suffix not in {".csv", ".tsv", ".jsonl"} or path.is_symlink():
            continue
        for row in rows(path):
            if str(row.get("product_id")) != product:
                continue
            key = {"etim_features_json": "features"}.get(field, field)
            if row.get("field") == field or row.get(key):
                hits += 1
                print(path, row.get("reason") or row.get("batch") or "local evidence")
                break
    print(hits, "matching files. Live state unknown. Check archives and export before scraping.")


def review(folder):
    expected = Counter()
    for row in rows(folder / "values.csv"):
        value = row["value"]
        if row["field"] == "specs":
            value = json.dumps(json.loads(value), sort_keys=True)
        expected[row["tier"], row["product_id"], row["field"], value] += 1
    sent = {(r["product_id"], r["field"]) for p in DATA.rglob("sent.tsv") for r in rows(p)}
    files = [folder / "manifest.csv"]
    count = 0
    for batch in rows(files[0]):
        route = batch["route"]
        name = batch["file"]
        if not re.fullmatch(r"[\w-]+\.json", name) or route not in (
            "field-fill",
            "link-fill",
            "specs-fill",
        ):
            raise ValueError("invalid batch")
        path = folder / "batches" / name
        raw = path.read_bytes()
        if hashlib.sha1(raw, usedforsecurity=False).hexdigest() != batch["sha1"] or path in files:
            raise ValueError(name)
        payload = json.loads(raw)
        key = {"field-fill": "values", "link-fill": "links", "specs-fill": "items"}[route]
        if set(payload) != {key} or not 0 < len(payload[key]) == int(batch["n"]) <= 4000:
            raise ValueError(name)
        for item in payload[key]:
            pid = str(item["product_id"])
            if key == "items":
                field = "specs"
                value = json.dumps(item["specs"], sort_keys=True)
                keys = {"product_id", "specs"}
            else:
                field = item["field"]
                col = "url" if key == "links" else "value"
                value = item[col]
                keys = {"product_id", "field", col}
                allowed = {"spec_sheet_pdf_url"} if key == "links" else {"description", "image_url"}
                if field not in allowed:
                    raise ValueError(field)
            if set(item) != keys or (pid, field) in sent:
                raise ValueError(f"unexpected or previously sent {pid} {field}")
            expected[batch["tier"], pid, field, value] -= 1
            count += 1
        files.append(path)
    if not count or any(expected.values()):
        raise ValueError("approved values mismatch")
    print("Dry run", len(files) - 1, "batches", count, "items")
    return files


def pack(files, mode):
    files = [SUMMARY, *files]
    contents = {}
    for path in files:
        if path.resolve() != path.absolute() or not path.is_relative_to(DATA) or path in contents:
            raise ValueError(path)
        if (
            mode == "pack"
            and path != SUMMARY
            and (
                len(path.parts) != 3
                or not (path.parent / "CARD.md").is_file()
                or path.parent.name in {"raw", "cache", "ingest-ledger"}
                or not re.fullmatch(r"\d{4}-\d\d-\d\d-[\w.-]+\.(csv|jsonl)", path.name)
            )
        ):
            raise ValueError(path)
        raw = path.read_bytes()
        if re.search(
            rb"(?i)bearer\s+\S+|private key-----|://[^/\s]+@|"
            rb"(?:token|signature|password|secret|api[_-]?key|credential|sig)[\"' ]*[:=]|"
            rb"sk-[\w-]{25,}",
            raw,
        ):
            raise ValueError(f"possible secret in {path}")
        contents[path] = raw
    contents[Path("README.md")] = (
        f"Offline {mode}. SUMMARY.md gives context. Verify SHA256SUMS. No sending.\n".encode()
    )
    out = Path("runs") / datetime.now(UTC).strftime(f"{mode}-%Y-%m-%d-%H%M%S.zip")
    out.parent.mkdir(exist_ok=True)
    with ZipFile(out, "x", ZIP_DEFLATED) as z:
        sums = []
        for path, data in contents.items():
            z.writestr(str(path), data)
            sums.append(f"{hashlib.sha256(data).hexdigest()}  {path}\n")
        z.writestr("SHA256SUMS", "".join(sums))
    print(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("status")
    lookup = sub.add_parser("check")
    lookup.add_argument("product")
    lookup.add_argument("field")
    sub.add_parser("pack").add_argument("files", nargs="+", type=Path)
    sub.add_parser("ingest").add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.mode == "status":
        status()
    elif args.mode == "check":
        check(args.product, args.field)
    elif args.mode == "pack":
        pack(args.files, args.mode)
    else:
        if not re.fullmatch(
            r"deliverables/gap-fill/\d{4}-\d\d-\d\d-ready-to-send/held-values", str(args.folder)
        ):
            parser.error("select dated ready-to-send/held-values")
        pack(review(args.folder), args.mode)
