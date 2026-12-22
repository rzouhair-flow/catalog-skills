# Skill gaps: <slug>

Rule 5.2 in [rules.md](../../_shared/rules.md): when a command falls short, add a row, write
`fail: gap G<n>` in that stage's `check.md`, and stop that step.

| # | stage | command | expected | actual | evidence URL | proposed fix |
|---|---|---|---|---|---|---|

## lighting TBD lead (fixed proxy, 2026-12-13)
| gap | where | fix/log |
|---|---|---|
| Google form `data-google-captcha-site-key` on every page tripped a loose `/captcha/i` block test | 02 listing pass | use the browser-capture.md marker list only (captcha-delivery, px-captcha); noted in scope.md and capture.js |
| Coveo Atomic finder (shadow DOM) holds the listing grids; hash state races, 45 s per load | 02 step 7 | sampled 1 listing (41/41 in sitemap); sitemap is the product list |
| playbook steps chain (last read wins), no alternative routes | 04 installation | one CSS selector list for Instruction Sheet + Resources inst* |
| survey has no sku route for `.leviton-pd-skuid h2` (Leviton AEM template), read <title> elsewhere | 03 | route added by hand; same template likely on leviton.com (queue rank 61) |
| G6: no --html-dir; browser capture imported with _tools/import_browser_pages.py | 03-06 | as browser-capture.md |

## 09_etim (2026-12-13)
- `group` tier (3/5 right) and class `EC001743` (2/5 right) marked untrusted: category `Decorative Pendants and Shades` propagated `EC001743` Pendant luminaire onto replacement glass/metal shades (`Double Cylinder Gravity-Fit Shades`, `ATLAS GRANDE Glass Cylinder Gravity-Fit Shades`, `Flat Metal Cone Shades`, `Vasa Glass Lock-Fit Shade`). Fix: exclude `shade`/`shades` accessories from pendant rule/group propagation.
