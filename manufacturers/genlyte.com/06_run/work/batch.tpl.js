async (page) => {
const URLS = __URLS__, HOST = 'www.genlyte.com', KEY = '__dump_genlyte', GAP = 5000;
const b = page.context().browser();
let c = b.contexts().find(c => c !== page.context() && c.pages().some(p => p.url().includes(HOST)));
if (!c) c = await b.newContext();
const p = c.pages()[0] || await c.newPage();
const out = {}, log = [];
let last = 0;
const pace = async () => { const w = GAP - (Date.now() - last); if (w > 0) await p.waitForTimeout(w); last = Date.now(); };
const codes = () => p.evaluate(() => [...document.querySelectorAll('.product-table-list__product')].map(t => [(t.querySelector('.product-detail__code')?.textContent || '').trim(), t.outerHTML]));
for (const url of URLS) {
await pace();
const r = await p.goto(url, { waitUntil: 'domcontentloaded' }).catch(() => null);
const st = r ? r.status() : 0;
await p.waitForSelector('.product-table-list__product', { timeout: 10000 }).catch(() => null);
await p.waitForTimeout(800);
const head = r ? (await p.content()).slice(0, 20000) : '';
if ([0, 401, 403, 429].includes(st) || /Just a moment|cf-chl-|been blocked|Attention Required!|captcha-delivery|px-captcha/i.test(head)) { log.push(`${st} BLOCK ${url}`); break; }
if (st !== 200) { log.push(`${st} - - 0 ${url}`); continue; }
const total = await p.evaluate(() => parseInt((document.querySelector('.pagination__paging-items')?.textContent || '').replace(/[^0-9]/g, '')) || 0);
const seen = new Map(); let views = 1, note = '';
for (const [k, h] of await codes()) if (k && !seen.has(k)) seen.set(k, h);
if (total > seen.size) {
await pace();
await p.evaluate(() => { document.querySelector('.pagination__select')?.click(); });
await p.waitForTimeout(300);
await p.evaluate(() => { [...document.querySelectorAll('.pagination__select-option')].find(x => x.textContent.trim() === '64')?.click(); });
await p.waitForFunction(() => document.querySelectorAll('.product-table-list__product').length > 8, null, { timeout: 15000 }).catch(() => { note += 'size64-timeout;'; });
views++;
for (const [k, h] of await codes()) if (k && !seen.has(k)) seen.set(k, h);
let pg = 1;
while (seen.size < total && pg < 200) {
pg++;
const first = (await codes())[0]?.[0];
const ok = await p.evaluate((n) => { const bt = [...document.querySelectorAll('.pagination__page')].find(x => x.textContent.trim() === String(n)); if (bt) { bt.click(); return true; } return false; }, pg);
if (!ok) { note += `no-page-${pg};`; break; }
await pace();
await p.waitForFunction((f) => { const e = document.querySelector('.product-table-list__product .product-detail__code'); return e && e.textContent.trim() !== f; }, first, { timeout: 15000 }).catch(() => { note += `p${pg}-timeout;`; });
await p.waitForTimeout(500);
views++;
const before = seen.size;
for (const [k, h] of await codes()) if (k && !seen.has(k)) seen.set(k, h);
if (seen.size === before) { note += `p${pg}-nonew;`; break; }
}
}
await p.evaluate((tiles) => { const box = document.querySelector('.product-table-list__products'); if (box) { box.innerHTML = tiles.join(''); box.setAttribute('data-captured-all', String(tiles.length)); } }, [...seen.values()]);
out[url] = { status: 200, type: 'text/html', html: await p.content() };
log.push(`200 ${total} ${seen.size} ${views} ${url}${note ? ' ' + note : ''}`);
}
const stash = !page.isClosed() ? page : (b.contexts()[0].pages().find(x => !x.isClosed()) || await b.contexts()[0].newPage());
await stash.evaluate(([k, d]) => { window[k] = Object.assign(window[k] || {}, d); }, [KEY, out]);
return log.join('\n');
}