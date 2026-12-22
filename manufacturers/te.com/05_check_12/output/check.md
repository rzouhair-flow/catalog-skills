pass
browser_only: sku, factory_part_number, name, category, image, specs (engine --html-only: "jsonld/read FAIL requires browser DOM"; 06 reads them in the browser tab with DOMParser, values.md 12/12 ok on 3 pages)
not published: sds (0/12 here, 0/30 in 03), manual (0/12, 0/30): 06 records them as not published without hunting
- exit=0; 12 pages, 0 unmatched, 0 missing instructions; spec_sheet 11/12 (product-7-2151270-7 has no Data Sheet / Product Specification), drawing_cad 11/12, certificate 3/12, catalog 3/12, installation 1/12.
- fetch time on the 12: 2.3-18.3 s, median 3.1 s; 0 blocks.
etim: not published (D18 check 2026-12-13: 0 EC/EF codes, 0 ETIM/ECLASS labels in HTML or page JSON on the 12 check pages + 3 samples); capture.js still records a printed EC code (etim_class) if one appears
