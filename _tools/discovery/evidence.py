"""Read only supplied manufacturer HTML and pdftotext -layout output."""

import re
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup

from catalog_skills.catalog_ops import _iter_json_ld_nodes
from catalog_skills.spec_values import is_identifier, is_store_field
from catalog_skills.verify import page_documents

LABELS = {
    "sku": r"sku|mpn|(?:catalog(?:ue)?|order(?:ing)?|part|item|product) (?:no\.?|number|code|#)",
    "name": r"product (?:name|title)",
    "description": r"(?:product |short |long |catalog )?description",
    "manufacturer": r"manufacturer|brand(?: name)?",
    "gtin": r"gtin(?:[- ]?(?:8|12|13|14))?|ean(?:[- ]?13)?|upc(?:[- ]?a)?",
    "category": r"(?:product )?categor(?:y|ies)|breadcrumb",
    "series": r"(?:product )?(?:series|family|range)",
    "variants": r"(?:product )?(?:variants?|options?|available sizes|exclusions)",
    "dimensions": r"(?:(?:overall|product|net|gross|shipping) )?"
    r"(?:length|width|height|depth|diameter|dimensions?|weight)",
    "material": r"(?:housing |body |product |base )?(?:materials?|finish|colou?r|coating)",
    "etim_class": r"etim(?:[ -]?(?:class|version|release|\d+(?:\.\d+)?))*",
    "etim_features": r"ef\d{6}(?: .+)?|etim features?",
    "classifications": r"unspsc|eclass|ecl@ss|e-class|un[ /]spsc|hs code",
    "certifications": r"certifications?|approvals?|compliance|"
    r"standards?|listings?|rohs|reach|declarations?",
    "ordering": r"(?:min(?:imum)? )?order (?:qty|quantity|unit)|moq|"
    r"pack(?:age)? (?:size|quantity|qty)|packaging|unit of (?:measure|sale)",
    "lifecycle": r"availability|product status|lifecycle|replaced by|replacement sku|discontinued",
}
PATTERNS = {k: re.compile(v, re.I) for k, v in LABELS.items()}
TECH = re.compile(
    r"\b(?:voltage|power|wattage|watt[s]?|current|amperage|temperature|rating|frequency|"
    r"capacity|pressure|flow rate|lumens?|efficacy|cri|cct|speed|torque|resistance|"
    r"mounting|thickness|size|insulation|connection|accuracy|output|input|beam angle|"
    r"poles|phase|gauge|enclosure|tolerance|impedance|dimming|wavelength|conductors?|"
    r"amperes?|wire range|thread|pitch|load|horsepower|efficiency)\b",
    re.I,
)
EMPTY = {"-", "—", "n/a", "none", "null", "not available", "not specified", "unknown"}
SINGLE = {"name", "description", "sku", "image", "spec_sheet"}


def add(out, key, value):
    if not isinstance(value, (str, int, float)):
        return
    value = " ".join(str(value).split())
    if not value or value.casefold() in EMPTY:
        return
    if key == "gtin" and not re.fullmatch(r"\d{8}|\d{12,14}", value):
        return
    if key in SINGLE:
        out.setdefault(key, value)
    elif value not in out.setdefault(key, []):
        out[key].append(value)


def record(out, label, value):
    label = " ".join(label.replace("_", " ").split()).strip(" :")
    value = " ".join(str(value).split())
    if (
        not value
        or value.casefold() in EMPTY
        or is_store_field("", value)
        or value.casefold() == label.casefold()
    ):
        return
    key = next((k for k, rx in PATTERNS.items() if rx.fullmatch(label)), None)
    pair = f"{label}: {value}"
    if key == "etim_class" and not re.search(r"\bEC\d{6}\b", value, re.I):
        return
    if key:
        add(
            out,
            key,
            value if key in SINGLE | {"manufacturer", "gtin", "category", "series"} else pair,
        )
    if key in {"material", "dimensions"} or (
        not key
        and TECH.search(label)
        and not is_identifier(label)
        and not is_store_field(label, value)
    ):
        add(out, "specs", pair)


def pdf_fields(text):
    """Only explicit labels and printed URLs. Conflicting identifiers indicate a family."""
    out = {}
    skus = set()
    for line in text.splitlines():
        match = re.fullmatch(r"([^:\t]{1,62}?)(?:\s*:\s*|\t+| {2,})(\S.{0,300})", line.strip())
        if not match:
            continue
        label, value = match.groups()
        if re.search(r"\s{2,}[^:]+:", value):
            continue
        record(out, label, value)
        if PATTERNS["sku"].fullmatch(label.strip()):
            skus.add(value)
        if re.fullmatch(r"https?://[^\s]+", value, re.I):
            kind = label.casefold().strip()
            if kind in {"image", "product image", "image url"}:
                add(out, "image", value)
            elif kind in {"datasheet", "spec sheet", "data sheet", "specification sheet"}:
                add(out, "spec_sheet", value)
            elif kind in {"manual", "installation guide", "drawing", "document", "cad", "ies"}:
                add(out, "documents", value)
    if len(skus) > 1:
        out.pop("sku", None)
        for sku in sorted(skus):
            add(out, "variants", sku)
    return out


def enrich(u, html, a):
    soup = BeautifulSoup(html, "lxml")
    out = {}
    products = [
        n
        for n in _iter_json_ld_nodes(soup)
        if n.get("@type") == "Product" or n.get("@type") == "ProductGroup"
    ]
    if len(products) > 1:
        products = [p for p in products if p.get("url") == u]
    if len(products) == 1:
        product = products[0]
        for key in ("sku", "mpn"):
            add(out, "sku", product.get(key))
        for key in (
            "brand",
            "manufacturer",
            "gtin",
            "gtin8",
            "gtin12",
            "gtin13",
            "gtin14",
            "category",
            "material",
            "color",
            "name",
            "description",
            "productGroupID",
        ):
            value = product.get(key)
            if isinstance(value, dict):
                value = value.get("name")
            if value:
                if key == "productGroupID":
                    add(out, "series", value)
                elif key in {"name", "description"}:
                    add(out, key, value)
                elif isinstance(value, (str, int)):
                    record(out, key, value)
        variants = product.get("hasVariant")
        if isinstance(variants, list):
            for variant in variants:
                if isinstance(variant, dict):
                    add(out, "variants", variant.get("sku") or variant.get("mpn"))
    for tag in soup.select(
        "nav, footer, header, aside, .related, .upsells, .cross-sells, script, style"
    ):
        tag.decompose()
    for selector, key in [
        (".product_meta .sku, [itemprop=sku], [itemprop=mpn]", "sku"),
        ("h1.product_title, h1[itemprop=name]", "name"),
        (
            "#tab-description, .woocommerce-product-details__short-description, "
            r"[itemprop=description]",
            "description",
        ),
        (".posted_in a", "category"),
        ("[itemprop=brand], [itemprop=manufacturer]", "manufacturer"),
        ("[itemprop^=gtin]", "gtin"),
    ]:
        for node in soup.select(selector):
            add(out, key, node.get("content") or node.get_text(" ", strip=True))
    if not a.get("sku_from_url") and len(a.get("json_ld_products", [])) <= 1:
        candidate = a.get("sku")
        if candidate and any(
            node.get("data-sku") == candidate for node in soup.select("[data-sku]")
        ):
            add(out, "sku", candidate)
    for key, value in a.get("specifications", {}).items():
        record(out, key, value)
    for row in soup.select("tr"):
        cells = row.find_all(["td", "th"], recursive=False)
        if len(cells) == 2 and not row.find(["select", "button", "input", "table"]):
            record(out, *(cell.get_text(" ", strip=True) for cell in cells))
    for item in soup.select("main p, main li, .product_meta span, .product-summary p"):
        if not item.find(["select", "button", "input", "table", "ul", "ol"]):
            label, sep, value = item.get_text(" ", strip=True).partition(":")
            if sep and len(label) <= 50 and len(value) <= 240:
                record(out, label, value)
    for opt in soup.select("table.variations select option[value]"):
        if opt.get("value"):
            add(out, "variants", opt.get_text(" ", strip=True))
    if len(a.get("json_ld_products", [])) == 1:
        p = a["json_ld_products"][0]
        add(out, "lifecycle", p.get("availability"))
        add(out, "manufacturer", p.get("brand"))
    for key in ("sku", "spec_sheet", "specs"):
        out.setdefault(key, [] if key == "specs" else "")
    for doc in page_documents(str(soup), u):
        url = doc["url"]
        if urlsplit(url).scheme not in {"http", "https"} or url == u:
            continue
        add(out, "documents", url)
        if doc["doc_type"] == "spec_sheet" and not out["spec_sheet"]:
            out["spec_sheet"] = url
    for img in soup.select(".woocommerce-product-gallery img, img[itemprop=image]"):
        src = img.get("data-large_image") or img.get("data-src") or img.get("src")
        if src and urlsplit(urljoin(u, src)).scheme in {"https", "http"}:
            add(out, "image", urljoin(u, src))
    return out
