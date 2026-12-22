"""Check archived evidence before projecting a quote-ready row."""

import json
import re
from collections import defaultdict


def records(archive, name):
    with archive.open(name) as stream:
        return list(map(json.loads, stream))


def order_code(value):
    code = (value or "").strip()
    if code.casefold() in {"", "-", "copy", "download", "n/a", "none", "submittal", "unknown"}:
        return None
    return code


def _prints_code(code, excerpts):
    literal = rf"(?<![\w./-]){re.escape(code)}(?![\w./-])"
    if code.isdecimal():
        label = r"\b(?:sku|model|(?:part|catalog|order)\s+(?:number|no\.?))\s*[:#]?\s*"
        literal = label + literal
    return any(re.search(literal, excerpt, re.IGNORECASE) for excerpt in excerpts)


class ImportEvidence:
    def __init__(self, archive):
        paths = set(archive.namelist())
        self.sheets = defaultdict(set)
        self.images = set()
        self.pdf_text = defaultdict(list)
        self.non_spec_pdfs = set()
        for receipt in records(archive, "documents.jsonl"):
            if (
                receipt.get("kind") == "spec_sheet"
                and receipt.get("status") == "saved"
                and receipt.get("http_status") in (200, "200")
                and (receipt.get("content_type") or "").split(";")[0].lower() == "application/pdf"
                and receipt.get("file") in paths
                and receipt.get("sha256")
            ):
                self.sheets[receipt["source_key"], receipt["source_url"]].add(receipt["sha256"])
        for receipt in records(archive, "product-images.jsonl"):
            if (
                receipt.get("status") == "saved"
                and receipt.get("file") in paths
                and receipt.get("sha256")
                and (receipt.get("width") or 0) > 0
                and (receipt.get("height") or 0) > 0
            ):
                self.images.add((receipt["source_key"], receipt["source_url"]))
        sheet_hashes = {digest for digests in self.sheets.values() for digest in digests}
        for filename, field in (
            ("document-first-pages.jsonl", "text"),
            ("document-full-text.jsonl", "extracted_text"),
        ):
            if filename not in paths:
                continue
            for receipt in records(archive, filename):
                digest = receipt.get("sha256")
                excerpt = receipt.get(field)
                if digest not in sheet_hashes or not excerpt:
                    continue
                self.pdf_text[digest].append(excerpt)
                if field == "text" and re.search(
                    r"(?im)^\s*(?:UL\s+)?"
                    r"(?:certificate of compliance|installation (?:guide|instructions))\b",
                    "\n".join(excerpt.strip().splitlines()[:8]),
                ):
                    self.non_spec_pdfs.add(digest)

    def has_spec_sheet(self, source_keys, url, code):
        return any(
            digest not in self.non_spec_pdfs and _prints_code(code, self.pdf_text[digest])
            for key in source_keys
            for digest in self.sheets.get((key, url), ())
        )

    def has_image(self, source_keys, url):
        return any((key, url) in self.images for key in source_keys)
