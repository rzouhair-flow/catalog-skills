"""Deterministic catalog operations: rich static extraction, PDF text, free probe, gather."""

from __future__ import annotations

import asyncio
import contextlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import Iterable
from html import unescape
from typing import Any
from urllib.parse import parse_qs, urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup, Tag

from .domain_memory import (
    DEFAULT_CACHE_DIR,
    DomainMemory,
    detect_js_shell,
    discover_embedded_product_api,
    is_cloudflare_or_waf_html,
    normalize_domain,
    resolve_proxy,
)
from .playwright_fetch import PlaywrightHtmlFetcher, PlaywrightMcpFetcher, redact_proxy_url
from .runtime_env import RuntimeProfile, detect_runtime
from .spec_values import is_store_field

FREE_STAGES = frozenset({
    "pdf_backfill",
    "image_backfill",
    "pdf_parse",
    "embed",
    "spec_capture",
    "etim_apply",
})
PAID_STAGES = frozenset({"image_recapture", "recon", "scrape"})
MAX_LIVE_RUNS = 8
_ACTIVE_RUN_STATUSES = frozenset({"queued", "running"})
_PDF_HINT_RE = re.compile(
    r"\.pdf(?:$|[?#])|spec[\s_-]*sheet|datasheet|data[\s_-]*sheet|submittal|cut[\s_-]*sheet|bulletin",
    re.IGNORECASE,
)
_PRIMARY_SPEC_BOOST_RE = re.compile(
    r"spec[\s_-]*sheet|datasheet|data[\s_-]*sheet|cut[\s_-]*sheet|submittal|bulletin|product[\s_-]*sheet",
    re.IGNORECASE,
)
_SECONDARY_DOC_PENALTY_RE = re.compile(
    r"install|instruction|manual|warranty|brochure|catalog|guide|cad|ies|revit|bim|wiring",
    re.IGNORECASE,
)
_BOILERPLATE_DOC_RE = re.compile(
    r"prop[-_\s]?65|forced[-_\s]?labou?r|modern[-_\s]?slavery|supply[-_\s]?chain|"
    r"customer[-_\s]?notices?|conflict[-_\s]?minerals?|code[-_\s]?of[-_\s]?conduct|"
    r"privacy[-_\s]?policy|cookie[-_\s]?policy|terms[-_\s]+(?:and|of)[-_\s]+(?:use|sale|conditions?)",
    re.IGNORECASE,
)
_TEMPLATE_EXPR_RE = re.compile(r"\{\{[^}]{1,120}\}\}")
_SPEC_CONTAINER_RE = re.compile(
    r"spec|tech|attr|feature|detail|property|parameter|nema|coo|upc",
    re.IGNORECASE,
)
_IMG_SKIP_RE = re.compile(
    r"logo|icon|sprite|favicon|placeholder|spacer|badge|flag|social|avatar|spinner",
    re.IGNORECASE,
)
_LINK_NOISE_RE = re.compile(
    r"\s*(?:\bclick\s+here\b|\blearn\s+more\b|\bview\s+details?\b|\bdownload\b)\s*$",
    re.IGNORECASE,
)
_PACK_KEY_RE = re.compile(
    r"\b(std\.?\s*pkg\.?\s*qty|pack(?:age)?\s*(?:size|qty|quantity)|case\s*(?:pack|qty)|"
    r"standard\s+pack|carton\s+qty|box\s+qty|sell(?:ing)?\s+qty)\b",
    re.IGNORECASE,
)
_PACK_TEXT_RE = re.compile(
    r"\b(?:pack|box|bag|carton|case)\s+of\s+(\d{1,5})\b",
    re.IGNORECASE,
)
_SKU_LABEL_RE = re.compile(
    r"^(?:sku|part\s*(?:no\.?|number|#)|catalog\s*(?:no\.?|number|#)|"
    r"cat\.?\s*(?:no\.?|#)|item\s*(?:no\.?|number|#)|model\s*(?:no\.?|number|#)|"
    r"order(?:ing)?\s*(?:code|number)|mpn|mfr\.?\s*part\s*#?|product\s*(?:code|id|number))$",
    re.IGNORECASE,
)
_BLOCK_STATUSES = frozenset({401, 403, 406, 429, 503})
_SELF_LABELLED_RE = re.compile(r"^([^:]{1,60}):\s+(\S.*)$")
_NAV_CLASS_RE = re.compile(
    r"menu|nav|dropdown|mega|header|footer|sidebar|cart|modal|chat|cookie|breadcrumb",
    re.IGNORECASE,
)
_WIDGET_H1_RE = re.compile(
    r"^(?:live\s+chat|chat|contact\s+us|lighting\s+design|where\s+to\s+buy|"
    r"need\s+assistance|menu|search|cart|sign\s+in|log\s+in|my\s+account|"
    r"filter|navigation|support|help|features(?: & benefits)?|product description):?$",
    re.IGNORECASE,
)
_SKU_TOKEN_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/\-]{1,64}$")
_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
_DEFAULT_HEADERS = {
    "User-Agent": _USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def _normalize_origin(domain_or_url: str) -> str:
    text = domain_or_url.strip()
    if "://" not in text:
        text = f"https://{text}"
    parsed = urlsplit(text)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(f"Expected HTTP(S) domain or URL, got {domain_or_url!r}")
    return f"{parsed.scheme}://{parsed.netloc}"


def _clean_text(value: Any, limit: int = 500) -> str:
    if value is None or isinstance(value, (dict, list)):
        return ""
    cleaned = " ".join(unescape(str(value)).split()).strip()
    return cleaned[:limit]


def _clean_spec_value(raw: str) -> str:
    val = _clean_text(raw, limit=2000)
    stripped = _LINK_NOISE_RE.sub("", val).strip(" :-|")
    return stripped or val


def _iter_json_ld_nodes(soup: BeautifulSoup) -> Iterable[dict[str, Any]]:
    for script in soup.find_all("script", attrs={"type": re.compile(r"ld\+json", re.IGNORECASE)}):
        raw = (script.string or script.get_text() or "").strip()
        if not raw:
            continue
        try:
            parsed = json.loads(raw)
        except ValueError:
            continue
        queue = list(parsed) if isinstance(parsed, list) else [parsed]
        while queue:
            node = queue.pop(0)
            if not isinstance(node, dict):
                continue
            graph = node.get("@graph")
            if isinstance(graph, list):
                queue.extend(graph)
            yield node


_INLINE_PRODUCT_VAR_RE = re.compile(
    r"\b(?:var|let|const)\s+(?:faspecs|productData|productSpecs|skuData)\s*=\s*(?=[\[{])",
    re.IGNORECASE,
)
_INLINE_PRODUCT_NAME_RE = re.compile(
    r"\b(?:var|let|const)\s+productName\s*=\s*['\"]([^'\"\n]{2,64})['\"]",
    re.IGNORECASE,
)
_WEIGHT_LBS_RE = re.compile(r"^([0-9]+(?:\.[0-9]+)?)\s*(?:lbs?\.?|pounds?)$", re.IGNORECASE)


def _extract_faspecs_entry(
    entry: dict[str, Any], meta: dict[str, Any], specs: dict[str, str]
) -> None:
    """Extract structured catalog specs from inline product JSON objects (e.g. `faspecs`)."""
    desc = entry.get("description")
    if isinstance(desc, str) and desc.strip():
        clean_desc = _clean_spec_value(desc)
        if clean_desc:
            specs.setdefault("Catalog Description", clean_desc)
            meta.setdefault("description", clean_desc)
    weight = entry.get("weight")
    if isinstance(weight, (str, int, float)) and str(weight).strip():
        w_str = str(weight).strip()
        m = _WEIGHT_LBS_RE.match(w_str)
        w_val = m.group(1) if m else w_str
        if w_val and w_val not in {"0", "0.0"}:
            specs.setdefault("Weight (lbs)", w_val)
    finish = entry.get("finish")
    if isinstance(finish, str) and finish.strip():
        specs.setdefault("Finish", _clean_spec_value(finish))
    nested = entry.get("specs")
    if isinstance(nested, dict):
        for group_val in nested.values():
            if not isinstance(group_val, dict):
                continue
            for item_key, item_val in group_val.items():
                if isinstance(item_val, dict):
                    name = _clean_text(item_val.get("name") or item_key, 120)
                    body = _clean_spec_value(str(item_val.get("description") or ""))
                    if "warranty" in name.lower() and body:
                        specs.setdefault("Warranty", name)
                        specs.setdefault("Warranty Details", body)
                    elif name and body:
                        specs[name] = body
                elif isinstance(item_val, (str, int, float)):
                    ck = _clean_text(item_key, 120)
                    cv = _clean_spec_value(str(item_val))
                    if ck and cv:
                        specs.setdefault(ck, cv)


def _extract_embedded_json_specs(
    soup: BeautifulSoup, url: str = ""
) -> tuple[dict[str, Any], dict[str, str]]:
    """Inspect Next.js / hydration / inline product JSON payloads for identity and specs."""
    meta: dict[str, Any] = {}
    specs: dict[str, str] = {}
    decoder = json.JSONDecoder()
    url_norm = re.sub(r"[^a-z0-9]", "", urlsplit(url).path.lower())

    for script in soup.find_all("script"):
        raw = (script.string or script.get_text() or "").strip()
        if not raw or len(raw) > 2_000_000:
            continue
        if script.get("id") == "__NEXT_DATA__":
            try:
                data = json.loads(raw)
            except ValueError:
                continue
            stack: list[Any] = [data]
            visited = 0
            while stack and visited < 1500:
                cur = stack.pop()
                visited += 1
                if isinstance(cur, dict):
                    sku = cur.get("sku") or cur.get("partNumber") or cur.get("catalogNumber")
                    name = cur.get("productName") or cur.get("title") or cur.get("name")
                    if (
                        isinstance(sku, str)
                        and not meta.get("sku")
                        and _SKU_TOKEN_RE.match(sku.strip())
                    ):
                        meta["sku"] = sku.strip()
                    if isinstance(name, str) and sku and not meta.get("name"):
                        meta["name"] = _clean_text(name, 300)
                    for key_field in ("specifications", "specs", "attributes", "technicalSpecs"):
                        val = cur.get(key_field)
                        if isinstance(val, dict):
                            for k, v in val.items():
                                ck, cv = _clean_text(k, 120), _clean_spec_value(str(v))
                                if ck and cv and ck not in specs:
                                    specs[ck] = cv
                        elif isinstance(val, list):
                            for item in val:
                                if not isinstance(item, dict):
                                    continue
                                k = item.get("name") or item.get("label") or item.get("key")
                                v = item.get("value") or item.get("val") or item.get("text")
                                ck, cv = _clean_text(k, 120), _clean_spec_value(str(v or ""))
                                if ck and cv and ck not in specs:
                                    specs[ck] = cv
                    for v in cur.values():
                        if isinstance(v, (dict, list)):
                            stack.append(v)
                elif isinstance(cur, list):
                    for v in cur[:100]:
                        if isinstance(v, (dict, list)):
                            stack.append(v)
            continue

        # Nuxt 3 hydration payload (`<script id="__NUXT_DATA__">`) product docs & SKU.
        if script.get("id") == "__NUXT_DATA__":
            try:
                nuxt_data = json.loads(raw)
            except ValueError:
                continue
            if isinstance(nuxt_data, list):
                def _nuxt_resolve(ref: Any, _pool: list[Any] = nuxt_data) -> Any:
                    return _pool[ref] if type(ref) is int and 0 <= ref < len(_pool) else None

                path_tail = urlsplit(url).path.rstrip("/").rsplit("/", 1)[-1]
                for node in nuxt_data:
                    if not isinstance(node, dict):
                        continue
                    for key, ref in node.items():
                        if not (
                            isinstance(key, str)
                            and path_tail
                            and key.startswith(f"product-{path_tail}-")
                        ):
                            continue
                        rec = _nuxt_resolve(ref)
                        if not isinstance(rec, dict):
                            continue
                        cat_num = _nuxt_resolve(rec.get("catalogNumber"))
                        if (
                            isinstance(cat_num, str)
                            and cat_num.strip()
                            and not meta.get("sku")
                            and _SKU_TOKEN_RE.match(cat_num.strip())
                        ):
                            meta["sku"] = cat_num.strip()
                        raw_sheets = _nuxt_resolve(rec.get("dataSheets"))
                        if isinstance(raw_sheets, list):
                            docs_out: list[dict[str, str]] = meta.setdefault("nuxt_docs", [])
                            for s_ref in raw_sheets:
                                doc = _nuxt_resolve(s_ref)
                                if not isinstance(doc, dict):
                                    continue
                                if _nuxt_resolve(doc.get("accessRequired")):
                                    continue
                                loc = str(_nuxt_resolve(doc.get("locale")) or "").strip().lower()
                                if loc and loc not in {"english", "en", "en-us", "en-ca"}:
                                    continue
                                doc_url = _nuxt_resolve(doc.get("url"))
                                if not isinstance(doc_url, str) or not doc_url.strip():
                                    continue
                                abs_url = urljoin(url, doc_url.strip())
                                role = str(_nuxt_resolve(doc.get("type")) or "").strip()
                                alt = str(
                                    _nuxt_resolve(doc.get("altText"))
                                    or _nuxt_resolve(doc.get("description"))
                                    or ""
                                ).strip()
                                label = (
                                    f"Specification sheet: {alt}"
                                    if role.upper() == "SPECIFICATIONS"
                                    else alt or role
                                )
                                docs_out.append({"label": _clean_text(label, 120), "url": abs_url})
            continue
        if not meta.get("sku"):
            nm = _INLINE_PRODUCT_NAME_RE.search(raw)
            if nm:
                cand_sku = nm.group(1).strip()
                if _SKU_TOKEN_RE.match(cand_sku):
                    meta["sku"] = cand_sku

        # Inline JS product data variables (e.g. `var faspecs = [...]`).
        for match in _INLINE_PRODUCT_VAR_RE.finditer(raw):
            try:
                parsed, _ = decoder.raw_decode(raw, match.end())
            except ValueError:
                continue
            candidates: list[dict[str, Any]] = []
            if isinstance(parsed, dict):
                candidates = [parsed]
            elif isinstance(parsed, list):
                candidates = [item for item in parsed if isinstance(item, dict)]
            if not candidates:
                continue
            chosen = candidates[0]
            if url_norm and len(candidates) > 1:
                for cand in candidates:
                    cname = re.sub(r"[^a-z0-9]", "", str(cand.get("name") or "").lower())
                    if cname and (cname in url_norm or url_norm.endswith(cname)):
                        chosen = cand
                        break
            _extract_faspecs_entry(chosen, meta, specs)
    return meta, specs


def _clean_schema_availability(raw: Any) -> str:
    text = _clean_text(raw, 80)
    if not text:
        return ""
    return re.sub(r"^https?://schema\.org/", "", text, flags=re.IGNORECASE).strip()


def _extract_microdata(
    soup: BeautifulSoup, url: str
) -> tuple[dict[str, Any], list[str], dict[str, str]]:
    """Extract Schema.org HTML microdata (Product, Offer, Brand, BreadcrumbList)."""
    meta: dict[str, Any] = {}
    breadcrumbs: list[str] = []
    specs: dict[str, str] = {}

    for bc_root in soup.find_all(attrs={"itemtype": re.compile(r"BreadcrumbList", re.IGNORECASE)}):
        for item in bc_root.find_all(attrs={"itemprop": "itemListElement"}):
            name_tag = item.find(attrs={"itemprop": "name"})
            label = _clean_text(
                (name_tag.get("content") or name_tag.get_text(" ", strip=True))
                if name_tag
                else "",
                100,
            )
            if label and label.lower() != "home" and label not in breadcrumbs:
                breadcrumbs.append(label)

    prod_re = re.compile(r"schema\.org/Product\b", re.IGNORECASE)
    offer_re = re.compile(r"schema\.org/Offer\b", re.IGNORECASE)
    for prod in soup.find_all(attrs={"itemtype": prod_re}):
        def _prop_val(prop_name: str, container: Tag = prod) -> str:
            # Only the Product's own property: skip ones inside a nested itemscope
            # (e.g. manufacturer Organization `name` = "Larson Electronics LLC").
            tag = next(
                (
                    t
                    for t in container.find_all(attrs={"itemprop": prop_name})
                    if t.find_parent(attrs={"itemscope": True}) is container
                ),
                None,
            )
            if not tag:
                return ""
            raw_v = tag.get("content") or tag.get("href") or tag.get_text(" ", strip=True)
            return _clean_text(raw_v, 500)

        for field in ("sku", "mpn", "name", "description"):
            val = _prop_val(field)
            if val and not meta.get(field):
                meta[field] = val
        img_tag = prod.find(attrs={"itemprop": "image"})
        if img_tag and not meta.get("image"):
            raw_img = img_tag.get("content") or img_tag.get("src") or img_tag.get("href")
            if raw_img:
                meta["image"] = urljoin(url, str(raw_img).strip())
        brand_tag = prod.find(attrs={"itemprop": "brand"})
        if brand_tag and not meta.get("brand"):
            bname = (
                brand_tag.find(attrs={"itemprop": "name"}) if isinstance(brand_tag, Tag) else None
            )
            bval = _clean_text(
                (bname.get("content") or bname.get_text(" ", strip=True))
                if bname
                else (brand_tag.get("content") or brand_tag.get_text(" ", strip=True)),
                120,
            )
            if bval:
                meta["brand"] = bval
                specs.setdefault("Brand", bval)
        offer = prod.find(attrs={"itemtype": offer_re}) or prod
        price_tag = offer.find(attrs={"itemprop": "price"}) if isinstance(offer, Tag) else None
        if price_tag and not meta.get("list_price_usd"):
            raw_price = _clean_text(
                price_tag.get("content") or price_tag.get_text(" ", strip=True), 40
            )
            num = re.sub(r"[^0-9.]", "", raw_price)
            if num:
                meta["list_price_usd"] = num
        avail_tag = (
            offer.find(attrs={"itemprop": "availability"}) if isinstance(offer, Tag) else None
        )
        if avail_tag and not meta.get("availability"):
            raw_av = (
                avail_tag.get("content")
                or avail_tag.get("href")
                or avail_tag.get_text(" ", strip=True)
            )
            avail = _clean_schema_availability(raw_av)
            if avail:
                meta["availability"] = avail
        break

    if breadcrumbs:
        # Strip generic store-root prefixes while preserving category path.
        filtered = [
            b
            for b in breadcrumbs
            if b.lower()
            not in {"home", "products", "online web store", "shop online", "shop", "catalog"}
        ]
        # Drop trailing item when it duplicates product name.
        if (
            len(filtered) >= 2
            and meta.get("name")
            and filtered[-1].lower() == str(meta["name"]).lower()
        ):
            filtered = filtered[:-1]
        if filtered:
            specs.setdefault("breadcrumb", " / ".join(filtered))

    return meta, breadcrumbs, specs


_CONTROLS = ["select", "option", "button", "input", "textarea"]


def _extract_dom_specs(soup: BeautifulSoup) -> tuple[dict[str, str], list[list[str]]]:
    """Extract key/value specifications from tables, definition lists, and labeled containers."""
    specs: dict[str, str] = {}
    table_rows: list[list[str]] = []

    def _record(label: str, value: str) -> None:
        if _TEMPLATE_EXPR_RE.search(label or "") or _TEMPLATE_EXPR_RE.search(value or ""):
            return
        k = _clean_text(label, 120).rstrip(":").strip()
        v = _clean_spec_value(value)
        if not k or not v or len(k) > 90 or k.casefold() == v.casefold():
            return
        if k.casefold() in {"download", "view", "click here", "share", "print"}:
            return
        if k not in specs and not is_store_field(k, v):
            specs[k] = v

    # 1. HTML tables (2-column spec tables & general table rows)
    for table in soup.find_all("table")[:12]:
        for tr in table.find_all("tr")[:80]:
            if tr.find(_CONTROLS):
                continue
            cells = [
                _clean_text(c.get_text(" ", strip=True), 1500) for c in tr.find_all(["th", "td"])
            ]
            if any(cells) and len(table_rows) < 60:
                table_rows.append(cells)
            if len(cells) <= 2 and cells and _SELF_LABELLED_RE.match(cells[0]):
                # Cells already hold "Label: value" (any partner cell is a separate list).
                for c in cells:
                    if m := _SELF_LABELLED_RE.match(c):
                        _record(m.group(1), m.group(2))
            elif len(cells) == 2 and cells[0] and cells[1]:
                _record(cells[0], cells[1])

    # 2. Definition lists (<dl><dt>Key</dt><dd>Val</dd></dl>)
    for dl in soup.find_all("dl")[:12]:
        dts = dl.find_all("dt")
        dds = dl.find_all("dd")
        for dt, dd in zip(dts, dds, strict=False):
            if dt.find(_CONTROLS) or dd.find(_CONTROLS):
                continue
            _record(dt.get_text(" ", strip=True), dd.get_text(" ", strip=True))

    # 3. Labeled key/value containers & CSS 2-column spec grids (Tailwind, AEM, Magento, Shopify)
    for row in soup.find_all(["div", "li"], limit=4000):
        if not isinstance(row, Tag):
            continue
        row_cls = " ".join(row.get("class") or []).lower()
        if _NAV_CLASS_RE.search(row_cls):
            continue
        children = [c for c in row.find_all(recursive=False) if isinstance(c, Tag)]
        if len(children) == 2:
            c0_cls = " ".join(children[0].get("class") or []).lower()
            c1_cls = " ".join(children[1].get("class") or []).lower()
            if _NAV_CLASS_RE.search(f"{c0_cls} {c1_cls}"):
                continue
            spec_tokens = (
                "spec", "attr", "feature", "prop", "label", "key", "value", "detail",
            )
            is_two_col_grid = (
                "grid-cols-2" in row_cls
                and children[0].name == "div"
                and children[1].name == "div"
            )
            looks_spec = is_two_col_grid or any(
                tok in f"{row_cls} {c0_cls} {c1_cls}" for tok in spec_tokens
            )
            nested_k = children[0].find(["table", "ul", "ol", "a", "button", "img", "form"])
            nested_v = children[1].find(["table", "form"])
            if looks_spec and not nested_k and not nested_v and not row.find(_CONTROLS):
                k_text = children[0].get_text(" ", strip=True)
                li_vals = [
                    _clean_text(li.get_text(" ", strip=True), 200)
                    for li in children[1].find_all("li")
                ]
                v_text = (
                    "; ".join(v for v in li_vals if v)
                    if li_vals
                    else children[1].get_text(" ", strip=True)
                )
                if k_text and v_text and len(k_text) <= 80:
                    _record(k_text, v_text)
                    continue
        # Inline <strong>Label:</strong> Value inside <li> or <p>
        if row.name == "li" and not row.find(["ul", "ol", "table"]):
            strong = row.find(["strong", "b", "label"], recursive=False)
            if strong and not row.find(_CONTROLS):
                k = _clean_text(strong.get_text(" ", strip=True), 100)
                full = _clean_text(row.get_text(" ", strip=True), 1500)
                if k and full.startswith(k):
                    rest = full[len(k):].lstrip(" :-\u2013\u2014").strip()
                    if rest:
                        _record(k, rest)

    # 4. Colon-delimited `Label: Value` leaf rows inside spec/tech/attribute containers
    for container in soup.find_all(["div", "section", "ul"], limit=2500):
        if not isinstance(container, Tag):
            continue
        ident = f"{' '.join(container.get('class') or [])} {container.get('id') or ''}".lower()
        if not _SPEC_CONTAINER_RE.search(ident) or _NAV_CLASS_RE.search(ident):
            continue
        for item in container.find_all(["p", "li", "div"]):
            if not isinstance(item, Tag) or item.find(["table", "form", "ul", "ol", "p", "li"]):
                continue
            if item.find(_CONTROLS) or (item.name == "div" and item.find("div")):
                continue
            text = _clean_text(item.get_text(" ", strip=True), 600)
            if ":" not in text or len(text) > 350:
                continue
            label, _, val = text.partition(":")
            label = label.strip()
            val = val.strip()
            if (
                label
                and val
                and 2 <= len(label) <= 65
                and not label.lower().startswith(("http", "note", "warning", "caution"))
            ):
                _record(label, val)

    return specs, table_rows


def _rank_spec_links(links: list[dict[str, str]]) -> list[dict[str, str]]:
    def _score(item: dict[str, str]) -> tuple[int, int]:
        hay = f"{item['label']} {item['url']}"
        score = 0
        if ".pdf" in item["url"].lower():
            score += 4
        if _PRIMARY_SPEC_BOOST_RE.search(hay):
            score += 5
        if _SECONDARY_DOC_PENALTY_RE.search(hay):
            score -= 4
        return (-score, len(item["url"]))

    return sorted(links, key=_score)


_MATRIX_SKU_HDR_RE = re.compile(
    r"\b(?:model|sku|part\s*(?:no\.?|number|#)?|catalog\s*(?:no\.?|number|#)?|"
    r"order(?:ing)?\s*(?:code|number|no\.?)?|item\s*(?:no\.?|number|#)?|afl\s*no\.?)\b",
    re.IGNORECASE,
)
_SEP_DASH_RE = re.compile(r"\s+-\s+")
_CODE_PART_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9./+\-]{0,20}$")
_TITLE_PAREN_CODE_RE = re.compile(r"\(([A-Za-z0-9][A-Za-z0-9._/\-]{2,36})\)\s*(?:\||$)")
_SPEC_STEM_CODE_RE = re.compile(
    r"/([A-Za-z0-9][A-Za-z0-9._\-]{2,32})_(?:spsht|spec|datasheet)\.pdf(?:$|[?#])",
    re.IGNORECASE,
)


def _lead_code_token(cell: str) -> str:
    clean = " ".join((cell or "").split()).strip()
    return _SEP_DASH_RE.split(clean, maxsplit=1)[0].strip()


def _is_code_desc_cell(cell: str) -> bool:
    clean = " ".join((cell or "").split()).strip()
    parts = _SEP_DASH_RE.split(clean, maxsplit=1)
    if len(parts) < 2:
        return False
    left = parts[0].strip()
    return bool(left) and " " not in left and bool(_CODE_PART_RE.match(left))


def _extract_html_ordering_matrix(
    soup: BeautifulSoup,
    title: str,
    spec_sheet_url: str | None,
) -> dict[str, Any]:
    """Capture & explode on-page HTML ordering matrices (e.g. WAC Lighting tables)."""
    for table in soup.find_all("table")[:12]:
        trs = table.find_all("tr")
        if len(trs) < 2:
            continue
        raw_headers = [
            _clean_text(c.get_text(" ", strip=True), 80)
            for c in trs[0].find_all(["th", "td"])
        ]
        headers = [h for h in raw_headers if h]
        if not headers or len(headers) != len(raw_headers):
            continue
        sku_col_idx = next(
            (i for i, h in enumerate(headers) if _MATRIX_SKU_HDR_RE.search(h)),
            None,
        )
        if sku_col_idx is None:
            continue
        # Avoid mistaking 2-column key-value spec tables for an ordering matrix unless
        # column 0 itself is explicitly a model/part/catalog/order column.
        if len(headers) == 2 and not _MATRIX_SKU_HDR_RE.search(headers[0]):
            continue

        rows: list[dict[str, str]] = []
        for tr in trs[1:201]:
            cells = [
                _clean_text(c.get_text(" ", strip=True), 220)
                for c in tr.find_all(["th", "td"])
            ]
            if len(cells) != len(headers) or not any(cells):
                continue
            rows.append(dict(zip(headers, cells, strict=True)))
        if not rows:
            continue

        # Identify columns whose values follow "CODE - description" syntax.
        code_cols: list[str] = []
        for idx_h, h in enumerate(headers):
            if idx_h == sku_col_idx:
                continue
            vals = [r.get(h, "") for r in rows if r.get(h, "")]
            if vals and sum(1 for v in vals if _is_code_desc_cell(v)) / len(vals) >= 0.6:
                code_cols.append(h)

        sku_header = headers[sku_col_idx]
        variants: list[dict[str, Any]] = []
        variant_skus: list[str] = []
        seen_skus: set[str] = set()
        base_models: list[str] = []

        def _add_sku(
            code: str,
            row_specs: dict[str, str],
            *,
            _seen: set[str] = seen_skus,
            _skus: list[str] = variant_skus,
            _vars: list[dict[str, Any]] = variants,
        ) -> None:
            c = code.strip()
            if not c or not _SKU_TOKEN_RE.match(c) or not re.search(r"\d", c):
                return
            if c not in _seen:
                _seen.add(c)
                _skus.append(c)
                _vars.append({"sku": c, "specs": row_specs})

        for row in rows:
            base_tok = _lead_code_token(row.get(sku_header, ""))
            if base_tok and base_tok not in base_models:
                base_models.append(base_tok)
            row_specs = {k: v for k, v in row.items() if v}
            if base_tok:
                _add_sku(base_tok, row_specs)
            if base_tok and code_cols:
                toks = [base_tok]
                for ch in code_cols:
                    ct = _lead_code_token(row.get(ch, ""))
                    if ct and ct not in toks:
                        toks.append(ct)
                if len(toks) > 1:
                    _add_sku("-".join(toks), row_specs)

        # Also capture explicit spec-sheet model stem (e.g. `LED23-W_SPSHT.pdf` -> `LED23-W`)
        # and parenthesized order code in `<title>` (e.g. `(WHK-LED23E-27-BK)`).
        sheet_code = ""
        if spec_sheet_url:
            sm = _SPEC_STEM_CODE_RE.search(spec_sheet_url)
            if sm:
                sheet_code = sm.group(1).strip()
                _add_sku(sheet_code, {"model": sheet_code})
        title_code = ""
        tm = _TITLE_PAREN_CODE_RE.search(title or "")
        if tm:
            title_code = tm.group(1).strip()
            _add_sku(title_code, {"order_number": title_code})

        primary_model = sheet_code or (base_models[0] if len(base_models) == 1 else "")
        primary_order = title_code or (variant_skus[0] if variant_skus else "")
        return {
            "matrix_headers": headers,
            "ordering_matrix": rows[:60],
            "variants": variants[:200],
            "variant_skus": variant_skus,
            "primary_model": primary_model,
            "primary_order": primary_order,
        }
    return {}


def _infer_sku(
    url: str,
    soup: BeautifulSoup,
    json_ld_products: list[dict[str, Any]],
    embedded_meta: dict[str, Any],
    specs: dict[str, str],
    *,
    allow_url_fallback: bool = True,
) -> tuple[str | None, str | None, bool]:
    """Return `(sku, model_number, from_url_fallback)` preferring verified structured signals."""
    sku: str | None = None
    model_num: str | None = None
    from_url = False

    for prod in json_ld_products:
        if not sku and prod.get("sku"):
            sku = _clean_text(prod["sku"], 80)
        if not model_num and prod.get("mpn"):
            model_num = _clean_text(prod["mpn"], 80)

    if not sku and embedded_meta.get("sku"):
        sku = _clean_text(embedded_meta["sku"], 80)

    for attr_name in ("sku", "mpn", "productID"):
        tag = soup.find(attrs={"itemprop": attr_name})
        if tag:
            val = _clean_text(tag.get("content") or tag.get_text(" ", strip=True), 80)
            if val:
                if attr_name == "mpn" and not model_num:
                    model_num = val
                elif not sku:
                    sku = val

    # Check common publisher SKU elements (e.g. .leviton-pd-skuid, [data-sku])
    if not sku:
        for selector in (
            ".product_meta .sku",
            "[data-sku]",
            "[id*='sku' i]",
            "[class*='skuid']",
            "[class*='sku-id']",
            "[class*='part-number']",
            "[class*='partnumber']",
            "[class*='catalog-number']",
        ):
            for tag in soup.select(selector)[:10]:
                val = _clean_text(tag.get("data-sku") or tag.get_text(" ", strip=True), 80)
                val = re.sub(
                    r"^(?:part\s*#?|sku|cat\.?\s*#?|model|item)\s*:?\s*",
                    "",
                    val,
                    flags=re.IGNORECASE,
                ).strip()
                if selector == ".product_meta .sku" and val.upper() in {"N/A", "NA", "NONE"}:
                    continue
                token = val.replace(" ", "") if selector == ".product_meta .sku" else val
                if val and _SKU_TOKEN_RE.match(token):
                    sku = val
                    break
            if sku:
                break

    for k, v in specs.items():
        if _SKU_LABEL_RE.match(k):
            tok = v.split()[0] if v else ""
            if "model" in k.lower() and not model_num and tok:
                model_num = tok
            elif not sku and tok:
                sku = tok

    # Last resort: final URL path segment (or multi-segment `/product/<SKU/PARTS>`)
    if not sku and allow_url_fallback:
        seg = [s for s in urlsplit(url).path.split("/") if s]
        if seg:
            tail = seg[-1].strip()
            if (
                len(seg) >= 3
                and seg[-2].lower() != "product"
                and "product" in [s.lower() for s in seg[:-1]]
            ):
                p_idx = [s.lower() for s in seg].index("product")
                joined = "/".join(seg[p_idx + 1 :]).strip()
                if (
                    joined
                    and len(joined) <= 45
                    and re.search(r"[A-Za-z]", joined)
                    and re.search(r"\d", joined)
                    and _SKU_TOKEN_RE.match(joined)
                ):
                    sku = joined
                    from_url = True
            if not sku:
                has_code_shape = (
                    (re.search(r"[A-Za-z]", tail) and re.search(r"\d", tail))
                    or re.fullmatch(r"\d{4,12}(?:\.\d{2,6})?", tail)
                    or re.fullmatch(r"\d{1,6}(?:[-.]\d{2,8})+", tail)
                )
                if has_code_shape and _SKU_TOKEN_RE.match(tail) and len(tail) <= 45:
                    sku = tail.upper() if tail.islower() else tail
                    from_url = True

    return sku, model_num, from_url


def _infer_pack_size(specs: dict[str, str], visible_text: str) -> str | None:
    for k, v in specs.items():
        if _PACK_KEY_RE.search(k):
            return v
    match = _PACK_TEXT_RE.search(visible_text)
    return match.group(1) if match else None


def extract_compact_page_evidence(
    url: str, html: str, *, max_text_chars: int = 3500
) -> dict[str, Any]:
    """Strip noise and return structured product evidence, specs, docs, and compact text."""
    soup = BeautifulSoup(html or "", "html.parser")
    json_ld_products: list[dict[str, Any]] = []
    breadcrumbs: list[str] = []
    json_ld_specs: dict[str, str] = {}

    for node in _iter_json_ld_nodes(soup):
        item_type = node.get("@type")
        raw_types = item_type if isinstance(item_type, list) else [item_type]
        types = [str(t).lower() for t in raw_types]
        if "product" in types:
            img = node.get("image")
            if isinstance(img, list) and img:
                img = img[0]
            if isinstance(img, dict):
                img = img.get("url")
            entry = {
                k: node.get(k)
                for k in ("sku", "mpn", "name", "description", "gtin13", "gtin12", "category")
                if node.get(k) is not None
            }
            raw_brand = node.get("brand")
            if isinstance(raw_brand, dict):
                raw_brand = raw_brand.get("name")
            if isinstance(raw_brand, str) and raw_brand.strip():
                brand_clean = _clean_text(raw_brand, 120)
                entry["brand"] = brand_clean
                json_ld_specs.setdefault("Brand", brand_clean)
            raw_offers = node.get("offers")
            offer_obj = raw_offers[0] if isinstance(raw_offers, list) and raw_offers else raw_offers
            if isinstance(offer_obj, dict):
                raw_price = offer_obj.get("price")
                if raw_price is not None and str(raw_price).strip():
                    price_num = re.sub(r"[^0-9.]", "", str(raw_price))
                    if price_num:
                        entry["list_price_usd"] = price_num
                raw_avail = offer_obj.get("availability")
                if raw_avail:
                    avail_clean = _clean_schema_availability(raw_avail)
                    if avail_clean:
                        entry["availability"] = avail_clean
            if img:
                entry["image"] = urljoin(url, str(img))
            json_ld_products.append(entry)
            for prop in node.get("additionalProperty") or []:
                if isinstance(prop, dict):
                    pk = _clean_text(prop.get("name"), 120)
                    pv = _clean_spec_value(str(prop.get("value") or ""))
                    if pk and pv and pk not in json_ld_specs:
                        json_ld_specs[pk] = pv
        elif "breadcrumblist" in types:
            for item in node.get("itemListElement") or []:
                if isinstance(item, dict):
                    nested_item = item.get("item")
                    raw_label = item.get("name") or (
                        nested_item.get("name") if isinstance(nested_item, dict) else ""
                    )
                    label = _clean_text(raw_label, 100)
                    if label and label not in breadcrumbs:
                        breadcrumbs.append(label)

    embedded_meta, embedded_specs = _extract_embedded_json_specs(soup, url)
    micro_meta, micro_breadcrumbs, micro_specs = _extract_microdata(soup, url)
    for bc in micro_breadcrumbs:
        if bc not in breadcrumbs:
            breadcrumbs.append(bc)
    if micro_meta and not json_ld_products:
        json_ld_products.append(micro_meta)

    title = _clean_text(soup.title.get_text(" ", strip=True) if soup.title else "", 300)
    og_title_tag = soup.find("meta", attrs={"property": "og:title"})
    og_title = _clean_text(og_title_tag.get("content") if og_title_tag else "", 300)
    h1_candidates = [
        _clean_text(tag.get_text(" ", strip=True), 300)
        for tag in soup.find_all("h1")
    ]
    h1 = next(
        (
            c
            for c in h1_candidates
            if c and not c.endswith(":") and not _WIDGET_H1_RE.match(c) and not _TEMPLATE_EXPR_RE.search(c)
        ),
        "",
    )
    meta_desc_tag = soup.find("meta", attrs={"name": re.compile(r"^description$", re.IGNORECASE)})
    og_desc_tag = soup.find("meta", attrs={"property": "og:description"})
    og_desc = _clean_text(og_desc_tag.get("content") if og_desc_tag else "", 700)
    meta_desc = _clean_text(
        (meta_desc_tag.get("content") if meta_desc_tag else "") or og_desc,
        700,
    )
    if og_desc and embedded_meta.get("sku") and not h1:
        embedded_specs.setdefault("Catalog Description", og_desc)
    og_image_tag = soup.find("meta", attrs={"property": "og:image"})
    og_image = (
        urljoin(url, str(og_image_tag.get("content")).strip())
        if og_image_tag and og_image_tag.get("content")
        else None
    )

    # Strip non-content chrome BEFORE extracting spec links, specs & visible text.
    for noisy in soup.find_all(["script", "style", "noscript", "svg", "nav", "footer", "header"]):
        noisy.decompose()

    spec_links: list[dict[str, str]] = []
    seen_links: set[str] = set()
    for nuxt_doc in embedded_meta.get("nuxt_docs") or []:
        href = str(nuxt_doc.get("url") or "").strip()
        label = str(nuxt_doc.get("label") or "").strip()
        if (
            href.startswith(("http://", "https://"))
            and href not in seen_links
            and not _BOILERPLATE_DOC_RE.search(f"{label} {href}")
        ):
            seen_links.add(href)
            spec_links.append({"label": label, "url": href})
    for anchor in soup.find_all("a", href=True):
        href = urljoin(url, str(anchor["href"]).strip())
        if not href.startswith(("http://", "https://")) or href in seen_links:
            continue
        label = _clean_text(
            anchor.get_text(" ", strip=True) or anchor.get("title") or "",
            120,
        )
        if _BOILERPLATE_DOC_RE.search(f"{label} {href}"):
            continue
        if _PDF_HINT_RE.search(href) or _PDF_HINT_RE.search(label):
            seen_links.add(href)
            spec_links.append({"label": label, "url": href})
            if len(spec_links) >= 30:
                break
    spec_links = _rank_spec_links(spec_links)[:12]

    image_urls: list[str] = []
    seen_imgs: set[str] = set()
    json_ld_image: str | None = None
    for prod in json_ld_products:
        img = prod.get("image")
        if (
            isinstance(img, str)
            and img.startswith(("http://", "https://"))
            and img not in seen_imgs
        ):
            if json_ld_image is None:
                json_ld_image = img
            seen_imgs.add(img)
            image_urls.append(img)
    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src") or img.get("data-original")
        if not src:
            continue
        resolved = urljoin(url, str(src).strip())
        if (
            resolved in seen_imgs
            or resolved.startswith("data:")
            or not resolved.startswith(("http://", "https://"))
            or _IMG_SKIP_RE.search(resolved)
        ):
            continue
        seen_imgs.add(resolved)
        image_urls.append(resolved)
        if len(image_urls) >= 8:
            break

    primary_spec_url = spec_links[0]["url"] if spec_links else None
    dom_specs, table_rows = _extract_dom_specs(soup)
    matrix_data = _extract_html_ordering_matrix(soup, title, primary_spec_url)
    merged_specs: dict[str, str] = {}
    for source_specs in (json_ld_specs, embedded_specs, dom_specs, micro_specs):
        for k, v in source_specs.items():
            if k not in merged_specs and not is_store_field(k, str(v)):
                merged_specs[k] = v

    if matrix_data.get("primary_model"):
        merged_specs.setdefault("model", str(matrix_data["primary_model"]))
    if matrix_data.get("primary_order"):
        merged_specs.setdefault("order_number", str(matrix_data["primary_order"]))

    has_matrix = bool(matrix_data.get("variant_skus"))
    sku, model_number, sku_from_url = _infer_sku(
        url,
        soup,
        json_ld_products,
        embedded_meta,
        merged_specs,
        allow_url_fallback=not has_matrix,
    )
    if has_matrix and not sku and matrix_data.get("primary_model"):
        sku = str(matrix_data["primary_model"])
    if has_matrix and not model_number and matrix_data.get("primary_model"):
        model_number = str(matrix_data["primary_model"])

    grain = "family" if len(matrix_data.get("variant_skus") or []) >= 2 else "sku"
    product_name = (
        (json_ld_products[0].get("name") if json_ld_products else None)
        or h1
        or embedded_meta.get("name")
        or og_title
        or title
    )
    description = (
        (json_ld_products[0].get("description") if json_ld_products else None)
        or embedded_meta.get("description")
        or meta_desc
        or ""
    )
    visible_text = _clean_text(soup.get_text(" ", strip=True), limit=max_text_chars)
    pack_size = _infer_pack_size(merged_specs, visible_text)
    valid_og_img = (
        og_image
        if og_image
        and og_image.startswith(("http://", "https://"))
        and not _IMG_SKIP_RE.search(og_image)
        else None
    )
    primary_image = json_ld_image or valid_og_img or (image_urls[0] if image_urls else og_image)

    out: dict[str, Any] = {
        "url": url,
        "sku": None if sku_from_url else sku,
        "model_number": model_number,
        "sku_from_url": sku_from_url,
        "url_sku_candidate": sku if sku_from_url else None,
        "grain": grain,
        "product_name": _clean_text(product_name, 400) or None,
        "description": _clean_text(description, 700),
        "category": (
            breadcrumbs[-2] if len(breadcrumbs) >= 2 else (breadcrumbs[0] if breadcrumbs else "")
        ),
        "subcategory": breadcrumbs[-1] if len(breadcrumbs) >= 2 else "",
        "breadcrumbs": breadcrumbs[:8],
        "image_url": primary_image,
        "spec_sheet_url": primary_spec_url,
        "pack_size": pack_size,
        "specifications": merged_specs,
        "title": title,
        "h1": h1,
        "og_image": og_image,
        "json_ld_products": json_ld_products[:5],
        "spec_links": spec_links,
        "image_urls": image_urls,
        "table_rows": table_rows[:40],
        "text_excerpt": visible_text,
    }
    if matrix_data:
        out["matrix_headers"] = matrix_data["matrix_headers"]
        out["variants"] = matrix_data["variants"]
        out["variant_skus"] = matrix_data["variant_skus"]
    return out


def pdf_bytes_to_text(pdf_bytes: bytes, *, max_chars: int = 200_000) -> str:
    """Convert PDF bytes to layout-preserving text using `pdftotext` when installed."""
    binary = shutil.which("pdftotext")
    if not binary or not pdf_bytes:
        return ""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=True) as tmp:
        tmp.write(pdf_bytes)
        tmp.flush()
        proc = subprocess.run(
            [binary, "-layout", tmp.name, "-"],
            check=False,
            capture_output=True,
            timeout=15,
        )
    if proc.returncode != 0:
        return ""
    return proc.stdout.decode("utf-8", errors="replace").strip()[:max_chars]


_PDF_ORDER_RE = re.compile(
    r"ordering\s+information|\bafl\s+no\.?|\bcatalog\s*(?:no\.?|number)|\bpart\s*(?:no\.?|number)|"
    r"\bmodel\s*(?:no\.?|number)|\border\s*(?:code|number)|^\s*[A-Z0-9][A-Z0-9._/\-]{3,32}\s{2,}",
    re.IGNORECASE,
)
_PDF_VARIANT_HEADER_RE = re.compile(
    r"\b(?:order\s+number|part\s+(?:no\.?|number)|catalog\s+(?:no\.?|number)|"
    r"cat\.?\s*no\.?|afl\s*no\.?|model\s+(?:no\.?|number)|item\s+(?:no\.?|number)|"
    r"ordering\s+code)\b",
    re.IGNORECASE,
)
_PDF_WRAP_HDR_TOP_RE = re.compile(
    r"\b(?:catalog|order|part|model|item|afl)\b",
    re.IGNORECASE,
)
_PDF_WRAP_HDR_BOT_RE = re.compile(r"\b(?:number|no\.?|code)\b", re.IGNORECASE)
_PDF_NOT_SKU_RE = re.compile(
    r"^(?:\d{2}\.\d{2}\.\d{4}|\d+(?:\.\d+)?(?:mm|cm|in|ft|kg|lb|lbs|v|vac|vdc|a|ma|w|kw|hz|khz|mhz|db|nm|kv)|"
    r"\d+/\d+|\d+\)|\d{1,2}|20[12]\d)$",
    re.IGNORECASE,
)
_PDF_SECTION_STOP_RE = re.compile(
    r"^(?:approvals|compliances|dimensions|diagrams|packaging|accessories|variants|web\s*links)\b",
    re.IGNORECASE,
)


def _extract_sku_from_cell(cell: str, *, prefer_right: bool = False) -> str | None:
    """Pull a real orderable SKU token from a PDF table cell, skipping bullets/units/dates."""
    tokens = [t.strip(",;()[]") for t in (cell or "").split()]
    valid: list[str] = []
    for tok in tokens:
        if (
            len(tok) < 3
            or len(tok) > 40
            or not _SKU_TOKEN_RE.match(tok)
            or not re.search(r"\d", tok)
            or _PDF_NOT_SKU_RE.match(tok)
        ):
            continue
        # Reject pure words with accidental digit punctuation like "1-pole" or "250V".
        if re.fullmatch(r"\d+(?:[-.]\d+)?[a-z]{1,4}", tok):
            continue
        valid.append(tok)
    if not valid:
        return None
    return valid[-1] if prefer_right else valid[0]


def _find_pdf_header_spans(lines: list[str], idx: int) -> tuple[list[list[Any]], int, int] | None:
    """Detect a 1- or 2-line wrapped PDF ordering table header at `lines[idx]`."""
    line = lines[idx]
    if not line.strip():
        return None
    direct = bool(_PDF_VARIANT_HEADER_RE.search(line))
    wrapped = False
    if not direct and _PDF_WRAP_HDR_TOP_RE.search(line):
        # Check next 1-2 lines for wrapped "NUMBER" / "NO." directly below "CATALOG" / "PART".
        for off in (1, 2):
            if idx + off < len(lines) and _PDF_WRAP_HDR_BOT_RE.search(lines[idx + off]):
                wrapped = True
                break
    if not direct and not wrapped:
        return None

    col_spans = [(m.start(), m.group(0).strip()) for m in re.finditer(r"\S+(?: \S+)*", line)]
    if len(col_spans) < 2:
        return None
    headers: list[list[Any]] = [list(span) for span in col_spans]

    data_start = idx + 1
    for look in range(idx + 1, min(idx + 4, len(lines))):
        nxt = lines[look]
        if not nxt.strip():
            # Allow a single blank line inside a wrapped header only if next line has NUMBER/NO.
            if (
                wrapped
                and look + 1 < len(lines)
                and _PDF_WRAP_HDR_BOT_RE.search(lines[look + 1])
            ):
                continue
            data_start = look + 1
            break
        # Once we already have a matched SKU header column, stop merging if this line holds a SKU.
        has_sku_hdr = any(_PDF_VARIANT_HEADER_RE.search(str(h)) for _, h in headers)
        toks = nxt.strip().split()
        if has_sku_hdr and toks and (
            _extract_sku_from_cell(toks[-1], prefer_right=True) is not None
            or _extract_sku_from_cell(toks[0], prefer_right=False) is not None
        ):
            data_start = look
            break
        for m in re.finditer(r"\S+(?: \S+)*", nxt):
            pos, frag = m.start(), m.group(0).strip()
            best_i = min(range(len(headers)), key=lambda i: abs(headers[i][0] - pos))
            if abs(headers[best_i][0] - pos) <= 10:
                prev = str(headers[best_i][1])
                if prev.endswith("-"):
                    headers[best_i][1] = prev[:-1] + frag
                else:
                    headers[best_i][1] = f"{prev} {frag}"
        data_start = look + 1

    sku_col = next(
        (i for i, (_, h) in enumerate(headers) if _PDF_VARIANT_HEADER_RE.search(str(h))),
        None,
    )
    if sku_col is None:
        return None
    return headers, sku_col, data_start


def _extract_pdf_order_lines(text: str, *, max_lines: int = 18) -> list[str]:
    lines: list[str] = []
    for raw in (text or "").splitlines():
        clean = " ".join(raw.split()).strip()
        if not clean or len(clean) < 6:
            continue
        if _PDF_ORDER_RE.search(raw):
            lines.append(clean[:180])
            if len(lines) >= max_lines:
                break
    return lines


def extract_pdf_catalog_data(
    text: str,
    *,
    url: str = "",
    preferred_sku: str | None = None,
    max_variants: int = 600,
) -> dict[str, Any]:
    """Deterministically extract technical specs AND exploded ordering-table variants from PDF."""
    specs: dict[str, str] = {}
    variants: list[dict[str, Any]] = []
    variant_skus: list[str] = []
    seen_skus: set[str] = set()
    if not text:
        return {"specs": specs, "variants": variants, "variant_skus": variant_skus}

    # Extract datasheet Series from `/datasheet/<SERIES>` URL path if present.
    path_parts = [p for p in urlsplit(url).path.split("/") if p]
    if len(path_parts) >= 2 and path_parts[-2].lower() == "datasheet":
        series = re.sub(r"\.pdf$", "", path_parts[-1], flags=re.IGNORECASE).removeprefix("typ_")
        if series:
            specs["Series"] = series

    lines = text.splitlines()

    # 1. Scan all pages for ordering / variants tables and explode every valid SKU row.
    idx = 0
    while idx < len(lines) and len(variants) < max_variants:
        hdr_info = _find_pdf_header_spans(lines, idx)
        if hdr_info is None:
            idx += 1
            continue
        headers, sku_col, data_start = hdr_info
        prefer_right = sku_col == len(headers) - 1
        sku_header = str(headers[sku_col][1])

        r_idx = data_start
        while r_idx < len(lines) and len(variants) < max_variants:
            rline = lines[r_idx]
            stripped = rline.strip()
            if not stripped:
                r_idx += 1
                continue
            low_r = stripped.lower()
            if low_r.startswith((
                "availability ",
                "packaging unit",
                "the specifications, descriptions",
                "notes:",
                "ordering information",
            )):
                break
            # Skip page headers/footers & repeated table header lines across page breaks.
            if (
                "\x0c" in rline
                or "https://" in low_r
                or "http://" in low_r
                or _PDF_VARIANT_HEADER_RE.search(rline)
                or re.fullmatch(r"\d{1,3}", stripped)
                or re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", stripped)
            ):
                r_idx += 1
                continue

            row_dict: dict[str, str] = {}
            for c_i, (start_col, h_name) in enumerate(headers):
                end_col = headers[c_i + 1][0] if c_i + 1 < len(headers) else len(rline)
                left = max(0, start_col - 4) if c_i > 0 else 0
                # Never slice a token mid-word when layout columns shift slightly across pages.
                if (
                    0 < left < len(rline)
                    and not rline[left].isspace()
                    and not rline[left - 1].isspace()
                ):
                    while left > 0 and not rline[left - 1].isspace():
                        left -= 1
                if (
                    0 < end_col < len(rline)
                    and not rline[end_col].isspace()
                    and not rline[end_col - 1].isspace()
                ):
                    while end_col < len(rline) and not rline[end_col].isspace():
                        end_col += 1
                cell = " ".join(rline[left:end_col].split()).strip()
                if cell:
                    row_dict[str(h_name)] = cell

            raw_sku_cell = row_dict.get(sku_header, "")
            sku_code = _extract_sku_from_cell(raw_sku_cell, prefer_right=prefer_right)
            # Handle per-page column drift when pdftotext narrows/widens later pages.
            if not sku_code and prefer_right and len(re.split(r"\s{2,}", stripped)) >= 2:
                sku_code = _extract_sku_from_cell(
                    re.split(r"\s{2,}", stripped)[-1], prefer_right=True
                )
            if sku_code:
                norm_key = sku_code.upper()
                if norm_key not in seen_skus:
                    seen_skus.add(norm_key)
                    row_specs = {
                        k: v for k, v in row_dict.items() if k != sku_header and v
                    }
                    variant_skus.append(sku_code)
                    variants.append({"sku": sku_code, "specs": row_specs})
                # In 2-column `Description | Part No.` tables, also capture leading model codes
                # like `FH-60-LT900 (900 um loose buffer tube)  S015181`.
                if len(headers) == 2:
                    other_h = str(headers[1 - sku_col][1])
                    other_cell = row_dict.get(other_h, "")
                    first_tok = other_cell.split()[0] if other_cell.split() else ""
                    lead_code = (
                        _extract_sku_from_cell(first_tok)
                        if ("-" in first_tok or "." in first_tok)
                        else None
                    )
                    if lead_code and lead_code.upper() not in seen_skus:
                        seen_skus.add(lead_code.upper())
                        variant_skus.append(lead_code)
                        variants.append({"sku": lead_code, "specs": {"part_number": sku_code}})
            r_idx += 1

        idx = max(idx + 1, r_idx)

    # 1b. Cross-tab ordering matrices inside `Ordering Information` sections (cells are part codes).
    in_ordering = False
    _matrix_code_re = re.compile(r"^[A-Z]{2,5}[0-9]{3,}[A-Z0-9\-/]*$")
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        low = stripped.lower()
        if "ordering information" in low:
            in_ordering = True
            continue
        if in_ordering and low.startswith(("notes:", "the specifications", "packaging unit")):
            in_ordering = False
            continue
        if not in_ordering:
            continue
        chunks = [c.strip() for c in re.split(r"\s{2,}", stripped) if c.strip()]
        code_hits = [c for c in chunks if _matrix_code_re.fullmatch(c)]
        if len(code_hits) >= 2:
            for code in code_hits:
                if code.upper() not in seen_skus and len(variants) < max_variants:
                    seen_skus.add(code.upper())
                    variant_skus.append(code)
                    variants.append({"sku": code, "specs": {"row_label": chunks[0]}})

    # Seed page-level specs with preferred (or first) exploded variant's columns.
    if variants:
        chosen = variants[0]
        if preferred_sku:
            norm_pref = re.sub(r"[^a-z0-9]", "", preferred_sku.lower())
            for v in variants:
                if norm_pref == re.sub(r"[^a-z0-9]", "", str(v["sku"]).lower()):
                    chosen = v
                    break
        for k, val in (chosen.get("specs") or {}).items():
            if k not in specs:
                specs[k] = val

    # 2. Parse `Technical Data` 1- or 2-column key-value block.
    in_tech = False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if re.fullmatch(r"technical\s+data", stripped, re.IGNORECASE):
            in_tech = True
            continue
        if in_tech and _PDF_SECTION_STOP_RE.match(stripped):
            break
        if not in_tech:
            continue
        parts = [p.strip() for p in re.split(r"\s{3,}", stripped) if p.strip()]
        if len(parts) == 2:
            k, v = parts
            if 2 <= len(k) <= 55 and len(v) <= 160 and not k.endswith("."):
                specs.setdefault(k, v)
        elif len(parts) == 4:
            for k, v in ((parts[0], parts[1]), (parts[2], parts[3])):
                if 2 <= len(k) <= 55 and len(v) <= 160 and not k.endswith("."):
                    specs.setdefault(k, v)

    return {"specs": specs, "variants": variants, "variant_skus": variant_skus}


def extract_pdf_specs(
    text: str,
    *,
    url: str = "",
    preferred_sku: str | None = None,
) -> dict[str, str]:
    """Deterministically extract technical specs & variant columns from layout PDF text."""
    return extract_pdf_catalog_data(text, url=url, preferred_sku=preferred_sku)["specs"]


def _unwrap_signify_val(field: Any) -> Any:
    if isinstance(field, dict) and "value" in field:
        return field["value"]
    return field


def _format_signify_filter_key(raw_key: str) -> str:
    k = raw_key.strip()
    k = re.sub(r"^FG_LP_", "", k, flags=re.IGNORECASE)
    k = re.sub(r"_RANGE$", "", k, flags=re.IGNORECASE)
    return k.replace("_", " ").strip().lower()


async def _enrich_from_discovered_api(
    url: str,
    api_info: dict[str, Any],
    evidence: dict[str, Any],
    http: httpx.AsyncClient,
) -> bool:
    """Enrich an SSR shell page via a dynamically discovered public product JSON API."""
    if api_info.get("kind") != "signify_product_search":
        return False
    endpoint = str(api_info.get("endpoint") or "")
    if not endpoint.startswith(("http://", "https://")):
        return False
    parsed = urlsplit(url)
    qs = parse_qs(parsed.query)
    item_code = (qs.get(str(api_info.get("id_query_param") or "item")) or [""])[0].strip()
    if not item_code:
        return False
    try:
        resp = await http.get(
            endpoint,
            params={str(api_info.get("query_param") or "filters"): f"sku:{item_code}"},
        )
        if not resp.is_success:
            return False
        payload = resp.json()
    except (httpx.HTTPError, ValueError):
        return False
    results = payload.get("results") if isinstance(payload, dict) else None
    if not isinstance(results, list) or not results or not isinstance(results[0], dict):
        return False

    item = results[0]
    specs = dict(evidence.get("specifications") or {})

    order_code = _unwrap_signify_val(item.get("displayed_order_code"))
    if isinstance(order_code, str) and order_code.strip():
        evidence["sku"] = order_code.strip()
    name = _unwrap_signify_val(item.get("name"))
    if isinstance(name, str) and name.strip():
        evidence["product_name"] = _clean_text(name, 400)
    img = _unwrap_signify_val(item.get("image"))
    if isinstance(img, str) and img.startswith(("http://", "https://")):
        evidence["image_url"] = img
        imgs = list(evidence.get("image_urls") or [])
        if img not in imgs:
            evidence["image_urls"] = [img, *imgs][:8]
    sheet = _unwrap_signify_val(item.get("spec_sheet"))
    if isinstance(sheet, str) and sheet.startswith(("http://", "https://")):
        evidence["spec_sheet_url"] = sheet

    for src_key, dst_key in (
        ("ies", "ies"),
        ("type", "type"),
        ("brand", "brand"),
        ("marketing_status", "marketing_status"),
        ("sku", "signify_catalog_id"),
    ):
        val = _unwrap_signify_val(item.get(src_key))
        if isinstance(val, str) and val.strip():
            specs[dst_key] = val.strip()
    if specs.get("brand"):
        specs.setdefault("site_brand_section", specs["brand"])

    fam_ids = _unwrap_signify_val(item.get("family_id"))
    if isinstance(fam_ids, list) and fam_ids and isinstance(fam_ids[0], str):
        specs["family_id"] = fam_ids[0].strip()
    elif isinstance(fam_ids, str) and fam_ids.strip():
        specs["family_id"] = fam_ids.strip()

    # Derive readable family name & site_category from URL path segments.
    segs = [s for s in parsed.path.split("/") if s]
    if "products" in segs:
        p_idx = segs.index("products")
        # Path: /en-us/products/<cat>/<subcat>/<leaf>/<brand>/<family>/<LP_CF_...>/family
        tail = segs[p_idx + 1 :]
        fam_idx = next((i for i, s in enumerate(tail) if s.startswith("LP_CF_")), -1)
        if fam_idx >= 2:
            fam_slug = tail[fam_idx - 1].replace("-", " ").title()
            specs.setdefault("family", fam_slug)
            specs.setdefault("family_name", fam_slug)
            cat_parts = [s.replace("-", " ").title() for s in tail[: max(0, fam_idx - 2)]]
            if cat_parts:
                specs.setdefault("site_category", " / ".join(cat_parts))

    fvals = _unwrap_signify_val(item.get("filter_values"))
    if isinstance(fvals, list):
        for entry in fvals:
            if not isinstance(entry, str) or ":" not in entry:
                continue
            rk, rv = entry.split(":", 1)
            k = _format_signify_filter_key(rk)
            v = rv.strip()
            if k and v:
                specs[k] = v

    evidence["specifications"] = specs
    return True


def _is_thin_or_blocked_html(evidence: dict[str, Any]) -> bool:
    title = str(evidence.get("title") or "").lower()
    h1 = str(evidence.get("h1") or "").lower()
    text = str(evidence.get("text_excerpt") or "")
    if any(
        tok in f"{title} {h1}"
        for tok in ("access denied", "you have been blocked", "attention required", "just a moment")
    ):
        return True
    return len(text) < 250 and not evidence.get("specifications") and not evidence.get("sku")


async def fetch_and_extract_pages(
    urls: list[str],
    *,
    concurrency: int = 6,
    concurrency_per_host: int = 2,
    min_host_interval: float = 0.0,
    fetch_primary_pdf: bool = False,
    pdf_excerpt_chars: int = 700,
    timeout: float = 25.0,
    proxy: str | None = None,
    playwright_fallback: bool = False,
    max_playwright_pages: int = 25,
    playwright_wait_seconds: float = 2.5,
    domain_memory: DomainMemory | None = None,
    reprobe_domains: bool = False,
    runtime: RuntimeProfile | None = None,
    browser_backend: str = "auto",
    client: httpx.AsyncClient | None = None,
    headed_fallback: bool | None = None,
) -> list[dict[str, Any]]:
    """Fetch and extract product URLs with persistent per-domain discovery & transport memory."""
    active_runtime = runtime or detect_runtime(
        browser_backend=None if browser_backend == "auto" else browser_backend
    )
    resolved_proxy, _proxy_src = resolve_proxy(proxy)
    owns_client = client is None
    http = client or httpx.AsyncClient(
        headers=_DEFAULT_HEADERS,
        timeout=timeout,
        follow_redirects=True,
    )
    proxy_http = (
        httpx.AsyncClient(
            headers=_DEFAULT_HEADERS,
            timeout=timeout,
            follow_redirects=True,
            proxy=resolved_proxy,
        )
        if resolved_proxy and client is None
        else None
    )
    sem = asyncio.Semaphore(max(1, concurrency))
    host_sems: dict[str, asyncio.Semaphore] = {}
    host_last: dict[str, float] = {}

    async def _respect_crawl_delay(host: str) -> None:
        """robots.txt crawl-delay: space requests to one host (caller holds its semaphore)."""
        if min_host_interval <= 0:
            return
        loop = asyncio.get_running_loop()
        wait = host_last.get(host, 0.0) + min_host_interval - loop.time()
        if wait > 0:
            await asyncio.sleep(wait)
        host_last[host] = loop.time()
    pdf_cache: dict[str, str] = {}

    async def _fetch_pdf_text(spec_url: str, *, prefer_proxy: bool = False) -> str:
        if spec_url in pdf_cache:
            return pdf_cache[spec_url]
        # In server mode, keep large PDFs off per-GB residential proxies unless direct fails.
        use_proxy_for_pdf = active_runtime.pdf_use_proxy and proxy_http is not None
        if not use_proxy_for_pdf:
            order = [http]
        elif prefer_proxy:
            order = [c for c in (proxy_http, http) if c is not None]
        else:
            order = [c for c in (http, proxy_http) if c is not None]
        for active_client in order:
            try:
                pdf_resp = await active_client.get(spec_url)
                ct = (pdf_resp.headers.get("content-type") or "").lower()
                is_pdf = "pdf" in ct or pdf_resp.content[:5] == b"%PDF-"
                if pdf_resp.is_success and is_pdf:
                    text = pdf_bytes_to_text(pdf_resp.content)
                    pdf_cache[spec_url] = text
                    return text
            except httpx.HTTPError:
                continue
        pdf_cache[spec_url] = ""
        return ""

    async def _attach_pdf(
        evidence: dict[str, Any], *, prefer_proxy: bool = False, parse_specs: bool = True
    ) -> int:
        spec_url = evidence.get("spec_sheet_url")
        if not fetch_primary_pdf or not isinstance(spec_url, str):
            return 0
        text = await _fetch_pdf_text(spec_url, prefer_proxy=prefer_proxy)
        if not text:
            return 0
        evidence["pdf_excerpt"] = " ".join(text.split())[:pdf_excerpt_chars]
        evidence["pdf_chars"] = len(text)
        order_lines = _extract_pdf_order_lines(text)
        if order_lines:
            evidence["pdf_order_lines"] = order_lines
        pdf_specs_added = 0
        if parse_specs:
            pdf_data = extract_pdf_catalog_data(
                text,
                url=str(evidence.get("requested_url") or evidence.get("url") or ""),
                preferred_sku=evidence.get("sku"),
            )
            pdf_variants = pdf_data.get("variants") or []
            if pdf_variants:
                existing_variants = list(evidence.get("variants") or [])
                existing_skus = list(evidence.get("variant_skus") or [])
                seen_v = {s.upper() for s in existing_skus}
                for v in pdf_variants:
                    code = str(v.get("sku") or "").strip()
                    if code and code.upper() not in seen_v:
                        seen_v.add(code.upper())
                        existing_skus.append(code)
                        existing_variants.append(v)
                evidence["variants"] = existing_variants[:600]
                evidence["variant_skus"] = existing_skus[:600]
                # Only treat as a multi-SKU family page when HTML doesn't already hold a rich
                # single-SKU spec page whose own part number is listed alongside siblings.
                rich_single_sku_page = (
                    len(evidence.get("specifications") or {}) >= 8
                    and bool(evidence.get("sku"))
                )
                if len(existing_skus) >= 2 and not rich_single_sku_page:
                    evidence["grain"] = "family"
                    if evidence.get("sku_from_url"):
                        evidence["sku"] = None

            existing_specs = dict(evidence.get("specifications") or {})
            if len(existing_specs) < 3:
                for k, v in (pdf_data.get("specs") or {}).items():
                    if k not in existing_specs:
                        existing_specs[k] = v
                        pdf_specs_added += 1
                if pdf_specs_added:
                    evidence["specifications"] = existing_specs
                    evidence["pdf_specs_count"] = pdf_specs_added
        return pdf_specs_added

    async def _fetch_http_once(
        url: str, *, use_proxy_first: bool = False
    ) -> tuple[httpx.Response | None, str, str | None, int | None, int | None]:
        """Fetch URL via direct/proxy HTTP and return response, transport, and statuses."""
        host = (urlsplit(url).hostname or "").lower()
        hsem = host_sems.setdefault(host, asyncio.Semaphore(max(1, concurrency_per_host)))
        async with sem, hsem:
            await _respect_crawl_delay(host)
            direct_st: int | None = None
            proxy_st: int | None = None
            last_error: str | None = None

            if use_proxy_first and proxy_http is not None:
                try:
                    p_resp = await proxy_http.get(url)
                    proxy_st = p_resp.status_code
                    return p_resp, "proxy_http", None, None, proxy_st
                except httpx.HTTPError as exc:
                    last_error = f"proxy: {exc}"
                    return None, "proxy_http", last_error, None, None

            resp: httpx.Response | None = None
            transport = "direct_http"
            try:
                resp = await http.get(url)
                direct_st = resp.status_code
            except httpx.HTTPError as exc:
                last_error = str(exc)

            needs_proxy = resp is None or resp.status_code in {401, 403, 406, 429, 503}
            if needs_proxy and proxy_http is not None:
                try:
                    p_resp = await proxy_http.get(url)
                    proxy_st = p_resp.status_code
                    if resp is None or p_resp.is_success:
                        resp = p_resp
                        transport = "proxy_http"
                        last_error = None
                except httpx.HTTPError as exc:
                    last_error = f"{last_error or ''}; proxy: {exc}".strip("; ")
            return resp, transport, last_error, direct_st, proxy_st

    def _error_row(
        url: str,
        *,
        final_url: str | None = None,
        status: int | None = None,
        transport: str = "direct_http",
        error: str = "transport_error",
    ) -> dict[str, Any]:
        return {
            "url": final_url or url,
            "requested_url": url,
            "fetched": False,
            "http_status": status,
            "transport": transport,
            "error": error,
        }

    # Group URLs by domain while retaining original positions.
    domain_indices: dict[str, list[int]] = {}
    for idx, u in enumerate(urls):
        dom = normalize_domain(u)
        domain_indices.setdefault(dom, []).append(idx)

    results: list[dict[str, Any] | None] = [None] * len(urls)
    pw_used = 0
    pw_fetcher: PlaywrightHtmlFetcher | None = None
    # Last resort for 401/403/Cloudflare, harness only: a visible local Chrome with a kept
    # profile. Never on a server. Opt out with CATALOG_HEADED_FALLBACK=0.
    headed_ok = (
        playwright_fallback
        and active_runtime.mode == "harness"
        and shutil.which("npx") is not None
        and (
            headed_fallback
            if headed_fallback is not None
            else os.environ.get("CATALOG_HEADED_FALLBACK", "1") != "0"
        )
    )
    headed_fetcher: PlaywrightMcpFetcher | None = None
    profile_root = DEFAULT_CACHE_DIR  # never next to the tracked domain memory in _shared/
    pw_lock = asyncio.Lock()

    async def _ensure_playwright() -> PlaywrightHtmlFetcher | None:
        nonlocal pw_fetcher
        if (
            not playwright_fallback
            or pw_used >= max_playwright_pages
            or active_runtime.browser_backend == "none"
        ):
            return None
        if pw_fetcher is None:
            fetcher = PlaywrightHtmlFetcher(
                proxy=resolved_proxy,
                timeout_seconds=22.0,
                backend=active_runtime.browser_backend,
                runtime=active_runtime,
            )
            await asyncio.wait_for(fetcher.__aenter__(), timeout=25.0)
            pw_fetcher = fetcher
        return pw_fetcher

    async def _ensure_headed() -> PlaywrightMcpFetcher | None:
        nonlocal headed_fetcher
        if not headed_ok:
            return None
        if headed_fetcher is None:
            fetcher = PlaywrightMcpFetcher(
                headed=True,
                user_data_dir=profile_root / "browser-profile",
                challenge_wait_seconds=60.0,
                timeout_seconds=90.0,
            )
            await asyncio.wait_for(fetcher.__aenter__(), timeout=60.0)
            headed_fetcher = fetcher
        return headed_fetcher

    async def _render_with_playwright(
        url: str, *, prefer_proxy: bool = False, headed: bool = False
    ) -> tuple[dict[str, Any] | None, str | None, str]:
        nonlocal pw_used
        async with pw_lock:
            try:
                pw = await (_ensure_headed() if headed else _ensure_playwright())
            except Exception as exc:
                return None, f"playwright_init: {exc}", ""
            if pw is None:
                return None, "playwright_unavailable_or_capped", ""
            if not headed:  # headed renders are rare last resorts; keep the headless budget
                pw_used += 1
            try:
                final_url, html = await asyncio.wait_for(
                    pw.fetch_html(url, wait_seconds=playwright_wait_seconds),
                    timeout=100.0 if headed else 28.0,
                )
            except Exception as exc:
                return None, str(exc) or exc.__class__.__name__, ""
        if not html:
            return None, "empty_html", ""
        ev = extract_compact_page_evidence(final_url, html)
        ev["requested_url"] = url
        ev["http_status"] = 200
        blocked = is_cloudflare_or_waf_html(html) or _is_thin_or_blocked_html(ev)
        ev["fetched"] = not blocked
        if headed:
            ev["transport"] = "playwright_headed"
        else:
            ev["transport"] = "playwright_proxy" if resolved_proxy else "playwright_direct"
        if blocked:
            ev["error"] = "Blocked or empty after Playwright render"
        else:
            await _attach_pdf(ev, prefer_proxy=prefer_proxy)
        return ev, None, html

    async def _escalate_blocked_page(url: str, profile: dict[str, Any]) -> dict[str, Any] | None:
        """A page blocked under a cached profile (sites block intermittently): try headless,
        then headed, and upgrade the shared profile so the domain's other pages follow."""
        if playwright_fallback and pw_used < max_playwright_pages:
            ev, _, _ = await _render_with_playwright(
                url, prefer_proxy=bool(profile.get("needs_proxy"))
            )
            if ev and ev.get("fetched"):
                profile.update(transport=ev["transport"], needs_js_render=True)
                return ev
        if headed_ok:
            ev, _, _ = await _render_with_playwright(url, headed=True)
            if ev and ev.get("fetched"):
                profile.update(
                    transport="playwright_headed", needs_js_render=True, needs_headed=True
                )
                return ev
        return None

    async def _extract_with_profile(url: str, profile: dict[str, Any]) -> dict[str, Any]:
        transport = str(profile.get("transport") or "direct_http")
        needs_proxy = bool(profile.get("needs_proxy"))
        if profile.get("needs_headed"):
            if not headed_ok:
                return _error_row(
                    url, status=403, transport="needs_headed", error="Needs a local headed browser"
                )
            ev, pw_err, _ = await _render_with_playwright(url, headed=True)
            return ev or _error_row(url, transport="playwright_error", error=pw_err or "failed")
        if transport == "blocked":
            return _error_row(
                url,
                status=403,
                transport="blocked_cached",
                error=f"Blocked ({profile.get('blocked_reason') or 'waf'})",
            )
        if (
            bool(profile.get("needs_js_render"))
            and playwright_fallback
            and pw_used < max_playwright_pages
        ):
            ev, pw_err, _ = await _render_with_playwright(url, prefer_proxy=needs_proxy)
            if ev is not None:
                return ev
            if pw_err:
                return _error_row(url, transport="playwright_error", error=pw_err)

        resp, used_transport, err, _, _ = await _fetch_http_once(url, use_proxy_first=needs_proxy)
        if resp is None:
            return _error_row(url, transport=used_transport, error=err or "transport_error")
        if not resp.is_success:
            if resp.status_code in _BLOCK_STATUSES:
                escalated = await _escalate_blocked_page(url, profile)
                if escalated is not None:
                    return escalated
            return _error_row(
                url,
                final_url=str(resp.url),
                status=resp.status_code,
                transport=used_transport,
                error=f"HTTP {resp.status_code}",
            )
        ev = extract_compact_page_evidence(str(resp.url), resp.text)
        ev["requested_url"] = url
        ev["http_status"] = resp.status_code
        ev["fetched"] = True
        ev["transport"] = used_transport

        api_info = profile.get("discovered_api") or discover_embedded_product_api(url, resp.text)
        if isinstance(api_info, dict):
            active_http = proxy_http if (needs_proxy and proxy_http is not None) else http
            if await _enrich_from_discovered_api(url, api_info, ev, active_http):
                ev["transport"] = "discovered_api"

        await _attach_pdf(ev, prefer_proxy=needs_proxy)
        return ev

    async def _discover_domain(dom: str, sample_url: str) -> tuple[dict[str, Any], dict[str, Any]]:
        """Probe URL #0 of an unknown domain and learn its optimal transport/extraction profile."""
        resp, used_transport, err, direct_st, proxy_st = await _fetch_http_once(sample_url)
        needs_proxy = used_transport == "proxy_http"
        signals: dict[str, Any] = {
            "direct_status": direct_st,
            "proxy_status": proxy_st,
            "runtime_mode": active_runtime.mode,
            "browser_backend": active_runtime.browser_backend,
        }

        # Case A: HTTP failed (e.g. 403 Cloudflare). Test Playwright once to verify block vs JS WAF.
        if resp is None or not resp.is_success:
            status = resp.status_code if resp is not None else None
            raw_html = resp.text if resp is not None else ""
            waf = is_cloudflare_or_waf_html(raw_html, status)
            row = _error_row(
                sample_url,
                final_url=str(resp.url) if resp is not None else sample_url,
                status=status,
                transport=used_transport,
                error=err or (f"HTTP {status}" if status else "transport_error"),
            )
            pw_err: str | None = None
            if playwright_fallback and pw_used < max_playwright_pages:
                pw_ev, pw_err, pw_html = await _render_with_playwright(
                    sample_url, prefer_proxy=needs_proxy
                )
                # Only a real render counts; a capped/unavailable one must not poison memory.
                signals["playwright_tried"] = pw_err != "playwright_unavailable_or_capped"
                if pw_ev and pw_ev.get("fetched"):
                    signals["playwright_specs"] = len(pw_ev.get("specifications") or {})
                    profile = {
                        "sample_url": sample_url,
                        "transport": pw_ev["transport"],
                        "needs_proxy": needs_proxy,
                        "needs_js_render": True,
                        "pdf_spec_fallback": bool(pw_ev.get("pdf_specs_count")),
                        "detected_platform": "js_rendered_waf_bypass",
                        "blocked_reason": None,
                        "signals": signals,
                    }
                    return profile, pw_ev
                if pw_html and is_cloudflare_or_waf_html(pw_html):
                    waf = True
            if headed_ok and (waf or status in {401, 403, 406, 429}):
                signals["headed_tried"] = True
                h_ev, h_err, _ = await _render_with_playwright(sample_url, headed=True)
                if h_ev and h_ev.get("fetched"):
                    profile = {
                        "sample_url": sample_url,
                        "transport": "playwright_headed",
                        "needs_proxy": False,
                        "needs_js_render": True,
                        "needs_headed": True,
                        "blocked_reason": None,
                        "detected_platform": "headed_browser_challenge",
                        "signals": signals,
                    }
                    return profile, h_ev
                pw_err = pw_err or h_err
            if pw_err:
                row["playwright_error"] = pw_err
            blocked_reason = (
                "cloudflare_challenge"
                if waf
                else (f"http_{status}" if status else "transport_error")
            )
            profile = {
                "sample_url": sample_url,
                "transport": "blocked" if waf or status in {401, 403} else used_transport,
                "needs_proxy": needs_proxy,
                "needs_js_render": False,
                "blocked_reason": blocked_reason,
                "detected_platform": "cloudflare_blocked" if waf else "error",
                "signals": signals,
            }
            return profile, row

        # Case B: HTTP 200 — extract static HTML first.
        html = resp.text
        ev = extract_compact_page_evidence(str(resp.url), html)
        ev["requested_url"] = sample_url
        ev["http_status"] = resp.status_code
        ev["fetched"] = True
        ev["transport"] = used_transport
        direct_spec_count = len(ev.get("specifications") or {})
        signals["direct_specs"] = direct_spec_count

        js_shell, js_reasons, discovered_api = detect_js_shell(sample_url, html, ev)
        signals["js_shell_detected"] = js_shell
        if js_reasons:
            signals["js_reasons"] = js_reasons

        platform = "ssr_html"
        final_transport = used_transport
        needs_js = False
        saved_api: dict[str, Any] | None = None

        # 1. Prefer discovered public JSON API over slow Playwright rendering!
        if discovered_api:
            active_http = proxy_http if (needs_proxy and proxy_http is not None) else http
            if await _enrich_from_discovered_api(sample_url, discovered_api, ev, active_http):
                signals["api_specs"] = len(ev.get("specifications") or {})
                final_transport = "discovered_api"
                platform = str(discovered_api.get("kind") or "discovered_api")
                saved_api = discovered_api
                ev["transport"] = "discovered_api"

        # 2. If HTML lacks specs but has a primary PDF datasheet, try PDF parsing BEFORE Playwright.
        pdf_specs_added = 0
        spec_url = ev.get("spec_sheet_url")
        has_pdf_link = isinstance(spec_url, str) and ".pdf" in spec_url.lower()
        if (
            saved_api is None
            and direct_spec_count < 3
            and has_pdf_link
            and len(ev.get("text_excerpt") or "") > 400
        ):
            pdf_specs_added = await _attach_pdf(ev, prefer_proxy=needs_proxy)
            if pdf_specs_added >= 2:
                signals["pdf_specs"] = pdf_specs_added
                platform = "pdf_datasheet"

        # 3. If still an unhydrated JS shell (no API or PDF rescue), probe 1 page via Playwright.
        if (
            saved_api is None
            and pdf_specs_added < 2
            and (js_shell or _is_thin_or_blocked_html(ev))
            and playwright_fallback
            and pw_used < max_playwright_pages
        ):
            pw_ev, pw_err, _ = await _render_with_playwright(sample_url, prefer_proxy=needs_proxy)
            if pw_ev and pw_ev.get("fetched"):
                pw_specs = len(pw_ev.get("specifications") or {})
                signals["playwright_specs"] = pw_specs
                direct_score = (
                    direct_spec_count,
                    int(bool(ev.get("sku"))),
                    len(ev.get("text_excerpt") or ""),
                )
                pw_score = (
                    pw_specs,
                    int(bool(pw_ev.get("sku"))),
                    len(pw_ev.get("text_excerpt") or ""),
                )
                if pw_specs > direct_spec_count or (
                    _is_thin_or_blocked_html(ev) and pw_score > direct_score
                ):
                    ev = pw_ev
                    needs_js = True
                    final_transport = str(pw_ev.get("transport") or "playwright_direct")
                    platform = "js_spa"
                else:
                    signals["note"] = "pw_probe_no_extra_specs"
            elif pw_err:
                signals["playwright_error"] = pw_err

        # 4. Attach primary PDF if not already attached above.
        if not ev.get("pdf_excerpt") and pdf_specs_added == 0:
            pdf_specs_added = await _attach_pdf(ev, prefer_proxy=needs_proxy)
            if pdf_specs_added:
                signals["pdf_specs"] = pdf_specs_added
                if direct_spec_count == 0 and saved_api is None and not needs_js:
                    platform = "pdf_datasheet"

        if platform == "ssr_html":
            if "var faspecs" in html:
                platform = "embedded_js_state"
            elif "itemtype=" in html.lower() and "schema.org/product" in html.lower():
                platform = "microdata_ecommerce"

        profile = {
            "sample_url": sample_url,
            "transport": final_transport,
            "grain": str(ev.get("grain") or "sku"),
            "needs_proxy": needs_proxy,
            "needs_js_render": needs_js,
            "pdf_spec_fallback": pdf_specs_added > 0,
            "blocked_reason": None,
            "detected_platform": platform,
            "discovered_api": saved_api,
            "signals": signals,
        }
        return profile, ev

    async def _process_domain(dom: str, indices: list[int]) -> None:
        cached = (
            domain_memory.get(dom)
            if (domain_memory is not None and not reprobe_domains)
            else None
        )
        if cached is not None and cached.get("blocked_reason"):
            # A failure learned without proxy/Playwright must not block a better-equipped run.
            sig = cached.get("signals") or {}
            gained_proxy = resolved_proxy is not None and sig.get("proxy_status") is None
            gained_browser = playwright_fallback and not sig.get("playwright_tried")
            gained_headed = headed_ok and not sig.get("headed_tried")
            if gained_proxy or gained_browser or gained_headed:
                cached = None
        if cached is None:
            first_idx = indices[0]
            profile, first_ev = await _discover_domain(dom, urls[first_idx])
            results[first_idx] = first_ev
            if domain_memory is not None:
                profile = domain_memory.upsert(dom, profile)
                domain_memory.save()
            rest_indices = indices[1:]
        else:
            profile = cached
            rest_indices = indices

        if rest_indices:
            if bool(profile.get("needs_js_render")) and playwright_fallback:
                for idx in rest_indices:
                    results[idx] = await _extract_with_profile(urls[idx], profile)
            else:
                rest_rows = await asyncio.gather(
                    *(_extract_with_profile(urls[idx], profile) for idx in rest_indices)
                )
                for idx, row in zip(rest_indices, rest_rows, strict=True):
                    results[idx] = row
            if domain_memory is not None:
                domain_memory.upsert(dom, profile)  # keep any per-page escalation

    try:
        await asyncio.gather(*(_process_domain(dom, idxs) for dom, idxs in domain_indices.items()))

        if domain_memory is not None:
            domain_memory.save()

        return [r for r in results if r is not None]
    finally:
        if pw_fetcher is not None:
            with contextlib.suppress(Exception):
                await pw_fetcher.__aexit__(None, None, None)
        if headed_fetcher is not None:
            with contextlib.suppress(Exception):
                await headed_fetcher.__aexit__(None, None, None)
        if owns_client:
            await http.aclose()
        if proxy_http is not None:
            await proxy_http.aclose()


async def probe_free_platform(
    domain_or_url: str,
    *,
    client: httpx.AsyncClient | None = None,
    proxy: str | None = None,
    timeout: float = 15.0,
) -> dict[str, Any]:
    """Probe a manufacturer site for free crawl strategies; report transport errors explicitly."""
    origin = _normalize_origin(domain_or_url)
    resolved_proxy, _ = resolve_proxy(proxy)
    owns_client = client is None
    http = client or httpx.AsyncClient(
        headers=_DEFAULT_HEADERS,
        timeout=timeout,
        follow_redirects=True,
        proxy=resolved_proxy,
    )
    redacted_proxy = redact_proxy_url(resolved_proxy)
    errors: list[str] = []
    try:
        robots_sitemaps: list[str] = []
        robots_disallow_all = False
        robots_status: int | None = None
        try:
            r = await http.get(f"{origin}/robots.txt")
            robots_status = r.status_code
            if r.is_success:
                in_star = False
                for raw_line in r.text.splitlines():
                    line = raw_line.split("#", 1)[0].strip()
                    low = line.lower()
                    if low.startswith("user-agent:"):
                        in_star = line.split(":", 1)[1].strip() == "*"
                    elif in_star and low.startswith("disallow:"):
                        if line.split(":", 1)[1].strip() == "/":
                            robots_disallow_all = True
                    elif low.startswith("sitemap:"):
                        sm = line.split(":", 1)[1].strip()
                        if sm:
                            robots_sitemaps.append(sm)
        except httpx.HTTPError as exc:
            errors.append(f"robots.txt: {exc}")

        if robots_disallow_all:
            return {
                "origin": origin,
                "recommended_strategy": "blocked",
                "blocker_reason": "robots",
                "robots_status": robots_status,
                "sitemaps": robots_sitemaps,
                "errors": errors,
            }

        # 1. Check Shopify public products JSON API (free & complete)
        try:
            r = await http.get(f"{origin}/products.json", params={"limit": 5})
            if r.is_success:
                data = r.json()
                if isinstance(data, dict) and isinstance(data.get("products"), list):
                    return {
                        "origin": origin,
                        "recommended_strategy": "shopify-json",
                        "sample_count": len(data["products"]),
                        "sitemaps": robots_sitemaps,
                        "errors": errors,
                    }
        except (httpx.HTTPError, ValueError) as exc:
            if isinstance(exc, httpx.HTTPError):
                errors.append(f"products.json: {exc}")

        # 2. Check WooCommerce Store API (free & complete)
        try:
            r = await http.get(
                f"{origin}/wp-json/wc/store/v1/products", params={"per_page": 5}
            )
            if r.is_success:
                data = r.json()
                if isinstance(data, list) and data and isinstance(data[0], dict):
                    return {
                        "origin": origin,
                        "recommended_strategy": "woocommerce",
                        "sample_count": len(data),
                        "sitemaps": robots_sitemaps,
                        "errors": errors,
                    }
        except (httpx.HTTPError, ValueError) as exc:
            if isinstance(exc, httpx.HTTPError):
                errors.append(f"woocommerce: {exc}")

        # 3. Check direct HTML + sitemap availability
        home_status: int | None = None
        home_bytes = 0
        try:
            r = await http.get(origin)
            home_status = r.status_code
            home_bytes = len(r.text or "")
        except httpx.HTTPError as exc:
            errors.append(f"home: {exc}")

        if not robots_sitemaps:
            try:
                r = await http.get(f"{origin}/sitemap.xml")
                low_body = r.text.lower()
                if r.is_success and ("<urlset" in low_body or "<sitemapindex" in low_body):
                    robots_sitemaps.append(f"{origin}/sitemap.xml")
            except httpx.HTTPError as exc:
                errors.append(f"sitemap.xml: {exc}")

        # Never silently claim "direct" when all network probes failed!
        if robots_status is None and home_status is None and not robots_sitemaps:
            return {
                "origin": origin,
                "recommended_strategy": "error",
                "blocker_reason": "transport_error",
                "robots_status": None,
                "home_status": None,
                "home_bytes": 0,
                "sitemaps": [],
                "errors": errors,
            }

        if home_status in {401, 403}:
            return {
                "origin": origin,
                "recommended_strategy": "blocked",
                "blocker_reason": "login" if home_status == 401 else "waf_or_403",
                "robots_status": robots_status,
                "home_status": home_status,
                "home_bytes": home_bytes,
                "sitemaps": robots_sitemaps[:20],
                "errors": errors,
            }

        return {
            "origin": origin,
            "recommended_strategy": "direct",
            "proxy": redacted_proxy,
            "robots_status": robots_status,
            "home_status": home_status,
            "home_bytes": home_bytes,
            "sitemaps": robots_sitemaps[:20],
            "errors": errors,
        }
    finally:
        if owns_client:
            await http.aclose()


def count_live_runs(runs_payload: dict[str, Any] | list[dict[str, Any]]) -> int:
    """Count queued/running catalog runs from `GET /example/inventory/jobs`."""
    rows = runs_payload if isinstance(runs_payload, list) else (
        runs_payload.get("runs") or runs_payload.get("items") or []
    )
    return sum(
        1
        for row in rows
        if isinstance(row, dict) and str(row.get("status") or "").lower() in _ACTIVE_RUN_STATUSES
    )


def plan_free_gather(
    pipeline: dict[str, Any],
    runs_payload: dict[str, Any] | list[dict[str, Any]],
    *,
    slugs: list[str] | None = None,
    max_runs: int = 4,
    max_live_runs: int = MAX_LIVE_RUNS,
) -> dict[str, Any]:
    """Select only free, demand-ranked gather stages within the service concurrency cap."""
    live = count_live_runs(runs_payload)
    headroom = max(0, max_live_runs - live)
    rows = list(pipeline.get("rows") or [])
    if slugs:
        wanted = {s.strip() for s in slugs if s.strip()}
        rows = [r for r in rows if str(r.get("slug")) in wanted]

    selected: list[dict[str, Any]] = []
    skipped_paid: list[dict[str, Any]] = []
    skipped_other: list[dict[str, Any]] = []

    for row in rows:
        slug = str(row.get("slug") or "")
        stage = str(row.get("blocking_stage") or "").strip()
        if not stage:
            continue
        if stage in PAID_STAGES:
            skipped_paid.append({
                "slug": slug,
                "blocking_stage": stage,
                "reason": "Paid or scrape stage requires recon or explicit Firecrawl approval",
            })
            continue
        if stage not in FREE_STAGES:
            skipped_other.append({
                "slug": slug,
                "blocking_stage": stage,
                "reason": "Not in free gather allowlist",
            })
            continue
        if len(selected) < min(max_runs, headroom):
            selected.append({
                "slug": slug,
                "blocking_stage": stage,
                "stages": [stage],
                "rep_firms": row.get("rep_firms"),
                "criteria": row.get("criteria"),
            })

    return {
        "live_runs": live,
        "max_live_runs": max_live_runs,
        "headroom": headroom,
        "blocked_by_cap": headroom == 0,
        "selected": selected,
        "skipped_paid": skipped_paid,
        "skipped_other": skipped_other,
    }


def summarize_criteria_delta(
    before_row: dict[str, Any] | None, after_row: dict[str, Any] | None
) -> dict[str, Any]:
    """Compare before/after `criteria[].verdict` and `pct` for a manufacturer."""
    def _index(row: dict[str, Any] | None) -> dict[str, dict[str, Any]]:
        if not isinstance(row, dict):
            return {}
        return {
            str(c.get("stage")): {"pct": c.get("pct"), "verdict": c.get("verdict")}
            for c in (row.get("criteria") or [])
            if isinstance(c, dict) and c.get("stage")
        }

    b = _index(before_row)
    a = _index(after_row)
    changes: dict[str, dict[str, Any]] = {}
    for stage in sorted(set(b) | set(a)):
        before_val = b.get(stage, {})
        after_val = a.get(stage, {})
        if before_val != after_val:
            changes[stage] = {"before": before_val, "after": after_val}
    return {"changed": changes, "after": a}
