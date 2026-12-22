"""Verify literal product codes against already stored text and table rows."""

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from .spec_resolve import match_page, usable_key

_COMPATIBILITY = re.compile(r"\b(?:compatible|fits|for use with|replacement for)\b", re.I)
_CONFIGURATION_PLACEHOLDER = re.compile(r"(?:^|[-./\s])X{2,}(?:$|[-./\s])", re.I)
_ADJACENT_MEASUREMENT = re.compile(r"\s+\d+\.\d+(?:\s|$)")


def _literal(code: str) -> re.Pattern:
    return re.compile(
        r"(?<![a-z0-9])(?<![a-z0-9][-./])"
        + re.escape(code)
        + r"(?![a-z0-9]|[-./][a-z0-9])",
        re.I,
    )


def stored_verdict(code: str, document: dict[str, Any]) -> dict[str, Any]:
    """Keep source text verbatim. Report first-page numbers only when known."""
    texts = [
        (key, document.get(key) or "") for key in ("extracted_text", "first_page_text")
    ]
    tables = document.get("extracted_tables_json") or []
    if not any(text.strip() for _, text in texts) and not tables:
        return {"verdict": "no_text"}
    if not usable_key(code):
        return {"verdict": "no_usable_code"}
    if _CONFIGURATION_PLACEHOLDER.search(code):
        return {"verdict": "configuration_placeholder"}
    if re.fullmatch(r"\d+(?:\s+\d+)+", code) or _ADJACENT_MEASUREMENT.search(code):
        return {"verdict": "possible_joined_table_cells"}
    literal = _literal(code)
    mention: dict[str, Any] = {}
    url = document.get("source_url") or ""
    for key, text in texts:
        for page, segment in enumerate(text.split("\f"), 1):
            matches = [line.strip() for line in segment.splitlines() if literal.search(line)]
            if not matches:
                continue
            location = {"source_field": key}
            if key == "first_page_text" or "\f" in text:
                location["page"] = page
            mention = mention or {**location, "evidence_quote": matches[0]}
            hit = match_page(segment, [code], code, url, page)
            if not hit or hit.kind != "exact_row" or hit.flags or not literal.search(hit.line):
                continue
            for line in matches:
                if hit.line in " ".join(line.upper().split()) and not _COMPATIBILITY.search(line):
                    return {"verdict": "verified", **location, "evidence_quote": line}
    for table in tables:
        for row in table.get("rows") or []:
            cells = [str(cell).strip() for cell in row.values() if cell is not None]
            if not any(literal.search(cell) for cell in cells):
                continue
            location = {"source_field": "extracted_tables_json", "page": table.get("page"),
                        "table_index": table.get("table_index"), "evidence_cells": row}
            mention = mention or location
            line = " | ".join(cells)
            hit = match_page(line, [code], code, url, table.get("page") or 1)
            if (hit and hit.kind == "exact_row" and not hit.flags
                    and literal.search(hit.line) and not _COMPATIBILITY.search(line)):
                return {"verdict": "verified", **location}
    return {"verdict": "mention_only", **mention} if mention else {"verdict": "code_not_found"}


def verify_stored(input_file: Path, output: Path) -> dict:
    payload = json.loads(input_file.read_text())
    documents = {doc["document_id"]: doc for doc in payload["documents"]}
    results = []
    for association in payload["associations"]:
        document = documents.get(association.get("document_id"))
        code = str(association.get("sku") or association.get("factory_part_number") or "").strip()
        evidence = stored_verdict(code, document) if document else {"verdict": "no_document"}
        results.append({**association, "lookup_code": code,
                        "source_url": document.get("source_url") if document else None, **evidence})
    summary = {"associations": len(results),
               "by_verdict": dict(Counter(row["verdict"] for row in results))}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"summary": summary, "results": results}, indent=2))
    return summary
