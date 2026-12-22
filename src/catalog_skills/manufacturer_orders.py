"""Manufacturer-specific catalog order evidence used by the shared scraper."""

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit, urlunsplit

from bs4 import BeautifulSoup

ANP = "ANP Lighting"
EVERGREEN = "Evergreen Lighting"
ELITE = "Elite Hospitality"
MAXILUME = "Maxilume"
ANP_INDEX = "https://anplighting.com/products/"
CONFIG_CODE = re.compile(r"[A-Z0-9][A-Z0-9.']*(?:-[A-Z0-9][A-Z0-9.']*)+")
QUICK_SHIP = re.compile(r"_?(Q-[A-Z0-9.]+(?:-[A-Z0-9.]+){1,})")
DOC_SUFFIX = re.compile(r"-(?:R(?:-\d+)?|REV\d*|SPEC|MIN|RENDER(?:ING)?|POST|FRONT|DETAIL)$")
COMPONENT = re.compile(
    r"-(?:CANOPY|FIREPLATE|BRACKET|PLATE|TUBE|SPACER|SCREW|NIPPLE|GASKET|DETAIL)$"
)
ORDER_FIELD = re.compile(r"\b(?:Catalog|Part|Order)\s+(?:Number|No\.)\s*:", re.I)
SAMPLE = re.compile(r"\b(?:sample|example|illustration|placeholder)\b", re.I)
PLACEHOLDER = re.compile(r"(?:^|-)(?:X{2,}|TBD|ANY)(?:-|$)", re.I)
ELITE_CODE = re.compile(r"ECH-[A-Z0-9]+(?:-[A-Z0-9]+)*")
EVERGREEN_LABEL = re.compile(r"Product Number\s*:?\s*([A-Z0-9][A-Z0-9.'-]+)", re.I)
MAXILUME_CATEGORY = "https://iuseelite.com/product-category/maxilume"
STOCK_LABEL = "Fixtures available for Quick Shipping"
STOCK_ROW = re.compile(r"([A-Z0-9][A-Z0-9./+_-]*?)\s+[\u2013\u2014-]\s+Up to\s+([0-9,]+)")
STOREFRONT_HASH = re.compile(r"[a-f0-9]{12}(?:-[0-9]+)*", re.I)


@dataclass(frozen=True)
class Recipe:
    key: str
    manufacturer: str
    host: str
    version: int = 1

    def matches(self, product):
        host = urlsplit(product.get("product_url") or "").hostname or ""
        return (
            product["manufacturer_name"] == self.manufacturer
            and host.removeprefix("www.") == self.host
        )


RECIPES = {
    recipe.key: recipe
    for recipe in (
        Recipe("anp", ANP, "anplighting.com"),
        Recipe("evergreen", EVERGREEN, "evergreenlighting.com"),
        Recipe("elite-hospitality", ELITE, "iuseelite.com"),
        Recipe("maxilume", MAXILUME, "iuseelite.com"),
    )
}


def normalized_url(url):
    value = urlsplit(url)
    return urlunsplit(("https", value.netloc.casefold(), value.path.rstrip("/"), value.query, ""))


def document_code(code):
    # The publisher sometimes omits inch marks from its URL and model heading.
    return code.translate(str.maketrans("", "", '"“”″')).strip().upper()


def title_codes(lines):
    """Only layout columns in title zones qualify, never descriptive or BOM lines."""
    for index, line in enumerate(lines[:100], 1):
        if index > 15 and "MFG APPR." not in line and "DWG NO." not in line:
            continue
        for cell in re.split(r"\s{2,}", line.strip()):
            code = document_code(cell)
            if CONFIG_CODE.fullmatch(code) and re.search(r"[A-Z]", code) and re.search(r"\d", code):
                yield code, cell, index


def pdf_evidence(doc, quote, line):
    base = normalized_url(doc["source_url"])
    return {
        "source_url": f"{base}#page=1",
        "source_page": 1,
        "source_line": line,
        "source_sha256": doc["sha256"],
        "source_document_kind": doc["kind"],
        "source_document_url": doc["source_url"],
        **({"spec_sheet_pdf_url": base} if doc["kind"] == "spec_sheet" else {}),
        "quote": quote,
        "locator": f"page 1, line {line}",
    }


def anp_index(html):
    index = BeautifulSoup(html, "html.parser")
    cards = {}
    for heading in index.select(".product-content h2 > a[href]"):
        label = heading.get_text(" ", strip=True)
        match = QUICK_SHIP.fullmatch(label)
        if not match:
            continue
        links = heading.find_parent(class_="product-content").select("a.spec-sheet[href]")
        cards[normalized_url(heading["href"])] = (
            label,
            match.group(1),
            {normalized_url(link["href"]) for link in links},
        )
    return cards


def recover_anp(product, docs, pages, index):
    page_url = normalized_url(product["product_url"])
    entry = index.get(page_url)
    if not entry:
        return []
    label, code, sheet_urls = entry
    if label != product["product_name"]:
        return []
    for doc in docs:
        if normalized_url(doc["source_url"]) not in sheet_urls:
            continue
        lines = pages.get(doc["sha256"], [])
        for index, line in enumerate(lines[:17], 1):
            quote = line.strip()
            if quote == f"Specifications {code}":
                return [
                    {
                        "source_key": product["source_key"],
                        "code": code,
                        "scope": "product",
                        "method": "publisher_configuration",
                        "identity_label": label,
                        "publisher_listing_url": ANP_INDEX,
                        "publisher_page_url": page_url,
                        **pdf_evidence(doc, quote, index),
                    }
                ]
    return []


def recover_evergreen(product, docs, pages):
    title = product["product_name"].strip()
    project = re.fullmatch(r"\d{4,7}", title)
    title_code = document_code(title)
    if not project and not CONFIG_CODE.fullmatch(title_code):
        return []
    matches = {}
    for doc in docs:
        raw_stem = Path(unquote(urlsplit(doc["source_url"]).path)).stem
        if project and not raw_stem.startswith(title + "-"):
            continue
        # A paired document might use -R while its printed fixture code is the same.
        expected = title_code
        if project:
            expected = DOC_SUFFIX.sub("", document_code(raw_stem[len(title) + 1 :]))
        if COMPONENT.search(expected):
            continue
        for code, quote, line in title_codes(pages.get(doc["sha256"], [])):
            if expected != code:
                continue
            evidence = pdf_evidence(doc, quote, line)
            if not project:
                evidence.update(
                    source_url=normalized_url(product["product_url"]),
                    quote=title,
                    locator="product heading and matching fixture PDF title block",
                    pdf_quote=quote,
                    pdf_line=line,
                )
            elif quote != code:
                # Preserve the exact complete characters published in the assembly title.
                continue
            row = {
                "source_key": product["source_key"],
                "code": code if project else title,
                "scope": "variant" if project else "product",
                "method": "publisher_configuration",
                "identity_label": title,
                "publisher_page_url": normalized_url(product["product_url"]),
                **evidence,
            }
            candidate = (
                doc["kind"] == "spec_sheet",
                raw_stem.upper().endswith("-" + code) or raw_stem.upper() == code,
                -line,
            )
            if code not in matches or candidate > matches[code][0]:
                matches[code] = (candidate, row)
    if project and len(matches) > 1:
        # Require a human or explicit ordering data to split conflicting drawing codes.
        return []
    return [row for _, row in matches.values()]


def exact_elite_model(product, part, docs, pages):
    """Require the order index, manufacturer page and linked technical sheet to agree."""
    code = product.get("model_number") or ""
    if not (
        part
        and ELITE_CODE.fullmatch(code)
        and code == product["product_name"] == part["code"]
        and code.casefold() == urlsplit(product["product_url"]).path.rstrip("/").rsplit("/", 1)[-1]
        and part["quote"] == f"{code} Elite {code}"
        and urlsplit(part["source_url"]).netloc == "kkmsolutions.com"
        and urlsplit(part["source_url"]).path.startswith("/brand/elite/parts/")
    ):
        return []
    for doc in docs:
        lines = [line.strip() for line in pages.get(doc["sha256"], ()) if line.strip()][:8]
        if doc["kind"] != "spec_sheet" or code not in lines:
            continue
        if not any(re.search(r"elite (?:lighting|contract)", line, re.I) for line in lines):
            continue
        return [
            {
                **part,
                "source_key": product["source_key"],
                "scope": "product",
                "method": "model_order_match",
                "manufacturer_model_evidence": {
                    "model": code,
                    "quote": code,
                    "page": 1,
                    "source_url": doc["source_url"],
                    "source_sha256": doc["sha256"],
                },
            }
        ]
    return []


def maxilume_catalog_number(product, docs, pages):
    """Read filled catalog fields as identity evidence for the exact named product."""
    title = product["product_name"].strip()
    if not (
        re.fullmatch(r"[A-Z][A-Z0-9-]+", title)
        and re.search(r"\d", title)
        and title.casefold() == urlsplit(product["product_url"]).path.rstrip("/").rsplit("/", 1)[-1]
    ):
        return []
    matches = {}
    for doc in docs:
        if doc["kind"] != "spec_sheet":
            continue
        if Path(urlsplit(doc["source_url"]).path).stem.casefold() != title.casefold():
            continue
        leading = pages.get(doc["sha256"], [])[:14]
        for line_number, line in enumerate(leading, 1):
            cells = re.split(r"\s{2,}", line.strip())
            field = ORDER_FIELD.search(line)
            if not field or cells[0] != title or SAMPLE.search(line):
                continue
            value = line[field.end() :].strip()
            quote = line.strip()
            value_line = line_number
            if not value and line_number < len(leading):
                following = leading[line_number]
                start = len(following) - len(following.lstrip())
                if abs(start - field.start()) > 4:
                    continue
                value = following.strip()
                quote = value
                value_line += 1
            if not (
                CONFIG_CODE.fullmatch(value)
                and value.startswith(title + "-")
                and not PLACEHOLDER.search(value)
                and not COMPONENT.search(value)
            ):
                continue
            matches[value] = {
                "source_key": product["source_key"],
                "code": value,
                "scope": "catalog_identity",
                "method": "publisher_configuration",
                "identity_label": title,
                "publisher_page_url": product["product_url"],
                "field_label": field[0],
                "field_line": line_number,
                **pdf_evidence(doc, quote, value_line),
            }
    return list(matches.values()) if len(matches) == 1 else []


def product_snapshot(product, html):
    soup = BeautifulSoup(html, "html.parser")
    canonical = soup.select_one('link[rel="canonical"][href]')
    title = soup.select_one("h1.product_title")
    if (
        canonical is None
        or title is None
        or normalized_url(canonical["href"]) != normalized_url(product["product_url"])
        or title.get_text(" ", strip=True) != product["product_name"]
    ):
        return None
    return soup


def evergreen_product_number(product, html, docs, pages):
    soup = product_snapshot(product, html)
    if soup is None:
        return []
    for paragraph in soup.select("#tab-description p"):
        quote = paragraph.get_text(" ", strip=True)
        match = EVERGREEN_LABEL.fullmatch(quote)
        if (
            match
            and match[1] == product["product_name"]
            and CONFIG_CODE.fullmatch(match[1])
            and not PLACEHOLDER.search(match[1])
        ):
            conflict = any(
                SAMPLE.search(line) and re.search(rf"\b{re.escape(match[1])}\b", line, re.I)
                for doc in docs
                for line in pages.get(doc["sha256"], [])
            )
            if not conflict:
                return [
                    {
                        "source_key": product["source_key"],
                        "code": match[1],
                        "scope": "catalog_identity",
                        "method": "publisher_product_number",
                        "source_url": product["product_url"],
                        "quote": quote,
                        "locator": "#tab-description p",
                    }
                ]
    return []


def maxilume_stock_rows(product, html, docs):
    soup = product_snapshot(product, html)
    if soup is None:
        return []
    brand = next(
        (
            node
            for node in soup.select(".product_meta .posted_in a[href]")
            if node.get_text(" ", strip=True) == MAXILUME
            and normalized_url(node["href"]) == MAXILUME_CATEGORY
        ),
        None,
    )
    if brand is None:
        return []
    title = product["product_name"]
    family_sheet = next(
        (
            doc
            for doc in docs
            if Path(urlsplit(doc["source_url"]).path).stem.casefold() == title.casefold()
            and urlsplit(doc["source_url"]).hostname == "media.iuseelite.com"
            and (doc.get("file") or "").endswith(".pdf")
        ),
        None,
    )
    digest = hashlib.sha256(html).hexdigest()
    rows = {}
    for heading in soup.select(".fusion-toggle-heading"):
        if heading.get_text(" ", strip=True).rstrip(": ").strip() != STOCK_LABEL:
            continue
        toggle = heading.find_parent("a", href=re.compile(r"^#[A-Za-z0-9_-]+$"))
        if not toggle:
            continue
        panels = soup.find_all(id=toggle["href"][1:])
        body = panels[0].select_one(".panel-body") if len(panels) == 1 else None
        if body is None:
            continue
        for br in body.find_all("br"):
            br.replace_with("\n")
        for line in body.get_text().splitlines():
            quote = " ".join(line.split())
            if not (match := STOCK_ROW.fullmatch(quote)):
                continue
            code = match[1]
            if code != title and not code.startswith(title + "-"):
                continue
            if PLACEHOLDER.search(code) or COMPONENT.search(code):
                continue
            rows[code] = {
                "source_key": product["source_key"],
                "code": code,
                "scope": "product" if code == title else "variant",
                "method": "publisher_order_list",
                "source_url": product["product_url"],
                "quote": quote,
                "locator": f"#{panels[0]['id']} .panel-body",
                "source_html_sha256": digest,
                "publisher_brand_url": brand["href"],
                "family_spec_sheet_url": family_sheet["source_url"] if family_sheet else None,
                "family_spec_sheet_sha256": family_sheet["sha256"] if family_sheet else None,
            }
    return list(rows.values())
