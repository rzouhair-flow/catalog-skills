import ipaddress
import json
import re
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import httpx
from _tools import gate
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
        self.gap = 0
        self.stop = threading.Event()
        self.denied = set()
        log = self.o / "requests.log"
        if log.exists():
            for line in log.read_text().splitlines():
                parts = line.split()
                if len(parts) >= 3 and parts[1] in ("401", "403"):
                    self.denied.add(parts[2])
        denied = self.o / "denied-resources.log"
        if denied.exists():
            self.denied.update(denied.read_text().splitlines())
        self.timeout = 3
        self.c = httpx.Client(trust_env=False, limits=httpx.Limits(max_connections=None))

    def deny(self, u):
        path = u.split("?")[0]
        self.denied.add(path)
        with (self.o / "denied-resources.log").open("a") as f:
            print(path, file=f)

    def allowed(self, u):
        p = urlsplit(u)
        return (
            p.scheme in ("http", "https")
            and p.hostname in (self.h, "www." + self.h)
            and p.username is None
            and p.port in (None, 80, 443)
            and u.split("?")[0] not in self.denied
        )

    def fetch(self, u, limit=12000000):
        try:
            return self._fetch(u, limit)
        except httpx.TimeoutException:
            self.timeout = 12
            return self._fetch(u, limit)

    def _fetch(self, u, limit):
        for _ in range(5):
            if not self.allowed(u):
                return
            if any(
                not ipaddress.ip_address(x[4][0]).is_global
                for x in socket.getaddrinfo(urlsplit(u).hostname, None)
            ):
                raise Hold("nonpublic")
            if self.stop.is_set():
                raise Hold("rate limit")
            with self.c.stream("GET", u, timeout=self.timeout) as r:
                if r.status_code == 429 or "retry-after" in r.headers:
                    self.stop.set()
                with (self.o / "requests.log").open("a") as f:
                    print(
                        time.time(),
                        r.status_code,
                        str(r.request.url).split("?")[0],
                        r.headers.get("retry-after", ""),
                        file=f,
                    )
                if self.stop.is_set():
                    raise Hold("rate limit")
                if r.status_code in (401, 403) or r.headers.get("cf-mitigated") == "challenge":
                    self.deny(u)
                    return
                if r.is_redirect and r.headers.get("location"):
                    u = urljoin(u, r.headers["location"])
                    continue
                if r.status_code in (500, 502, 503, 504):
                    first = next(r.iter_bytes(20000), b"").decode(errors="ignore")
                    if BLOCK.search(first) or re.search(
                        "captcha|access denied|rate limit|too many requests", first, re.I
                    ):
                        self.deny(u)
                        return
                    raise TemporaryOutage(str(r.status_code))
                if r.status_code != 200:
                    return
                data = bytearray()
                for b in r.iter_bytes(65536):
                    data.extend(b)
                    if len(data) > limit:
                        raise ValueError("oversize")
                if BLOCK.search(data[:20000].decode(errors="ignore")):
                    self.deny(u)
                    return
                return u, bytes(data)


def completed(urls, fn):
    """Parallel I/O and extraction. Only the caller updates shared evidence."""
    if not urls:
        return
    with ThreadPoolExecutor(max_workers=len(urls)) as pool:
        pending = {pool.submit(fn, url): url for url in urls}
        for task in as_completed(pending):
            yield pending[task], task


def release_resource_hold(o, record):
    """Retain denied URLs when migrating a legacy whole-host refusal."""
    path = o / "access-hold.json"
    if not path.exists():
        return
    reason = json.loads(path.read_text()).get("reason", "")
    url = record.get("url")
    log = o / "requests.log"
    lines = log.read_text().splitlines() if log.exists() else []
    last = lines[-1].split() if lines else []
    # The old runner grouped resource denials and rate limits under one reason.
    if reason == "rate or challenge":
        if len(last) != 3 or last[1] not in ("401", "403") or not lines[-1].endswith(" "):
            return
        url = last[2]
    elif reason == "proxy access hold" and record.get("proxy") in (401, 403):
        pass
    elif re.search(r"rate|retry.after|429", reason, re.I) or not re.search(
        r"denied|403|401|challenge|captcha|oversize", reason, re.I
    ):
        return
    if not url and len(last) >= 3:
        url = last[2]
    inventory = o / "inventory.json"
    if inventory.exists():
        info = json.loads(inventory.read_text())
        if info.get("reason") == "rate or challenge":
            info.update(previous_reason=info["reason"], reason="Resource unavailable")
            save(inventory, info)
    if url:
        with (o / "denied-resources.log").open("a") as f:
            print(url.split("?")[0], file=f)
    path.rename(o / f"resource-hold-{time.time_ns()}.json")
    state = o / "discovery-state.json"
    if state.exists():
        data = json.loads(state.read_text())
        if data.get("stage") == "access hold":
            data.update(stage="repair queued", reason="Resource unavailable")
            save(state, data)
