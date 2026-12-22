"""HTML-only transport and declarative reads for site playbooks."""

import hashlib
import json
import re
import time
from pathlib import Path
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

    async def evaluate_step(self, step: dict) -> dict:
        if step.get("do") != "read" or step.get("within") or step.get("pairs"):
            return {"ok": False, "values": [], "why": "requires browser DOM"}
        results = []
        attr = step.get("attr", "text")
        for element in self.soup.select(step.get("css") or "body"):
            text = element.get_text(" ", strip=True)
            if step.get("text") and not re.search(step["text"], text, re.I):
                continue
            if step.get("label"):
                row = element.find_parent(["tr", "li", "div"])
                label = row.get_text(" ", strip=True) if row else text
                if not re.search(step["label"], label, re.I):
                    continue
            value = text if attr == "text" else element.get(attr, "")
            if attr in {"href", "src"} and value:
                value = urljoin(self.url, value)
            if match_pattern := step.get("extract"):
                hit = re.search(match_pattern, str(value), re.I)
                value = (hit.group(1) if hit.lastindex else hit.group(0)).strip() if hit else ""
            if value and value not in results:
                results.append(value)
        if not step.get("all"):
            results = results[:1]
        return {"ok": bool(results), "values": results, "why": "no matching HTML value"}
