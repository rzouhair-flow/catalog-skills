"""Family pages and their children, three kinds, no model and no composed codes.

- listed:       the family page lists its parts (table, spec-table, child links):
                family_explode.page_parts
- pdf_listed:   the family sheet's ordering table prints each orderable code on a row
- configurable: the family sheet gives a part-code grammar (segments + options, an
                example code) instead of a list. Children are REAL codes that fit the
                grammar (Catalog SKUs, catalog rows); the grammar is never used to
                invent codes.

A part points back to its parent through a spec row (Series, Product Family, ...).
"""

from __future__ import annotations

import re
from typing import Any

_ORDER_HEAD = re.compile(r"ORDERING (INFORMATION|GUIDE|DATA|CODE)|HOW TO ORDER|PART (CODE|NUMBER) "
                         r"(LOGIC|BUILDER|SYSTEM|KEY)|CATALOG(UE)? NUMBER (LOGIC|SYSTEM|KEY)|"
                         r"ORDER(ING)? CODE", re.I)
_EXAMPLE = re.compile(r"EXAMPLE(?: CODE| PART(?: NUMBER)?| CAT(?:ALOG)?(?: NUMBER| NO\.?)?)?"
                      r"\s*[:=]\s*([A-Z0-9][A-Z0-9\-/.]{2,})", re.I)
_CODE = re.compile(r"^(?=.*\d)[A-Z0-9][A-Z0-9\-/.]{3,}$")
_PARENT_LABEL = re.compile(r"^(series|product (family|line|series)|family|collection|"
                           r"product group|range)$", re.I)


def _split_cols(line: str) -> list[tuple[int, str]]:
    out, pos = [], 0
    for part in re.split(r"( {2,})", line):
        if part.strip() and not part.startswith("  "):
            out.append((pos, part.strip()))
        pos += len(part)
    return out


def ordering_grammar(page_texts: list[str], source: str = "") -> dict[str, Any] | None:
    """The part-code grammar printed under an ordering heading: segment names (a header
    row of 3+ columns), the values shown under each, and the example code."""
    for n, text in enumerate(page_texts, start=1):
        lines = text.splitlines()
        heads = [i for i, ln in enumerate(lines) if _ORDER_HEAD.search(ln)]
        for h in heads:
            block = lines[h: h + 40]
            example = next((m.group(1) for ln in block if (m := _EXAMPLE.search(ln))), "")
            header_i = next((i for i, ln in enumerate(block)
                             if len(cols := _split_cols(ln)) >= 3
                             and all(re.fullmatch(r"[A-Za-z()/ &.-]+", c) for _, c in cols)), None)
            if header_i is None:
                continue
            header = _split_cols(block[header_i])
            segs: list[dict[str, Any]] = [{"name": name.title(), "values": [], "at": at}
                                          for at, name in header]
            rows = 0
            for ln in block[header_i + 1:]:
                cells = _split_cols(ln)
                if len(cells) < 2 or _EXAMPLE.search(ln) or _ORDER_HEAD.search(ln):
                    if rows:
                        break
                    continue
                rows += 1
                filled = set()
                for at, val in cells:
                    seg = min(segs, key=lambda s: abs(s["at"] - at))
                    filled.add(seg["name"])
                    if val not in seg["values"]:
                        seg["values"].append(val)
                for seg in segs:  # a column some row leaves blank is optional
                    seg["blank"] = seg.get("blank", False) or seg["name"] not in filled
            if not rows:
                continue
            for s in segs:
                s["optional"] = ("OPTION" in s["name"].upper() or not s["values"]
                                 or s.pop("blank", False))
                s.pop("at")
                s.pop("blank", None)
            return {"kind": "configurable", "segments": segs, "example": example,
                    "rows_seen": rows, "source": f"{source}#page={n}" if source else f"page {n}",
                    "complete": False,  # values are those printed; a code-logic sheet may add more
                    }
    return None


_CODE_COL = re.compile(r"(STD\.? )?CAT(ALOGUE|ALOG)?\.? ?(NO\.?|NUMBER|#|REF)|PART (NO\.?|NUMBER)|"
                       r"ORDER(ING)? (NO\.?|NUMBER)|MODEL (NO\.?|NUMBER)", re.I)
_SUFFIX = re.compile(r"^\s*(/[A-Z0-9]{1,6})\s{2,}(\S.*?)(?:\s{3,}(/[A-Z0-9]{1,6})\s{2,}(\S.*))?$")


def listed_codes(page_texts: list[str]) -> list[str]:
    """Codes printed one per row under an ordering heading or a code column header
    ('STD. CAT NO.', 'Part No.') : pdf_listed families."""
    out: list[str] = []
    for text in page_texts:
        lines = text.splitlines()
        for h in [i for i, ln in enumerate(lines) if _ORDER_HEAD.search(ln)
                  or _CODE_COL.search(ln)]:
            col = (m.start() if (m := _CODE_COL.search(lines[h])) else None)
            for ln in lines[h + 1: h + 80]:
                cells = _split_cols(ln)
                if not cells:
                    continue
                at, first = cells[0]
                first = first.split()[0]
                if col is not None and abs(at - col) > 12:
                    continue
                if _CODE.match(first) and first not in out:
                    out.append(first)
    return out if len(out) >= 2 else []


def suffix_options(page_texts: list[str]) -> list[dict[str, str]]:
    """Option suffixes printed as '/M25   M25 cable entries' (added to a listed code)."""
    out: dict[str, str] = {}
    for text in page_texts:
        for ln in text.splitlines():
            if m := _SUFFIX.match(ln):
                out.setdefault(m.group(1), m.group(2).strip())
                if m.group(3):
                    out.setdefault(m.group(3), (m.group(4) or "").strip())
    def clean(v: str) -> str:  # wrapped two-column text is dropped, not guessed
        return "" if (v.startswith("/") or "  " in v or v.count("(") != v.count(")")
                      or len(v) < 4) else v
    return [{"suffix": k, "meaning": clean(v)} for k, v in out.items()]


def grammar_regex(g: dict[str, Any]) -> re.Pattern[str]:
    parts = []
    for s in g["segments"]:
        vals = sorted((re.escape(v.replace(" ", "")) for v in s["values"]), key=len, reverse=True)
        if not vals:
            continue
        alt = "(?:" + "|".join(vals) + ")"
        parts.append(alt + "?" if s["optional"] else alt)
    return re.compile("^" + "".join(parts) + "$", re.I)


def match_codes(g: dict[str, Any], codes: list[str]) -> list[dict[str, str]]:
    """Real codes that fit the grammar. `full`: every segment matches printed values.
    `prefix`: only the first (type) segment matches: the code belongs to the family but
    uses an option the sheet did not print; review before linking."""
    full = grammar_regex(g)
    first = [v.replace(" ", "").upper() for v in g["segments"][0]["values"]]
    out = []
    for c in codes:
        k = c.replace(" ", "").upper()
        if full.match(k):
            out.append({"code": c, "match": "full"})
        elif any(k.startswith(v) for v in first if v):
            out.append({"code": c, "match": "prefix"})
    return out


def parent_from_specs(specs: list[list[str]]) -> str:
    """A part's family name from its spec rows (Series, Product Family, ...)."""
    for pair in specs or []:
        if len(pair) == 2 and _PARENT_LABEL.match(pair[0].strip()):
            return pair[1].strip()
    return ""


def classify_family(page_html: str, url: str, sheet_texts: list[str], sheet_url: str = ""
                    ) -> dict[str, Any] | None:
    """listed (page) > pdf_listed (sheet rows) > configurable (sheet grammar)."""
    from .family_explode import page_parts
    how, parts = page_parts(page_html, url)
    if len(parts) >= 2:
        return {"kind": "listed", "how": how,
                "children": [{"code": p["catalog_number"], "url": p.get("part_url", "")}
                             for p in parts]}
    if g := ordering_grammar(sheet_texts, sheet_url):
        return g
    if codes := listed_codes(sheet_texts):
        return {"kind": "pdf_listed", "children": [{"code": c} for c in codes],
                "options": suffix_options(sheet_texts), "source": sheet_url}
    return None
