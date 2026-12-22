pass
- lighting capture: 232/232 lines of lighting-ref-urls.txt (family page + /documents?FI= page each), fixed proxy lead lines 0-139, split-3 (fixed proxy) lines 140-231; 0 blocks, 0 404.
- 5 slow-load timeouts (45 s abort) at split-3 start: 4 family pages retried (split-3 and lead both, merged, fill-empty only) + osage-opal documents page (lead r01).
- lighting-results.csv 232 lines (1 per URL key, dupcheck GATE PASS: repeated 0, shared 0); outcome found 231, page_only 1 (echo-shapes-9-0: empty template page).
- Fields: sku 231, name 232, description 225, image 232, spec 231, install 220, catalog (At a Glance) 80, IES 222, Revit 163, specs 187; cert 0 (not published); ETIM not published.
- products.csv 232, models.csv 677 catalog numbers (each with its family page + spec sheet), lighting-summary.json.
- Build: python3 -I 06_run/output/lighting-capture/build-results.py.
