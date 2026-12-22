# Report: kenall.com

## lighting run (fixed proxy, TBD lead, 2026-12-13)

```
01_scope: pass
02_discover: pass 366 urls (source: browser; opened BHSD.htm and AMB-BIOS.htm: both product pages)
03_survey: pass flagged: sku series (Model # code per page, e.g. BHSD, AMB-BIOS, CSEDI; differs per page = URL stem; orderable codes only in spec-sheet ordering grids)
04_playbook: pass
05_check_12: pass 12/12 pages matched; sku/name/description/image/specs/spec_sheet/installation/drawing_cad 12/12; catalog 9/12 and certificate 2/12 = not on those pages (not_available_when); values.md 12/12 ok
06_run: pass 366/366 pages replayed from cache (8 chunks), 0 unmatched, 0 blocks
07_links: not run
08_verify: not run
09_etim: not run
```

- **Host and brand** (01 scope.md): TBD "Kenall" -> https://kenall.com (own site, Legrand brand). Not merged: no queued host or workspace holds Kenall product pages. Bot tier open (IIS, no CDN, 0 challenges).
- **Discovery** (02 probe.txt): sitemap_18.xml 409 URLs, 0 product pages. 262 listing pages scanned; Product-Selector 291 products (13 pages) + technology listings 75 variant pages (-TW, -BIOS, -ICT, -NS, -Amber, -Green) = **366 product pages** (sitemap vs listing: 366 added). Multi-page category listings (14) added 0 more.
- **Playbook check** (05 report.json): 12/12 matched; sku, name, description, image, specs, spec_sheet, installation, drawing_cad 12/12; catalog 9/12, certificate 2/12 (absent on those pages). values.md 12/12 ok.
- **Capture** (06 capture.log, split notes): 366/366 pages, 5 browsers (p1-p5), same-origin fetch, tabs 2->6, gap 2 s (split-5 2.5 s after 2 timeouts), **0 blocks**. Replay: 8 chunks, 366 matched, 0 unmatched.
- **Results** (06 lighting-summary.json): products 366, new 366, gaps filled 0 (no REF rows), outcome found 366.

| field | products with it |
|---|---|
| sku / name / description / image / specs / spec sheet | 366 each |
| install guide | 350 |
| catalog (sell sheet, brochure, PSG, tech sheet) | 261 |
| IES | 308 |
| certificate (*_declare.pdf) | 21 |

- **Models** (models.csv): 933 rows = 366 page models + 567 listing spec-sheet options (finish/option variants).
- **Document types**: SpecificationSheets (spec), InstallationInstructions (install PDF + 2 videos), IESData (photometry zip), Revit (BIM zip), AdditionalResources (sell sheets, brochures, selection guides, tech sheets; *_declare = compliance declaration -> certificate).
- **Not published**: category on page (breadcrumb is always Product Selector; products.csv category comes from listing paths), manual, SDS, lifecycle, children, ETIM.
- **Dupcheck**: `dupcheck.py kenall.com`: 366 URL keys, repeated 0, shared 0, GATE PASS. Variant pages with the same sku: 0.
- **Top 3 gaps**: G2 sitemap lacks product pages + JS listing pager; G3 47 s page loads (fetch only); install guide missing on 16 pages, certificates exist for SimpleSeal/cleanroom lines only.
- **Feed ask**: Kenall/Legrand product export would replace page capture (scope.md).
- **Next step**: commit by coordinator; 07_links / 08_verify not run.
