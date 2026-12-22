"""For each example gap URL, list which missing fields we already hold in processed data, so they are not re-scraped.

Sources: Dec 15 catalog-all (seed zip, same 391,223 rows as the xlsx), ETIM classes-all, local 06_run outputs,
today's gap-fill deliverable. Writes runs/example-gaps-2026-12-20/01_gaps/already-have/{<host>.csv,SUMMARY.csv,SUMMARY.md}.
Run from repo root: python3 -I _tools/already_have.py
"""
import csv, glob, json, os, sys, zipfile
from collections import defaultdict

csv.field_size_limit(sys.maxsize)
RUN = "runs/example-gaps-2026-12-20"
OUT = f"{RUN}/01_gaps/already-have"
FIELDS = ("image", "spec", "desc", "class")


def norm(u):
    u = (u or "").strip()
    for p in ("https://", "http://"):
        if u.startswith(p):
            u = u[len(p):]
    if u.startswith("www."):
        u = u[4:]
    return u.rstrip("/").lower()


def put(have, url, field, value, source):
    if value and isinstance(value, str) and value.strip():
        have[norm(url)].setdefault(field, (value.strip(), source))


def first(v):
    return v[0] if isinstance(v, list) and v else v


have = defaultdict(dict)  # norm url -> field -> (value, source)

# 1. catalog-all seed (Dec 15)
z = zipfile.ZipFile("deliverables/catalog/2026-12-15-seed-import.zip")
for name in z.namelist():
    if not name.endswith("/products.json"):
        continue
    for r in json.loads(z.read(name)).get("products", []):
        u = r.get("product_url")
        put(have, u, "image", r.get("image_url"), "catalog-all")
        put(have, u, "spec", r.get("spec_sheet_pdf_url"), "catalog-all")
        put(have, u, "desc", r.get("description"), "catalog-all")
        put(have, u, "class", (r.get("specs") or {}).get("etim_class_id"), "catalog-all")

# 2. ETIM classes (Dec 18)
for r in csv.DictReader(open("deliverables/etim-classes/2026-12-18-classes-all.csv")):
    put(have, r["url"], "class", r.get("class_id"), "etim-classes")

# 3. local scrape outputs (earlier runs + today's replay chunks)
for f in glob.glob("manufacturers/*/06_run/output/c*.json") + glob.glob(f"{RUN}/04_scrape/*/e*/c*.json"):
    try:
        d = json.load(open(f))
    except Exception:
        continue
    for r in (d.get("results") or []) if isinstance(d, dict) else d if isinstance(d, list) else []:
        fl = r.get("fields") or {}
        u = r.get("url")
        put(have, u, "image", first(fl.get("image")), "scrape-output")
        put(have, u, "spec", first(fl.get("spec_sheet")), "scrape-output")
        put(have, u, "desc", first(fl.get("description")), "scrape-output")

# 4. today's gap-fill deliverable
p = "deliverables/gap-fill/2026-12-20-example-gap-fill.csv"
if os.path.exists(p):
    for r in csv.DictReader(open(p)):
        put(have, r["url"], "image", r.get("image_url"), "gap-fill")
        put(have, r["url"], "spec", r.get("spec_sheet_url"), "gap-fill")
        put(have, r["url"], "desc", r.get("description"), "gap-fill")
        put(have, r["url"], "class", r.get("etim_class_id"), "gap-fill")

os.makedirs(OUT, exist_ok=True)
rows = []
for f in sorted(glob.glob(f"{RUN}/01_gaps/gap-urls/*.csv")):
    host = os.path.basename(f)[:-4]
    miss = dict.fromkeys(FIELDS, 0)
    held = dict.fromkeys(FIELDS, 0)
    left_urls = 0
    with open(f"{OUT}/{host}.csv", "w", newline="") as o:
        w = csv.writer(o)
        w.writerow(["url", "field", "value", "source"])
        for r in csv.DictReader(open(f)):
            m = set(r["missing"].split())
            h = have.get(norm(r["url"]), {})
            n = int(r.get("products") or 1)
            still = False
            for fld in FIELDS:
                if fld not in m:
                    continue
                miss[fld] += n
                if fld in h:
                    held[fld] += n
                    w.writerow([r["url"], fld, *h[fld]])
                elif fld != "class":
                    still = True
            left_urls += still
    rows.append([host] + [miss[k] for k in FIELDS] + [held[k] for k in FIELDS] + [left_urls])

hdr = ["host"] + [f"missing_{k}" for k in FIELDS] + [f"held_{k}" for k in FIELDS] + ["urls_still_to_scrape"]
rows.sort(key=lambda r: -sum(r[5:9]))
with open(f"{OUT}/SUMMARY.csv", "w", newline="") as o:
    csv.writer(o).writerows([hdr] + rows)
tot = [sum(r[i] for r in rows) for i in range(1, len(hdr))]
print("hosts", len(rows), "| totals", dict(zip(hdr[1:], tot)))
for r in rows[:20]:
    print(r)


def demo():
    assert norm("https://www.X.com/a/") == "x.com/a"
    h = defaultdict(dict)
    put(h, "http://x.com/a", "spec", " p.pdf ", "s")
    put(h, "https://www.x.com/a/", "spec", "q.pdf", "t")
    assert h["x.com/a"]["spec"] == ("p.pdf", "s")


demo()
