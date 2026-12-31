"""Site playbook: learned, replayable browser steps per field, per page variant.

Discovery (an agent in the visible browser) explores product pages across categories and
writes, for every field, the exact steps that got the value: open the page, click the tab
labelled X, wait for Y, read Z. The steps are data. `replay` runs them in the browser with
no model: the same steps on any product of that site give the field, deterministically.
`learn-check` replays a playbook on unseen products and reports, per variant and field,
which steps still work; a page no variant matches, or a field whose steps fail, is where
discovery goes next.

Playbook JSON (manufacturers/<slug>/04_playbook/output/<host>.json):
{
  "site": "https://www.example.com",
  "navigation": {                      # how to reach every product, no URL composing
    "start": ["https://www.example.com/products"],
    "product_links": {"do": "read", "css": "a.product-card", "attr": "href", "all": true},
    "next_page": {"do": "click", "css": "a[rel=next]"},     # or omit
    "instructions": "plain text for a browser agent"
  },
  "variants": [                        # page templates: single part, family, configurator
    {"name": "single_part",
     "match": {"css": "script[type='application/ld+json']", "text": "\\"sku\\""},
     "fields": {
       "spec_sheet": {
         "steps": [{"do": "click", "text": "Resources and downloads"},
                   {"do": "read", "within": "Resources and downloads",
                    "css": "a[href$='.pdf']", "label": "Specifications",
                    "attr": "href", "all": true}],
         "instructions": "text a browser agent can follow if the steps fail",
         "verify": "the PDF prints this product's code on a row",
         "learned_from": ["https://...", "https://..."]}}}]
}

Step actions (all run in the page, read-only):
  click  css and/or text (regex on visible text); never consent/login/cart/quote controls
  wait   css (up to `timeout` ms, default 8000)
  jsonld `type` + dotted `key` (e.g. BreadcrumbList / itemListElement.name)
  read   css, optional `within` (regex of a heading: read only inside its section),
         `label` (regex the element's own text or its row label must match), `attr`
         (text | href | src | any attribute), `all`, `pairs` ([label_css, value_css]
         under each css match -> list of [label, value]), `pick` (index into a pair),
         `extract` (regex; keeps group 1, e.g. "Item #\\s*(\\S+)" -> the code)
  scroll to the bottom (lazy sections)
  goto   `from_field` (follow a URL read earlier, e.g. a family page's child link)
"""

from __future__ import annotations

import argparse
import asyncio
import html as htmllib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Protocol
from urllib.parse import urlsplit

_AVOID = re.compile(r"cookie|consent|accept all|reject|privacy|log ?in|sign ?in|cart|buy|"
                    r"checkout|quote|subscribe|newsletter", re.I)

STEP_JS = r"""async () => {
  const step = __STEP__;
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const avoid = new RegExp(__AVOID__, "i");
  const rx = s => s ? new RegExp(s, "i") : null;
  const vis = e => !!(e.offsetWidth || e.offsetHeight || e.getClientRects().length);
  const text = e => (e.innerText || e.textContent || e.getAttribute("aria-label") || "").trim();
  function scope() {
    if (!step.within) return document;
    const h = [...document.querySelectorAll("h1,h2,h3,h4,h5,button,[role=tab],summary,legend")]
      .find(e => rx(step.within).test(text(e)));
    if (!h) return null;
    let s = h.closest("section,[role=tabpanel],details,article") || h.parentElement;
    const ctl = h.getAttribute("aria-controls");
    if (ctl && document.getElementById(ctl)) s = document.getElementById(ctl);
    while (s && s.parentElement && s.querySelectorAll(step.css || "*").length === 0)
      s = s.parentElement;
    return s;
  }
  if (step.do === "jsonld") {
    const nodes = [];
    const walk = n => { if (Array.isArray(n)) n.forEach(walk);
      else if (n && typeof n === "object") { nodes.push(n); Object.values(n).forEach(walk); } };
    document.querySelectorAll('script[type="application/ld+json"]').forEach(s => {
      try { walk(JSON.parse(s.textContent)); } catch (_) {} });
    const get = (o, path) => path.split(".").reduce((acc, k) => acc.flatMap(x =>
      x == null ? [] : Array.isArray(x[k]) ? x[k] : [x[k]]), [o]);
    const types = String(step.type).split("|");  // "Product|ProductModel"
    const vals = nodes.filter(n => [].concat(n["@type"] || []).some(t => types.includes(t)))
      .flatMap(n => get(n, step.key)).filter(v => v != null && String(v).trim()).map(String);
    return {ok: vals.length > 0, values: step.all ? vals : vals.slice(0, 1),
            why: vals.length ? "" : "no " + step.type + "." + step.key};
  }
  if (step.do === "scroll") { window.scrollTo(0, document.body.scrollHeight); if (step.after) await sleep(step.after);
    return {ok: true, values: []}; }
  if (step.do === "wait") {
    const end = Date.now() + (step.timeout || 8000);
    while (Date.now() < end) { if (document.querySelector(step.css)) return {ok: true, values: []};
      await sleep(250); }
    return {ok: false, values: [], why: "timeout " + step.css};
  }
  const root = scope();
  if (!root) return {ok: false, values: [], why: "section not found: " + step.within};
  let els = [...root.querySelectorAll(step.css || "button,a,[role=tab],summary,[aria-expanded]")];
  if (step.text) els = els.filter(e => rx(step.text).test(text(e)));
  if (step.do === "click") {
    const e = els.find(e => vis(e) && !avoid.test(text(e)));
    if (!e) return {ok: false, values: [], why: "nothing to click"};
    e.click(); if (step.after) await sleep(step.after);
    return {ok: true, values: [], clicked: text(e).slice(0, 60)};
  }
  if (step.label) {
    const lab = rx(step.label);
    els = els.filter(e => {
      const row = e.closest("tr,li,[class*=row],[class*=item],div") || e;
      const prev = row.previousElementSibling;  // a label cell next to "View / Download"
      return lab.test(text(e)) || lab.test(text(row).slice(0, 200)) ||
             (prev ? lab.test(text(prev).slice(0, 80)) : false);
    });
  }
  const read = e => {
    if (step.pairs) {
      const l = e.querySelector(step.pairs[0]), v = e.querySelector(step.pairs[1]);
      return l && v && l !== v ? [text(l), text(v)] : [];
    }
    const a = step.attr || "text";
    if (a === "text") return text(e);
    if (a === "href" || a === "src") return e[a] || e.getAttribute(a) || "";
    return e.getAttribute(a) || "";
  };
  let values = els.map(read);
  if (step.pick !== undefined) values = values.map(v => Array.isArray(v) ? v[step.pick] : v);
  if (step.extract) values = values.map(v => { const m = String(v).match(rx(step.extract));
                                               return m ? (m[1] ?? m[0]).trim() : null; });
  values = values.filter(v => v != null && (Array.isArray(v) ? v.length : String(v).trim()));
  values = [...new Map(values.map(v => [JSON.stringify(v), v])).values()];
  if (!step.all) values = values.slice(0, 1);
  return {ok: values.length > 0, values, why: values.length ? "" : "no match " + (step.css||"")};
}"""


def mcp_json(result: Any) -> dict[str, Any]:
    """The JSON object a browser_evaluate call returned ({} when it returned none)."""
    for block in getattr(result, "content", None) or []:
        text = getattr(block, "text", None)
        if not isinstance(text, str):
            continue
        cleaned = text.removeprefix("### Result\n").split("\n### ", 1)[0].strip()
        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, str):
                parsed = json.loads(parsed)
        except ValueError:
            continue
        if isinstance(parsed, dict):
            return parsed
    return {}


def missing_instructions(playbook: dict[str, Any]) -> list[str]:
    """Every field (and navigation) needs plain-text instructions: they are what the
    browser agent follows when the steps fail."""
    out = [] if (playbook.get("navigation") or {}).get("instructions") else ["navigation"]
    for v in playbook.get("variants", []):
        out += [f"{v['name']}.{f}" for f, spec in v.get("fields", {}).items()
                if not str(spec.get("instructions", "")).strip()]
    return out


class Browser(Protocol):
    async def goto(self, url: str) -> None: ...
    async def run(self, js: str) -> dict[str, Any]: ...


def step_js(step: dict[str, Any]) -> str:
    return STEP_JS.replace("__STEP__", json.dumps(step)).replace(
        "__AVOID__", json.dumps(_AVOID.pattern))


async def _evaluate_step(b: Browser, step: dict[str, Any]) -> dict[str, Any]:
    evaluator = getattr(b, "evaluate_step", None)
    return await evaluator(step) if evaluator else await b.run(step_js(step))


def _json_values(values: list[Any], rule: dict[str, str]) -> list[str]:
    """Read values from a named JSON group without evaluating publisher-supplied code."""
    def lookup(items: list, path: str) -> list:
        for key in filter(None, path.split(".")):
            items = [v for obj in items if isinstance(obj, dict) and key in obj
                     for v in (obj[key] if isinstance(obj[key], list) else [obj[key]])]
        return items

    selected: list[str] = []
    for raw in values:
        try:
            obj = json.loads(raw)
        except (TypeError, ValueError):
            continue
        groups = lookup(obj if isinstance(obj, list) else [obj], rule.get("groups", ""))
        if key := rule.get("label_key"):
            groups = [g for g in groups if isinstance(g, dict)
                      and re.search(rule["label"], str(g.get(key, "")), re.I)]
        if item_path := rule.get("items"):
            groups = lookup(groups, item_path)
            if key := rule.get("item_key"):
                groups = [item for item in groups if isinstance(item, dict)
                          and re.search(rule["item_label"], str(item.get(key, "")), re.I)]
        selected.extend(str(v) for v in lookup(groups, rule["values"])
                        if isinstance(v, (str, int, float)) and str(v).strip())
    return list(dict.fromkeys(selected))


class McpBrowser:
    """The visible Playwright MCP browser (fallback_browser), driven by code."""

    def __init__(self, fetcher: Any) -> None:
        self.f = fetcher

    async def goto(self, url: str) -> None:
        # navigate + let the app render; steps read the live DOM, so the full page HTML is
        # never pulled over MCP (that read was ~1 MB per Hubbell page, most of each page's time)
        nav = await asyncio.wait_for(self.f._session.call_tool("browser_navigate", {"url": url}),
                                     timeout=self.f.timeout_seconds)
        if getattr(nav, "isError", False):
            raise RuntimeError(f"Playwright navigation error for {url}")

    async def run(self, js: str) -> dict[str, Any]:
        res = await self.f._session.call_tool("browser_evaluate", {"function": js})
        if getattr(res, "isError", False):
            return {"ok": False, "values": [], "why": "evaluate error"}
        return mcp_json(res) or {"ok": False, "values": [], "why": "no result"}


async def run_steps(b: Browser, steps: list[dict[str, Any]], got: dict[str, Any]
                    ) -> tuple[list[Any], list[str]]:
    trace, values = [], []
    for st in steps:
        if st.get("do") == "goto":
            url = (got.get(st.get("from_field", "")) or [None])[0]
            if not url:
                trace.append("goto: nothing to follow")
                return [], trace
            await b.goto(url)
            trace.append(f"goto {url[:80]}")
            continue
        key = json.dumps(st, sort_keys=True)
        if st.get("do") == "click" and key in got.get("_opened", set()):
            trace.append("click already open")  # same tab/accordion: re-clicking would
            continue                             # cost 2 s and could close it again
        r = await _evaluate_step(b, st)
        if rule := st.get("json_select"):
            selected = _json_values(r.get("values", []), rule)
            r = {"values": selected, "ok": bool(selected), "why": "no matching JSON value"}
        if st.get("do") == "click" and r.get("ok"):
            got.setdefault("_opened", set()).add(key)
        trace.append(f"{st.get('do')} {'ok' if r.get('ok') else 'FAIL ' + r.get('why', '')}")
        if st.get("do") in ("read", "jsonld"):
            values = r.get("values", [])
        if not r.get("ok") and not st.get("optional"):
            return [], trace
    return values, trace


async def pick_variant(b: Browser, playbook: dict[str, Any], url: str) -> dict | None:
    for v in playbook.get("variants", []):
        m = v.get("match", {})
        if m.get("url") and not re.search(m["url"], url):
            continue
        if m.get("css") or m.get("text"):
            r = await _evaluate_step(b, {"do": "read", "css": m.get("css") or "body",
                                         "text": m.get("text"), "attr": "text"})
            if not r.get("ok"):
                continue
        return v
    return None


async def replay_page(b: Browser, playbook: dict[str, Any], url: str) -> dict[str, Any]:
    await b.goto(url)
    v = await pick_variant(b, playbook, url)
    if v is None:
        status = getattr(b, "status", None)  # 404 = dead link in the source data
        return {"url": url, "variant": None, "fields": {}, "http_status": status,
                "trace": {"page": [f"http {status}" if status else "no variant matched"]}}
    got: dict[str, Any] = {}
    trace: dict[str, list[str]] = {}
    away = False
    for field, spec in v.get("fields", {}).items():
        if away:  # a previous field followed a link: come back to the product
            await b.goto(url)
            got.pop("_opened", None)  # fresh page: tabs closed again
        got[field], trace[field] = await run_steps(b, spec.get("steps", []), got)
        if field == "category":  # breadcrumbs carry Home, ellipses and the page itself
            excluded = {"home", "...", "…", "products", "all products"}
            if not spec.get("allow_name_match"):
                excluded.add(htmllib.unescape((got.get("name") or [""])[0]).strip().lower())
            got[field] = [c for c in got[field] if htmllib.unescape(str(c)).strip().lower()
                          not in excluded]
        away = any(s.get("do") == "goto" for s in spec.get("steps", []))
    # children_kind: "listed" (a family of separate parts) or "variants" (one product's
    # configuration codes: colour x pack, each its own SKU and sheet); None = no children
    kind = v.get("children_kind", "listed") if "children" in v.get("fields", {}) else None
    got.pop("_opened", None)
    return {"url": url, "variant": v["name"], "children_kind": kind, "fields": got,
            "trace": trace,
            "missing_fields": {key: "no value returned by playbook"
                               for key, values in got.items() if not values}}


def agent_tasks(playbook: dict[str, Any], results: list[dict[str, Any]]) -> list[dict]:
    """What the visible-browser agent does next: one task per page and field the steps
    did not get, carrying the text instructions, the steps tried and where they broke.
    The agent's answer is evidence for that page AND a reason to fix the steps."""
    variants = {v["name"]: v for v in playbook.get("variants", [])}
    nav = (playbook.get("navigation") or {}).get("instructions", "")
    tasks = []
    for r in results:
        if not r["variant"]:
            tasks.append({"page": r["url"], "variant": None, "field": "*",
                          "task": "No known page variant matched. Open the page in the "
                                  "visible browser, say what kind of page it is (single "
                                  "part, family, listing, not a product), and collect every "
                                  "field following the closest variant's instructions.",
                          "instructions": nav, "trace": r["trace"]})
            continue
        for f, spec in variants[r["variant"]]["fields"].items():
            if r["fields"].get(f):
                continue
            tasks.append({"page": r["url"], "variant": r["variant"], "field": f,
                          "task": f"Steps did not return '{f}'. Follow the instructions in the "
                                  "visible browser; report the value with where you found it, "
                                  "or 'not published' with what you checked.",
                          "instructions": spec.get("instructions", ""),
                          "pitfalls": spec.get("pitfalls", []),
                          "not_available_when": spec.get("not_available_when", ""),
                          "steps_tried": spec.get("steps", []),
                          "trace": r["trace"].get(f, [])})
    return tasks


def report(playbook: dict[str, Any], results: list[dict[str, Any]]) -> dict[str, Any]:
    """Per variant and field: k/n pages where the steps returned a value. Unmatched pages
    and failing fields are the next places discovery must look."""
    by_var: dict[str, Counter] = defaultdict(Counter)
    seen: Counter = Counter()
    fails: dict[str, list[dict]] = defaultdict(list)
    for r in results:
        if not r["variant"]:
            continue
        seen[r["variant"]] += 1
        for f, vals in r["fields"].items():
            if vals:
                by_var[r["variant"]][f] += 1
            elif len(fails[f"{r['variant']}.{f}"]) < 3:
                fails[f"{r['variant']}.{f}"].append({"page": r["url"],
                                                     "trace": r["trace"].get(f, [])})
    return {
        "site": playbook.get("site"), "pages": len(results),
        "unmatched_pages": [r["url"] for r in results if not r["variant"]],
        "variants": {v: {"pages": n, "fields": {f: f"{by_var[v][f]}/{n}"
                                                for f in next(x for x in playbook["variants"]
                                                              if x["name"] == v)["fields"]}}
                     for v, n in seen.items()},
        "failing": dict(fails),
        "missing_instructions": missing_instructions(playbook),
    }


class TabBrowser:
    """One tab of a single Chromium driven directly by Playwright (no MCP): many tabs run
    at once, which the MCP browser (one active tab per session) cannot do."""

    def __init__(self, page: Any, rate: Any = None) -> None:
        self.page = page
        self.rate = rate

    async def goto(self, url: str) -> None:
        from playwright.async_api import TimeoutError as NavigationTimeout

        from .domain_memory import is_cloudflare_or_waf_html
        from .rate_limit import retry_after

        if self.rate:
            await self.rate.wait(url)
        try:
            resp = await self.page.goto(url, wait_until="domcontentloaded", timeout=5000)
        except NavigationTimeout:
            if self.rate:
                await self.rate.wait(url)
            resp = await self.page.goto(url, wait_until="domcontentloaded", timeout=20000)
        self.status = resp.status if resp else None
        if resp and self.rate and (self.status == 429 or "retry-after" in resp.headers):
            import time
            host = urlsplit(url).hostname or ""
            until = time.monotonic() + retry_after(resp.headers.get("retry-after"))
            self.rate.deadlines[host] = max(self.rate.deadlines.get(host, 0), until)
        if self.status == 429:
            raise RuntimeError("HTTP 429")
        if is_cloudflare_or_waf_html(await self.page.content(), self.status):
            self.status = "challenge"

    async def run(self, js: str) -> dict[str, Any]:
        try:
            r = await self.page.evaluate(js)
        except Exception as e:  # a page error is a failed step, not a crash
            return {"ok": False, "values": [], "why": str(e)[:120]}
        return r if isinstance(r, dict) else {"ok": False, "values": [], "why": "no result"}


async def check_tabs(playbook: dict[str, Any], urls: list[str], tabs: int,
                     delay: float = 0.0) -> dict[str, Any]:
    """Same replay, one visible browser window, `tabs` pages at a time (each tab closed when
    done). Results keep the input order."""
    import os

    from playwright.async_api import async_playwright
    profile = Path("runs/_cache/browser-profile-tabs")
    if os.path.lexists(profile / "SingletonLock"):  # another tab browser is running
        profile = Path(f"{profile}-{os.getpid()}")
    results: list[Any] = [None] * len(urls)
    queue: asyncio.Queue = asyncio.Queue()
    for i, u in enumerate(urls):
        queue.put_nowait((i, u))
    # headed by default (TE and nVent refuse headless). The window is minimized once, and the
    # tabs are opened once and reused, so it does not take focus on every page.
    # CATALOG_TABS_HEADLESS=1: no window at all, for sites that accept headless (Hubbell).
    headless = os.environ.get("CATALOG_TABS_HEADLESS") == "1"
    proxy = None
    if os.environ.get("CATALOG_BROWSER_PROXY") == "1":  # ladder rung 3 only: one saved proxy
        from urllib.parse import unquote, urlsplit

        from .domain_memory import resolve_proxy
        if (raw := resolve_proxy()[0]):
            pu = urlsplit(raw)
            proxy = {"server": f"{pu.scheme}://{pu.hostname}:{pu.port}",
                     "username": unquote(pu.username or ""),
                     "password": unquote(pu.password or "")}  # keyring URLs are %-encoded
    async with async_playwright() as pw:
        ctx = await pw.chromium.launch_persistent_context(
            str(profile), headless=False, proxy=proxy, args=["--headless=new"] if headless else [
                # a minimized window must keep rendering at full speed
                "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding",
                "--disable-background-timer-throttling"])
        # capture needs image/sheet URLs, not bytes: skip images, fonts and media (RAM, bandwidth)
        if os.environ.get("CATALOG_TABS_LOAD_MEDIA") != "1":
            async def _skip_media(route: Any) -> None:
                if route.request.resource_type in {"image", "font", "media"}:
                    await route.abort()
                else:
                    await route.continue_()
            await ctx.route("**/*", _skip_media)
        pages = list(ctx.pages[:1]) + await asyncio.gather(
            *(ctx.new_page() for _ in range(min(tabs, len(urls)) - len(ctx.pages[:1])))
        )
        if not headless:
            try:
                cdp = await ctx.new_cdp_session(pages[0])
                win = await cdp.send("Browser.getWindowForTarget")
                await cdp.send("Browser.setWindowBounds", {"windowId": win["windowId"],
                                                          "bounds": {"windowState": "minimized"}})
            except Exception:  # minimizing is a nicety; the run goes on without it
                pass

        from .rate_limit import RateLimit
        rate = RateLimit()

        async def worker(page: Any) -> None:
            while not queue.empty():
                i, u = queue.get_nowait()
                try:
                    results[i] = await replay_page(TabBrowser(page, rate), playbook, u)
                except Exception as e:  # one page failing never stops the check
                    results[i] = {"url": u, "variant": None, "fields": {},
                                  "trace": {"error": [str(e)[:200]]}}
                if delay and not queue.empty():
                    await asyncio.sleep(delay)

        await asyncio.gather(*(worker(pg) for pg in pages))
        await ctx.close()
    return {"report": report(playbook, results), "results": results}


async def check(playbook: dict[str, Any], urls: list[str], delay: float = 0.0,
                browser: Browser | None = None) -> dict[str, Any]:
    results = []
    if browser is not None:
        for u in urls:
            results.append(await replay_page(browser, playbook, u))
        return {"report": report(playbook, results), "results": results}
    from .playwright_fetch import fallback_browser
    async def render(index: int, u: str) -> dict[str, Any]:
        if delay and index:
            await asyncio.sleep(delay * index)
        try:
            async with fallback_browser() as f:
                return await replay_page(McpBrowser(f), playbook, u)
        except Exception as e:
            return {"url": u, "variant": None, "fields": {},
                    "trace": {"error": [str(e)[:200]]}}

    results = await asyncio.gather(*(render(i, u) for i, u in enumerate(urls)))
    return {"report": report(playbook, results), "results": results}


async def check_html_only(playbook: dict[str, Any], urls: list[str], cache: Path,
                          delay: float, *, cache_only: bool = False) -> dict[str, Any]:
    import httpx

    from .site_playbook_html import HtmlPlaybookBrowser, SiteCooldown
    from .spec_resolve import _DEFAULT_HEADERS

    results: list[dict[str, Any]] = []
    stopped = ""

    def require_cached(request: httpx.Request) -> httpx.Response:
        raise RuntimeError(f"no cached response for {request.url}")

    transport = httpx.MockTransport(require_cached) if cache_only else None
    requests = 0
    async with httpx.AsyncClient(headers=_DEFAULT_HEADERS, timeout=10, transport=transport,
                                 limits=httpx.Limits(max_connections=None)) as client:
        async def fetch(index: int, url: str) -> dict[str, Any] | None:
            nonlocal stopped, requests
            if index and delay:
                await asyncio.sleep(delay * index)
            browser = HtmlPlaybookBrowser(client, cache, 0)
            try:
                result = await replay_page(browser, playbook, url)
            except SiteCooldown as exc:
                stopped = str(exc)
                return None
            except httpx.HTTPError as exc:
                result = {"url": url, "variant": None, "fields": {},
                          "trace": {"page": [type(exc).__name__]}}
            finally:
                requests += browser.requests
            got = result.get("fields", {})
            if sheets := got.get("spec_sheet"):
                result["spec_source"] = {"source": "linked_spec_sheet_unproven", "url": sheets[0]}
            if got.get("children"):
                result["family"] = {
                    "kind": result["children_kind"],
                    "children": children_from_values(got["children"], url),
                }
            return result

        pending = {u: asyncio.create_task(fetch(i, u)) for i, u in enumerate(dict.fromkeys(urls))}
        results = [r for u in urls if (r := await pending[u]) is not None]
    counts = report(playbook, results)
    counts.update({"html_only": True, "page_and_robots_requests": requests,
                   "stopped": stopped, "unattempted": len(urls) - len(results)})
    return {"report": counts, "results": results}


async def spec_fallbacks(results: list[dict[str, Any]], cache: Path, delay: float = 0.0
                         ) -> None:
    """The spec-sheet ladder, code only, on every replayed page:
    1. the product's own spec sheet (steps found it)
    2. a catalog that prints this product's code on a row: the catalog URL + page number +
       the printed row (the product info), so the catalog page can be cited
    3. the product page itself, flagged product_page_as_spec_sheet
    Family pages keep the family sheet and get children from its ordering table."""
    import httpx

    from .spec_resolve import _DEFAULT_HEADERS, Fetcher, load_document, match_indexed
    async with httpx.AsyncClient(headers=_DEFAULT_HEADERS, follow_redirects=True) as client:
        f = Fetcher(client, cache, delay=delay)
        for r in results:
            got = r.get("fields", {})
            sku = (got.get("sku") or [""])[0]
            if got.get("spec_sheet"):
                r["spec_source"] = {"source": "family_sheet"
                                    if r.get("children_kind") == "listed" else "spec_sheet",
                                    "url": got["spec_sheet"][0]}
                continue
            cats = sorted(got.get("catalog") or [], key=lambda u: "catalogfull" in u)
            for url in cats if sku else []:
                doc = await load_document(f, url, "catalog")
                pages = doc.pages if doc else []
                hits = [h for p in pages if (h := match_indexed(p, [sku], sku))]
                rows = [h for h in hits if h.kind == "exact_row"] or hits
                if rows:
                    h = rows[0]
                    r["spec_source"] = {"source": "catalog", "url": url, "page": h.page,
                                        "cite": f"{url}#page={h.page}", "row": h.line[:300],
                                        "match": h.kind, "other_pages": [x.page for x in rows[1:6]]}
                    break
            if "spec_source" not in r and r["variant"]:
                r["spec_source"] = {"source": "product_page", "url": r["url"],
                                    "flag": "product_page_as_spec_sheet"}


def children_from_values(values: list[Any], base: str) -> list[dict[str, str]]:
    """Child parts from what a children step read: links, or a parts-table JSON string
    (nVent `data-row-data`: rows whose sku cell is an <a href> around the code)."""
    from urllib.parse import urljoin
    out: list[dict[str, str]] = []
    for v in values:
        rows_ = None
        if isinstance(v, str) and v.lstrip().startswith("["):
            try:
                rows_ = json.loads(v)
            except ValueError:
                rows_ = None
        if rows_ is None:
            out.append({"code": "", "url": str(v)})
            continue
        for row in rows_ if isinstance(rows_, list) else []:
            cell = str(row.get("catalog_number") or row.get("sku") or "")
            href = re.search(r"href=['\"]([^'\"]+)", str(row.get("sku") or "") + cell)
            code = re.sub(r"<[^>]+>", " ", cell.split("icons-wrapper")[0]).split()
            out.append({"code": code[0] if code else "",
                        "url": urljoin(base, href.group(1).replace("\\/", "/")) if href else ""})
    return [c for c in out if c["code"] or c["url"]]


async def family_pass(results: list[dict[str, Any]], cache: Path,
                      codes: list[str] | None = None) -> None:
    """Families and parents, code only. Family pages: children listed by the steps, else the
    family sheet's ordering table (pdf_listed) or part-code grammar (configurable); with
    `codes` (the manufacturer's real SKUs, e.g. the Catalog export) a grammar gives the
    real codes that fit it. Parts: the parent named by their Series/Family spec row."""
    import httpx

    from .families import (
        listed_codes,
        match_codes,
        ordering_grammar,
        parent_from_specs,
        suffix_options,
    )
    from .spec_resolve import _DEFAULT_HEADERS, Fetcher, load_document
    async with httpx.AsyncClient(headers=_DEFAULT_HEADERS, follow_redirects=True) as client:
        f = Fetcher(client, cache, delay=0.0)
        for r in results:
            got = r.get("fields", {})
            if not r.get("children_kind"):
                if parent := parent_from_specs(got.get("specs") or []):
                    r["parent"] = {"name": parent, "from": "spec row"}
                continue
            if got.get("children"):
                r["family"] = {"kind": r["children_kind"],
                               "children": children_from_values(got["children"], r["url"])}
                continue
            for url in got.get("spec_sheet") or []:
                doc = await load_document(f, url, "family_sheet")
                texts = [pg.upper for pg in doc.pages] if doc else []
                if g := ordering_grammar(texts, url):
                    if codes:
                        g["children"] = match_codes(g, codes)
                    r["family"] = g
                    break
                if listed := listed_codes(texts):
                    r["family"] = {"kind": "pdf_listed", "source": url,
                                   "options": suffix_options(texts),
                                   "children": [{"code": c} for c in listed]}
                    break


def families_csv(results: list[dict[str, Any]], path: Path,
                 product_ids: dict[str, str] | None = None) -> int:
    """One row per (family, child): the parts CSV parent_child.build reads
    (family_product_id, catalog_number, part_url, specs_json) plus kind and evidence."""
    import csv
    product_ids = product_ids or {}
    n = 0
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, ["family_product_id", "family_url", "family_name", "kind",
                                "catalog_number", "part_url", "match", "source", "specs_json"])
        w.writeheader()
        for r in results:
            fam = r.get("family")
            if not fam:
                continue
            for c in fam.get("children", []):
                w.writerow({"family_product_id": product_ids.get(r["url"], ""),
                            "family_url": r["url"],
                            "family_name": (r["fields"].get("name") or [""])[0],
                            "kind": fam["kind"], "catalog_number": c.get("code", ""),
                            "part_url": c.get("url", ""), "match": c.get("match", "listed"),
                            "source": fam.get("source", r["url"]), "specs_json": "{}"})
                n += 1
    return n


def _write_out(out: dict[str, Any], path: Path, playbook: dict[str, Any]) -> None:
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    tasks = agent_tasks(playbook, out["results"])
    path.with_suffix(".agent-tasks.jsonl").write_text(
        "".join(json.dumps(t, ensure_ascii=False) + "\n" for t in tasks))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="site_playbook")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="replay a playbook on product URLs (no model)")
    c.add_argument("--playbook", required=True)
    c.add_argument("--urls", required=True)
    c.add_argument("--limit", type=int)
    c.add_argument("--tabs", type=int,
                   help="pages at once in ONE browser window (Playwright direct, no MCP)")
    c.add_argument("--out")
    c.add_argument("--cache", default="runs/_cache/spec-resolve")
    c.add_argument("--html-only", action="store_true",
                   help="Read HTML. Collect attachment URLs without opening them.")
    c.add_argument("--delay", type=float, default=0.0,
                   help="Seconds between requests (HTML-only), or per tab after "
                        "each page (--tabs > 1)")
    c.add_argument("--codes", help="the manufacturer's real SKUs, one per line: matched "
                                   "against configurable-family grammars")
    a = ap.parse_args(argv)
    pb = json.loads(Path(a.playbook).read_text())
    urls = [u.strip() for u in Path(a.urls).read_text().splitlines() if u.strip()]
    host = urlsplit(pb["site"]).netloc
    urls = [u for u in urls if urlsplit(u).netloc == host][: a.limit]
    if a.tabs is None:
        a.tabs = len(urls)
    if a.html_only:
        out = asyncio.run(check_html_only(pb, urls, Path(a.cache), a.delay))
    else:
        out = asyncio.run(check_tabs(pb, urls, a.tabs, a.delay) if a.tabs > 1 else check(pb, urls, a.delay))
        asyncio.run(spec_fallbacks(out["results"], Path(a.cache)))
        codes = ([c.strip() for c in Path(a.codes).read_text().splitlines() if c.strip()]
                 if a.codes else None)
        asyncio.run(family_pass(out["results"], Path(a.cache), codes))
    out["report"]["families"] = dict(Counter(r["family"]["kind"] for r in out["results"]
                                             if r.get("family")))
    out["report"]["parts_with_parent"] = sum(1 for r in out["results"] if r.get("parent"))
    if a.out:
        families_csv(out["results"], Path(a.out).with_suffix(".families.csv"))
    out["report"]["spec_sources"] = dict(Counter(r.get("spec_source", {}).get("source", "none")
                                                 for r in out["results"]))
    if a.out:
        _write_out(out, Path(a.out), pb)
    print(json.dumps(out["report"], indent=1, ensure_ascii=False))
    return 2 if out["report"].get("stopped") else 0


if __name__ == "__main__":
    sys.exit(main())
