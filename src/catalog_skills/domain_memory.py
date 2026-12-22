"""Persistent domain discovery memory and safe proxy configuration (zero LangGraph).

Learns and caches per-domain transport and extraction playbooks:
- direct HTTP vs proxy HTTP (e.g. HTTP 406/403 sites rescued by proxy)
- JS rendering needed vs unnecessary (SPA shell detection + 1-URL Playwright probe)
- discovered public product JSON APIs (e.g. Signify/AEM productSearchUrl)
- PDF-first technical datasheet parsing
- hard anti-bot / Cloudflare blocks (short-circuited instead of hammering)
"""

from __future__ import annotations

import contextlib
import json
import os
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

from .playwright_fetch import normalize_proxy_url, redact_proxy_url

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CACHE_DIR = REPO_ROOT / "runs" / "_cache"  # pages, browser profiles, proxy: ignored
DEFAULT_DOMAIN_MEMORY_PATH = REPO_ROOT / "_shared" / "domain-profiles.json"  # tracked factory
DEFAULT_PROXY_CONFIG_PATH = DEFAULT_CACHE_DIR / "proxy.json"

_CLOUDFLARE_TOKENS = (
    "just a moment",
    "attention required",
    "cf-browser-verification",
    "challenge-platform",
    "cloudflare",
    "access denied",
    "you have been blocked",
    "enable javascript and cookies to continue",
)
_SPA_MARKERS = (
    "window.__initial_state__",
    "window.__nuxt__",
    "__next_data__",
    "self.__next_f.push",
    "data-reactroot",
    "ng-version=",
    'id="__next"',
    'id="root"',
    'id="app"',
    "productsearchurl",
)
_SIGNIFY_SEARCH_RE = re.compile(
    r'productSearchUrl\s*:\s*"([^"]+)"',
    re.IGNORECASE,
)


def normalize_domain(url_or_domain: str) -> str:
    """Normalize a URL or hostname to lowercase without leading `www.`."""
    text = (url_or_domain or "").strip()
    if not text:
        return ""
    host = urlsplit(text).hostname if "://" in text else text.split("/", 1)[0].split(":", 1)[0]
    return (host or "").lower().removeprefix("www.")


def _utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def load_saved_proxy(config_path: Path | None = None) -> str | None:
    """Read a locally saved gitignored proxy entry from `runs/_cache/proxy.json`."""
    path = config_path or DEFAULT_PROXY_CONFIG_PATH
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    raw = data.get("proxy") if isinstance(data, dict) else None
    return normalize_proxy_url(str(raw)) if raw else None


def save_proxy_config(raw_proxy: str, config_path: Path | None = None) -> dict[str, Any]:
    """Validate and save a local proxy entry with owner-only permissions (0600)."""
    normalized = normalize_proxy_url(raw_proxy)
    if not normalized:
        raise ValueError("Proxy value cannot be empty")
    path = config_path or DEFAULT_PROXY_CONFIG_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "proxy": normalized,
        "redacted": redact_proxy_url(normalized),
        "updated_at": _utc_now(),
    }
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    with contextlib.suppress(OSError):
        os.chmod(path, 0o600)
    return {
        "path": str(path),
        "redacted": payload["redacted"],
        "updated_at": payload["updated_at"],
    }


def clear_proxy_config(config_path: Path | None = None) -> bool:
    """Delete the locally saved proxy config file if present."""
    path = config_path or DEFAULT_PROXY_CONFIG_PATH
    if path.is_file():
        path.unlink()
        return True
    return False


def resolve_proxy(
    explicit_proxy: str | None = None,
    *,
    config_path: Path | None = None,
) -> tuple[str | None, str]:
    """Resolve proxy in priority order: explicit arg -> env var -> local proxy.json."""
    if explicit_proxy:
        return normalize_proxy_url(explicit_proxy), "arg"
    env_val = os.environ.get("CATALOG_HTTP_PROXY") or os.environ.get("HTTPS_PROXY")
    if env_val:
        return normalize_proxy_url(env_val), "env"
    saved = load_saved_proxy(config_path)
    if saved:
        return saved, "config"
    return None, "none"


def is_cloudflare_or_waf_html(html: str, status_code: int | None = None) -> bool:
    """Return True when HTML or status indicates an anti-bot/Cloudflare challenge page."""
    low = (html or "")[:20_000].lower()
    if status_code in {403, 503} and any(tok in low for tok in _CLOUDFLARE_TOKENS):
        return True
    if "<title>just a moment...</title>" in low or "cf-browser-verification" in low:
        return True
    return "attention required! | cloudflare" in low or "challenge-platform" in low


def discover_embedded_product_api(url: str, html: str) -> dict[str, Any] | None:
    """Detect public product JSON APIs advertised inside an SSR/SPA page."""
    if not html:
        return None
    m = _SIGNIFY_SEARCH_RE.search(html)
    if m:
        endpoint = m.group(1).replace("\\u002F", "/").replace("\\/", "/")
        if endpoint.startswith(("http://", "https://")):
            parsed = urlsplit(url)
            qs = parse_qs(parsed.query)
            item_code = (qs.get("item") or [""])[0].strip()
            family_match = re.search(r"/(LP_CF_[A-Z0-9_]+)/", parsed.path)
            return {
                "kind": "signify_product_search",
                "endpoint": endpoint,
                "query_param": "filters",
                "id_query_param": "item",
                "sample_item": item_code or None,
                "sample_family_id": family_match.group(1) if family_match else None,
            }
    return None


_UNRENDERED_TEMPLATE_RE = re.compile(r"\{\{[A-Za-z0-9_.()\[\]\s'-]{2,90}\}\}")


def detect_js_shell(
    url: str,
    html: str,
    evidence: dict[str, Any],
) -> tuple[bool, list[str], dict[str, Any] | None]:
    """Deterministically detect whether an HTTP-200 HTML page is an unhydrated JS/SPA shell."""
    reasons: list[str] = []
    specs = evidence.get("specifications") or {}
    text = str(evidence.get("text_excerpt") or "")
    low_html = (html or "").lower()

    discovered_api = discover_embedded_product_api(url, html)
    if discovered_api and not specs:
        reasons.append(f"embedded_api:{discovered_api['kind']}")

    if is_cloudflare_or_waf_html(html):
        reasons.append("waf_or_cloudflare_challenge")
        return True, reasons, discovered_api

    template_hits = _UNRENDERED_TEMPLATE_RE.findall((html or "")[:200_000])
    if len(set(template_hits)) >= 3 or 'ng-attr-content="{{' in low_html:
        reasons.append(f"unrendered_template_bindings({len(set(template_hits))})")

    parsed = urlsplit(url)
    frag_qs = parse_qs(parsed.fragment)
    for key in ("pn", "sku", "item", "variant", "part"):
        fvals = [v.strip() for v in frag_qs.get(key, []) if v.strip()]
        if fvals and fvals[0].lower() not in text.lower():
            reasons.append(f"fragment_{key}_missing_from_ssr_text")

    if specs and not reasons:
        return False, reasons, discovered_api

    script_count = low_html.count("<script")
    matched_markers = [m for m in _SPA_MARKERS if m in low_html]
    if len(text) < 400 and script_count >= 3:
        reasons.append(f"thin_text({len(text)}c)_with_{script_count}_scripts")

    qs = parse_qs(parsed.query)
    for key in ("item", "sku", "variant", "part", "product"):
        vals = [v.strip() for v in qs.get(key, []) if v.strip()]
        if vals and vals[0].lower() not in text.lower():
            reasons.append(f"query_{key}_missing_from_ssr_text")

    if matched_markers and (not evidence.get("sku") or len(text) < 1200):
        reasons.append(f"spa_markers:{','.join(matched_markers[:3])}")

    return bool(reasons), reasons, discovered_api


class DomainMemory:
    """JSON-backed per-domain transport and extraction profile cache."""

    def __init__(self, path: Path | None = None) -> None:
        self.path = path or DEFAULT_DOMAIN_MEMORY_PATH
        self._data: dict[str, dict[str, Any]] = {}
        self.load()

    def load(self) -> None:
        if not self.path.is_file():
            self._data = {}
            return
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self._data = {}
            return
        domains = raw.get("domains") if isinstance(raw, dict) else None
        if isinstance(domains, dict):
            self._data = {
                normalize_domain(k): dict(v)
                for k, v in domains.items()
                if isinstance(v, dict) and normalize_domain(k)
            }

    def save(self) -> Path:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "version": 1,
            "updated_at": _utc_now(),
            "count": len(self._data),
            "domains": dict(sorted(self._data.items())),
        }
        self.path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        return self.path

    def get(self, url_or_domain: str) -> dict[str, Any] | None:
        key = normalize_domain(url_or_domain)
        entry = self._data.get(key)
        return dict(entry) if entry is not None else None

    def upsert(self, url_or_domain: str, profile: dict[str, Any]) -> dict[str, Any]:
        key = normalize_domain(url_or_domain)
        if not key:
            raise ValueError(f"Invalid domain: {url_or_domain!r}")
        existing = dict(self._data.get(key) or {})
        merged = {
            "transport": "direct_http",
            "grain": "sku",
            "needs_proxy": False,
            "needs_js_render": False,
            "pdf_spec_fallback": False,
            "blocked_reason": None,
            "detected_platform": "unknown",
            "discovered_api": None,
            "signals": {},
            **existing,
            **profile,
            "domain": key,
            "updated_at": _utc_now(),
        }
        # Never store raw proxy credentials inside domain profiles.
        merged.pop("proxy", None)
        merged.pop("proxy_url", None)
        self._data[key] = merged
        return dict(merged)

    def all_profiles(self) -> dict[str, dict[str, Any]]:
        return {k: dict(v) for k, v in sorted(self._data.items())}

    def format_markdown(self) -> str:
        lines = [
            "| Domain | Transport | Grain | Proxy | JS Render | PDF Specs | Platform | Notes |",
            "| --- | --- | --- | :---: | :---: | :---: | --- | --- |",
        ]
        for dom, p in sorted(self._data.items()):
            sig = p.get("signals") or {}
            note = p.get("blocked_reason") or sig.get("note") or ""
            if p.get("discovered_api") and not note:
                note = str(p["discovered_api"].get("kind") or "api")
            lines.append(
                f"| `{dom}` | `{p.get('transport')}` | `{p.get('grain', 'sku')}` | "
                f"{'yes' if p.get('needs_proxy') else 'no'} | "
                f"{'yes' if p.get('needs_js_render') else 'no'} | "
                f"{'yes' if p.get('pdf_spec_fallback') else 'no'} | "
                f"`{p.get('detected_platform', 'unknown')}` | {note} |"
            )
        return "\n".join(lines)
