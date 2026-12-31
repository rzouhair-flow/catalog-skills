import ipaddress
import json
import re
import socket
import time
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import httpx
from _tools import gate
from _tools.browser_mcp import BASELINE_UA, OBSCURA_UA
from _tools.import_browser_pages import BLOCK


def save(path, obj):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False))
    tmp.replace(path)


def out(h):
    return Path("manufacturers") / h / "00_worth/output"


def tick(o, key, proof, state="x"):
    p = o / "discovery-checklist.md"
    line = next(
        x for x in gate.checklist(o.parent)[1].splitlines() if x.startswith("- [ ] " + key + " ")
    )
    line = line.replace("[ ]", "[" + state + "]") + " => " + proof
    tmp = o / "checklist.tmp"
    tmp.write_text(re.sub(r"^- \[.*?\] " + key + " .*$", lambda _: line, p.read_text(), flags=re.M))
    tmp.replace(p)
    st = gate.checklist_state(o.parent)
    with (o / "progress.log").open("a") as f:
        print(time.time(), key, st[key], list(st.values()).count("verified"), file=f)
    if st[key] == "invalid":
        raise ValueError("invalid " + key)


class TemporaryOutage(Exception):
    pass


class Hold(Exception):
    pass


class Client:
    def __init__(self, h):
        self.h = h
        self.o = out(h)
        self.next = 0
        self.gap = 2.1
        self.rp = None
        self.c = httpx.Client(timeout=12, trust_env=False)

    def allowed(self, u):
        p = urlsplit(u)
        return (
            p.scheme in ("http", "https")
            and p.hostname in (self.h, "www." + self.h)
            and p.username is None
            and p.port in (None, 80, 443)
            and (
                not self.rp
                or (
                    self.rp.can_fetch("*", u)
                    and self.rp.can_fetch(OBSCURA_UA, u)
                    and self.rp.can_fetch(BASELINE_UA, u)
                )
            )
        )

    def fetch(self, u, limit=12000000):
        for _ in range(5):
            if not self.allowed(u):
                return
            if any(
                not ipaddress.ip_address(x[4][0]).is_global
                for x in socket.getaddrinfo(urlsplit(u).hostname, None)
            ):
                raise Hold("nonpublic")
            time.sleep(max(0, self.next - time.monotonic()))
            self.next = time.monotonic() + self.gap
            with self.c.stream("GET", u) as r:
                with (self.o / "requests.log").open("a") as f:
                    print(
                        time.time(),
                        r.status_code,
                        str(r.request.url).split("?")[0],
                        r.headers.get("retry-after", ""),
                        file=f,
                    )
                if (
                    r.status_code == 429
                    or "retry-after" in r.headers
                    or r.headers.get("cf-mitigated") == "challenge"
                ):
                    raise Hold("rate or challenge")
                if r.is_redirect and r.headers.get("location"):
                    u = urljoin(u, r.headers["location"])
                    continue
                if r.status_code in (401, 403) and not u.endswith("robots.txt"):
                    raise Hold("denied " + str(r.status_code))
                if r.status_code in (500, 502, 503, 504):
                    first = next(r.iter_bytes(20000), b"").decode(errors="ignore")
                    if BLOCK.search(first) or re.search(
                        "captcha|access denied|rate limit|too many requests", first, re.I
                    ):
                        raise Hold("challenge")
                    raise TemporaryOutage(str(r.status_code))
                if r.status_code != 200:
                    return
                data = bytearray()
                for b in r.iter_bytes(65536):
                    data.extend(b)
                    if len(data) > limit:
                        raise Hold("oversize")
                if BLOCK.search(data[:20000].decode(errors="ignore")):
                    raise Hold("challenge")
                return u, bytes(data)

    def robots(self):
        raw = (self.o / "robots.txt").read_text()
        self.rp = RobotFileParser()
        self.rp.parse(raw.splitlines())
        self.gap = max(
            2.1,
            self.rp.crawl_delay("*") or 0,
            self.rp.crawl_delay(OBSCURA_UA) or 0,
            self.rp.crawl_delay(BASELINE_UA) or 0,
        )
