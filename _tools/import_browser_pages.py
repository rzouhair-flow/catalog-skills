"""Browser-captured pages <-> the engine page cache (stopgap for gap G6, no --html-dir).

    uv run python _tools/import_browser_pages.py <dump.json>...        # load {url: {status,type,html}}
    uv run python _tools/import_browser_pages.py --missing <urls.txt>  # print URLs not cached yet

Dumps are what browser_evaluate saved (a JSON object, or that object as a JSON string).
Refuses non-200 pages and block pages, so the cache never holds a challenge as a product page.
"""
import json
import re
import sys
from pathlib import Path

import httpx

from catalog_skills.spec_resolve import Fetcher

BLOCK = re.compile(r"Just a moment|cf-chl-|(?<!may have )been blocked|Attention Required!|captcha-delivery|px-captcha|<title>\s*Client Challenge\s*</title>", re.I)  # not bare "captcha": reCAPTCHA scripts sit on normal pages (G11 Barron)
f = Fetcher(httpx.AsyncClient(), Path("runs/_cache/spec-resolve"), delay=0)


def cached(url: str) -> bool:
    return f._path(url, ".html").exists() and f._path(url, ".meta.json").exists()


if __name__ == "__main__":
    if sys.argv[1:2] == ["--missing"]:
        for line in Path(sys.argv[2]).read_text().splitlines():
            if line.strip() and not cached(line.strip()):
                print(line.strip())
        sys.exit(0)

    n = 0
    for src in sys.argv[1:]:
        d = json.loads(Path(src).read_text())
        d = json.loads(d) if isinstance(d, str) else d
        for url, p in d.items():
            if p["status"] != 200 or BLOCK.search(p["html"][:20000]):
                sys.exit(f"refused (status {p['status']} or block page): {url}")
            f._store(url, ".html", url, 200, p["html"].encode(), p["type"].split(";")[0].strip())
            assert cached(url), url
            n += 1
    print("imported", n)
