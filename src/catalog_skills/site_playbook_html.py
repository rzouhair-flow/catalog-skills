"""HTML-only transport and declarative reads for site playbooks."""

import hashlib
import json
import re
import time
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup

from .domain_memory import is_cloudflare_or_waf_html
from .spec_resolve import Fetcher

HTML_TYPES = {"text/html", "application/xhtml+xml"}
MAX_HTML_BYTES = 8_000_000
COOLDOWN_SECONDS = 45 * 60


def _soup(html: str) -> BeautifulSoup:
    # like a browser, keep the first of duplicate attributes: <img class="a" ... class="b">
    # must still match img.a (LSI's img.additional-option)
    return BeautifulSoup(html, "html.parser", on_duplicate_attribute="ignore")


def _element_text(element: Any) -> str:
    return element.get_text(" ", strip=True) or str(element.get("aria-label") or "").strip()


def _closest_row(element: Any) -> Any:
    node = element
    while node is not None and getattr(node, "name", None):
        if node.name in {"tr", "li", "div"}:
            return node
        cls = " ".join(node.get("class") or [])
        if "row" in cls or "item" in cls:
            return node
        node = node.parent
    return element


class SiteCooldown(RuntimeError):
    """The job must stop before requesting another page on this origin."""


class HtmlPlaybookBrowser:
    def __init__(self, client: httpx.AsyncClient, cache: Path, delay: float) -> None:
        self.fetcher = Fetcher(client, cache, delay=delay)
        self.cache = cache
        self.url = ""
        self.status = None
        self.soup = BeautifulSoup("", "html.parser")
        self.robots: dict[str, RobotFileParser] = {}
        self.requests = 0

    def _hold_path(self, host: str) -> Path:
        key = hashlib.sha256(host.encode()).hexdigest()[:24]
        return self.cache / f"{key}.cooldown.json"

    def _hold(self, url: str, reason: str) -> None:
        hold = self._hold_path(urlsplit(url).netloc)
        hold.parent.mkdir(parents=True, exist_ok=True)
        hold.write_text(json.dumps({
            "url": url, "reason": reason, "retry_after_epoch": time.time() + COOLDOWN_SECONDS,
        }))
        raise SiteCooldown(f"{reason}: {url}")

    async def _response(self, url: str, *, robots: bool = False) -> tuple[int, bytes, str]:
        host = urlsplit(url).netloc
        await self.fetcher._wait(host)
        self.requests += 1
        async with self.fetcher.client.stream("GET", url, follow_redirects=False) as response:
            status = response.status_code
            if status in {401, 403, 429} or response.headers.get("cf-mitigated") == "challenge":
                self._hold(url, f"HTTP {status} or challenge")
            media_type = response.headers.get("content-type", "").split(";", 1)[0].strip().lower()
            allowed = {"text/plain", *HTML_TYPES} if robots else HTML_TYPES
            attachment = "attachment" in response.headers.get("content-disposition", "").lower()
            if status != 200 or media_type not in allowed or attachment:
                return status if status != 200 else 0, b"", media_type
            body = bytearray()
            async for chunk in response.aiter_bytes():
                body.extend(chunk)
                if len(body) > MAX_HTML_BYTES:
                    return 0, b"", media_type
            html = body.decode("utf-8", errors="replace")
            if is_cloudflare_or_waf_html(html, status):
                self._hold(url, "challenge page")
            return status, bytes(body), media_type

    async def _allowed(self, url: str) -> bool:
        parts = urlsplit(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        if origin not in self.robots:
            status, body, _ = await self._response(f"{origin}/robots.txt", robots=True)
            rules = RobotFileParser()
            if status not in {200, 404, 410}:
                rules.disallow_all = True
            else:
                rules.parse(body.decode("utf-8", errors="replace").splitlines())
            self.robots[origin] = rules
        return self.robots[origin].can_fetch("*", url)

    async def goto(self, url: str) -> None:
        self.url = url
        self.soup = BeautifulSoup("", "html.parser")
        parsed = urlsplit(url)
        self.status = None
        path = self.fetcher._path(url, ".html")
        meta = self.fetcher._path(url, ".meta.json")
        if path.exists() and meta.exists():
            saved = json.loads(meta.read_text())
            media_type = saved.get("type", "").split(";", 1)[0].strip().lower()
            if saved["status"] != 200 or media_type in HTML_TYPES:
                self.status = saved["status"]
                if self.status == 200:
                    self.soup = _soup(path.read_text(errors="replace"))
                return
        # A cooldown holds live requests only: a cached page above was read without one.
        hold = self._hold_path(parsed.netloc)
        if hold.exists():
            entry = json.loads(hold.read_text())
            if time.time() < entry["retry_after_epoch"]:
                raise SiteCooldown(f"cooldown active: {entry['reason']}: {entry['url']}")
        if parsed.scheme != "https" or not await self._allowed(url):
            self.status = "robots_or_scheme_disallowed"
            return
        status, body, media_type = await self._response(url)
        self.status = status
        if status in {200, 404, 410}:
            self.fetcher._store(url, ".html", url, status, body, media_type)
        if status == 200:
            self.soup = _soup(body.decode("utf-8", errors="replace"))

    def _jsonld_step(self, step: dict) -> dict:
        nodes: list[dict[str, Any]] = []

        def walk(node: Any) -> None:
            if isinstance(node, list):
                for item in node:
                    walk(item)
            elif isinstance(node, dict):
                nodes.append(node)
                for value in node.values():
                    walk(value)

        for script in self.soup.select('script[type="application/ld+json"]'):
            try:
                walk(json.loads(script.get_text()))
            except ValueError:
                continue

        def get(obj: Any, path: str) -> list[Any]:
            acc: list[Any] = [obj]
            for key in path.split("."):
                nxt: list[Any] = []
                for item in acc:
                    if isinstance(item, dict):
                        val = item.get(key)
                        if isinstance(val, list):
                            nxt.extend(val)
                        elif val is not None:
                            nxt.append(val)
                acc = nxt
            return acc

        step_type = step.get("type")
        types = ("undefined" if step_type is None else str(step_type)).split("|")
        key = "undefined" if step.get("key") is None else str(step.get("key"))
        vals: list[str] = []
        for node in nodes:
            raw_type = node.get("@type")
            node_types = (
                raw_type if isinstance(raw_type, list) else ([raw_type] if raw_type else [])
            )
            if not any(t in types for t in node_types):
                continue
            for value in get(node, key):
                if isinstance(value, (dict, list)):
                    continue
                text = ("true" if value else "false") if isinstance(value, bool) else str(value)
                if text.strip():
                    vals.append(text)
        return {
            "ok": bool(vals),
            "values": vals if step.get("all") else vals[:1],
            "why": "" if vals else f"no {step_type}.{step.get('key')}",
        }

    async def evaluate_step(self, step: dict) -> dict:
        if step.get("do") == "jsonld":
            return self._jsonld_step(step)
        if step.get("do") != "read" or step.get("within"):
            return {"ok": False, "values": [], "why": "requires browser DOM"}
        pairs = step.get("pairs")
        if pairs is not None and (
            not isinstance(pairs, (list, tuple))
            or len(pairs) < 2
            or not all(isinstance(sel, str) and sel.strip() for sel in pairs[:2])
        ):
            return {"ok": False, "values": [], "why": "invalid pairs selector"}
        results: list[Any] = []
        attr = step.get("attr", "text")
        pick = step.get("pick")
        for element in self.soup.select(step.get("css") or "body"):
            text = _element_text(element)
            if step.get("text") and not re.search(step["text"], text, re.I):
                continue
            if step.get("label"):
                label_re = step["label"]
                row = _closest_row(element)
                prev = row.find_previous_sibling(True) if row is not None else None
                row_text = _element_text(row)[:200] if row is not None else text
                prev_text = _element_text(prev)[:80] if prev is not None else ""
                if not (
                    re.search(label_re, text, re.I)
                    or re.search(label_re, row_text, re.I)
                    or (prev_text and re.search(label_re, prev_text, re.I))
                ):
                    continue
            if pairs:
                label_el = element.select_one(pairs[0])
                value_el = element.select_one(pairs[1])
                value: Any = (
                    [_element_text(label_el), _element_text(value_el)]
                    if label_el is not None and value_el is not None and label_el is not value_el
                    else []
                )
            else:
                value = text if attr == "text" else element.get(attr, "")
                if attr in {"href", "src"} and value:
                    value = urljoin(self.url, value)
            if pick is not None and isinstance(value, list):
                valid_pick = isinstance(pick, int) and not isinstance(pick, bool)
                value = value[pick] if valid_pick and 0 <= pick < len(value) else None
            if match_pattern := step.get("extract"):
                if value is None:
                    value = ""
                else:
                    subject = (
                        ",".join(str(x) for x in value) if isinstance(value, list) else str(value)
                    )
                    hit = re.search(match_pattern, subject, re.I)
                    if hit:
                        group1 = hit.group(1) if hit.lastindex else None
                        value = (group1 if group1 is not None else hit.group(0)).strip()
                    else:
                        value = ""
            keep = (
                bool(value)
                if isinstance(value, list)
                else (value is not None and bool(str(value).strip()))
            )
            if keep and value not in results:
                results.append(value)
        if not step.get("all"):
            results = results[:1]
        return {
            "ok": bool(results),
            "values": results,
            "why": "" if results else "no matching HTML value",
        }
