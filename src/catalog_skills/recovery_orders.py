"""Turn captured publisher stock tables and reviewed orders into scoped evidence."""

import csv
import hashlib
import json
import re
from collections import defaultdict
from urllib.parse import unquote, urljoin, urlsplit

from bs4 import BeautifulSoup

from .import_readiness import order_code

_CATALOG_NUMBER = re.compile(r"[A-Za-z0-9][A-Za-z0-9./+_' -]{0,95}\Z")
_STOCK_HEADING = re.compile(
    r"^(?:stock catalog numbers|catalog numbers|order codes"
    r"|orderable variants|in-stock products)\b",
    re.IGNORECASE,
)
_CODE_LABELS = {
    "sku",
    "catalog number",
    "catalog no.",
    "part number",
    "part no.",
    "order code",
    "stock catalog number",
}


def _identity(value):
    return (value or "").strip().casefold()


def _publisher_url(url):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Use a public HTTPS publisher URL")
    return parsed


def _field(row, name):
    value = row.get(name)
    return value.get("value") if isinstance(value, dict) else value


def _family_ids(row, name):
    value = _field(row, name)
    values = value if isinstance(value, list) else [value]
    return {str(item) for item in values if item is not None}


def _json_stock(payload, family_id, family_path, fields):
    code_field, family_field, url_field = fields
    if isinstance(payload, dict):
        page = payload.get("meta", {}).get("page")
        items = payload.get("results", payload.get("items"))
    else:
        page, items = None, payload
    if not isinstance(items, list) or not items:
        raise ValueError("Stock capture has no rows")
    if family_id is None:
        path_tokens = set(unquote(family_path).split("/"))
        candidates = path_tokens & _family_ids(items[0], family_field)
        if len(candidates) != 1:
            raise ValueError("Provide --family-id from the publisher page for JSON captures")
        family_id = candidates.pop()
    rows = []
    for item in items:
        if family_id not in _family_ids(item, family_field):
            raise ValueError("Stock response contains a row outside the requested family")
        # Do not fall back to product IDs or invent variant URLs.
        rows.append((_field(item, code_field), _field(item, url_field)))
    pagination = (page["current"], page["total_pages"], page["total_results"]) if page else None
    return rows, pagination, family_id


def _scope(url):
    parts = _publisher_url(url)
    return parts.hostname.removeprefix("www."), parts.path.rstrip("/")


def _html_stock(html, table_heading, family_url):
    soup = BeautifulSoup(html, "html.parser")
    canonical = soup.find("link", rel="canonical", href=True)
    if canonical and _scope(urljoin(family_url, canonical["href"])) != _scope(family_url):
        raise ValueError("The rendered capture's canonical URL points to a different product")
    for table in soup.find_all("table"):
        caption = table.find("caption")
        heading = table.find_previous(re.compile(r"^h[1-6]$"))
        label = caption or heading
        if label is None:
            continue
        label_text = label.get_text(" ", strip=True)
        matches = (
            label_text.casefold() == table_heading.casefold()
            if table_heading
            else _STOCK_HEADING.match(label_text)
        )
        if not matches:
            continue
        header = table.find("tr")
        if header is None:
            continue
        columns = [cell.get_text(" ", strip=True).casefold() for cell in header.find_all("th")]
        index = next((i for i, name in enumerate(columns) if name in _CODE_LABELS), None)
        if index is None:
            continue
        for row in table.find_all("tr"):
            cells = row.find_all("td", recursive=False)
            if len(cells) > index:
                cell = cells[index]
                link = cell.find("a", href=True)
                yield cell.get_text(" ", strip=True), link["href"] if link else None


def publisher_stock(
    captures,
    family_url,
    *,
    expected_count=None,
    family_id=None,
    code_field="displayed_order_code",
    family_field="family_id",
    url_field="url",
    table_heading=None,
):
    family = _publisher_url(family_url)
    fields = code_field, family_field, url_field
    rows = defaultdict(dict)
    pagination = []
    rejected = 0
    seen_captures = set()
    for capture in captures:
        payload = capture.read_bytes()
        digest = hashlib.sha256(payload).hexdigest()
        if digest in seen_captures:
            continue
        seen_captures.add(digest)
        if capture.suffix.casefold() == ".json":
            entries, page, family_id = _json_stock(
                json.loads(payload), family_id, family.path, fields
            )
            if page:
                pagination.append(page)
            locator = f"publisher order field: {code_field}"
        else:
            entries = _html_stock(payload, table_heading, family_url)
            locator = table_heading or "publisher stock table"
        for printed, href in entries:
            code = order_code(printed) if isinstance(printed, str) else None
            if not code or not _CATALOG_NUMBER.fullmatch(code):
                rejected += 1
                continue
            url = urljoin(family_url, href) if href else None
            if url:
                try:
                    destination = _publisher_url(url)
                except ValueError:
                    rejected += 1
                    continue
                if destination.hostname.removeprefix("www.") != family.hostname.removeprefix(
                    "www."
                ):
                    rejected += 1
                    continue
            rows[_identity(code)][url or family_url] = {
                "code": code,
                "publisher_page_url": family_url,
                "source_url": url or family_url,
                "capture_sha256": digest,
                "quote": printed,
                "locator": locator,
                "status": "review_required",
            }
    accepted, held = [], []
    for options in rows.values():
        if len(options) == 1:
            accepted.extend(options.values())
        else:
            held.extend({**row, "reason": "conflicting_stock_urls"} for row in options.values())
    pages_complete = True
    if pagination:
        _, total_pages, total = pagination[0]
        if len({(pages, count) for _, pages, count in pagination}) != 1:
            raise ValueError("Stock captures disagree about pagination totals")
        pages_complete = (
            sorted(current for current, _, _ in pagination) == list(range(1, len(pagination) + 1))
            and len(pagination) == total_pages
        )
        if expected_count is not None and total != expected_count:
            raise ValueError("Expected stock count disagrees with captured publisher total")
        expected_count = total
    complete = expected_count is not None and pages_complete and len(accepted) == expected_count
    return {
        "expected_count": expected_count,
        "captured_count": len(accepted),
        "complete": complete and not held and not rejected,
        "candidates": accepted,
        "held": held,
        "invalid_rows": rejected,
    }


def reconcile_orders(candidates, reviewed_orders=None):
    """Use exact issuer/code review to resolve ambiguous identities, never fuzzy merges."""
    approved = defaultdict(set)
    if reviewed_orders is not None:
        with reviewed_orders.open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                if row["evidence"].strip():
                    approved[_identity(row["manufacturer"]), _identity(row["code"])].add(
                        (_identity(row["brand"]), row["source_key"].strip())
                    )
    groups = defaultdict(list)
    ready, held = [], []
    for row in candidates:
        if not (order_code(row.get("code")) and row.get("manufacturer") and row.get("source_key")):
            held.append({**row, "reason": "missing_order_identity"})
            continue
        groups[_identity(row["manufacturer"]), _identity(row["code"])].append(row)
    for identity, rows in groups.items():
        owners = defaultdict(list)
        for row in rows:
            owners[_identity(row.get("brand")), row["source_key"]].append(row)
        approved_owners = owners.keys() & approved[identity]
        if len(owners) == 1:
            selected = next(iter(owners))
        elif len(approved[identity]) == len(approved_owners) == 1:
            selected = next(iter(approved_owners))
        else:
            held.extend({**row, "reason": "conflicting_order_owners"} for row in rows)
            continue
        for owner, evidence in owners.items():
            if owner == selected:
                ready.append({**evidence[0], "evidence_rows": len(evidence)})
            else:
                held.extend({**row, "reason": "different_reviewed_owner"} for row in evidence)
    return {"reconciled": ready, "held": held}
