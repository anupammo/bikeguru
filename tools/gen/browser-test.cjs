// Opens every page in Chromium and tries the tools. Usage: node tools/gen/browser-test.cjs http://localhost:8123 [pages|tools]   (no second word: both; run the two side by side to save time)
const { chromium } = require('playwright'); const fs = require('fs');
const B = process.argv[2], PART = process.argv[3] || 'all', S = JSON.parse(fs.readFileSync(__dirname + '/../../site.json')).site_url;
const bad = []; const ok = (n, c, i = '') => { if (!c) bad.push(n + ' ' + i); console.log((c ? 'ok   ' : 'FAIL ') + n + (i ? '  ' + i : '')); };
(async () => {
  const b = await chromium.launch();
  const ctx = async (o = {}) => { const c = await b.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'block', ...o }); await c.route(/googletagmanager|googlesyndication/, (r) => r.abort()); return c; };
  const urls = [...fs.readFileSync(__dirname + '/../../public/sitemap.xml', 'utf8').matchAll(/<loc>([^<]+)/g)].map((m) => m[1].replace(S, '') || '/').concat('/404', '/offline');
  const scan = async (w, theme, list) => {
    const c = await ctx({ viewport: { width: w, height: 800 }, colorScheme: theme }); const n = { over: [], err: [], cls: [], tap: [], con: [] };
    const q = [...list]; await Promise.all([1, 2, 3, 4].map(async () => {
      const p = await c.newPage(); let cur; p.on('pageerror', (e) => n.err.push(cur + ' ' + e.message));
      await p.addInitScript(() => { window.__c = 0; new PerformanceObserver((l) => l.getEntries().forEach((e) => { if (!e.hadRecentInput) window.__c += e.value; })).observe({ type: 'layout-shift', buffered: true }); });
      while ((cur = q.shift())) {
        await p.goto(B + cur);
        await p.evaluate(() => { const e = new Event('beforeinstallprompt'); e.prompt = () => { }; e.userChoice = new Promise(() => { }); dispatchEvent(e); }); await p.waitForTimeout(60);
        const r = await p.evaluate(() => {
          const lum = (c) => { const a = c.map((v) => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * a[0] + .7152 * a[1] + .0722 * a[2]; };
          const col = (s) => { const m = s.match(/[\d.]+/g).map(Number); return m.length < 4 ? [...m, 1] : m; };
          const back = (e) => { const st = []; for (; e; e = e.parentElement) { const c = col(getComputedStyle(e).backgroundColor); if (c[3] > 0) { st.push(c); if (c[3] === 1) break; } } let o = [255, 255, 255]; for (const c of st.reverse()) o = o.map((v, i) => v * (1 - c[3]) + c[i] * c[3]); return o; };
          const tap = [], con = new Set();
          document.querySelectorAll('a[href],button,select,input,summary').forEach((e) => { const r = e.getBoundingClientRect(); if (!r.width || e.closest('p,.list,.prose') || e.className === 'skip') return; if (r.height < 36) tap.push((e.textContent || e.name).trim().slice(0, 25) + ' ' + Math.round(r.height)); });
          document.querySelectorAll('p,a,h1,h2,h3,th,td,li,span,b,dt,dd,label,button,summary').forEach((e) => { if (![...e.childNodes].some((x) => x.nodeType === 3 && x.data.trim()) || !e.getClientRects().length || e.closest('.sr,.skip,.fab,.toast')) return; const s = getComputedStyle(e); const bg = back(e); let f = col(s.color); f = f.slice(0, 3).map((v, i) => v * f[3] + bg[i] * (1 - f[3])); const x = lum(f), y = lum(bg), k = (Math.max(x, y) + .05) / (Math.min(x, y) + .05); if (k < 4.5) con.add(e.textContent.trim().slice(0, 25) + ' ' + k.toFixed(2)); });
          return { o: document.documentElement.scrollWidth - innerWidth, c: window.__c, tap, con: [...con] };
        });
        if (r.o > 0) n.over.push(cur + ' ' + r.o); if (r.c > .02) n.cls.push(cur + ' ' + r.c.toFixed(3)); if (r.tap.length) n.tap.push(cur + ': ' + r.tap.slice(0, 3)); if (r.con.length) n.con.push(cur + ': ' + r.con.slice(0, 3));
      }
    }));
    for (const [k, l] of [['err', 'page errors'], ['over', 'sideways scroll'], ['cls', 'layout shift'], ['tap', 'small tap targets'], ['con', 'low contrast']]) ok(`${w}px ${theme} ${l}`, !n[k].length, `${list.length} pages` + (n[k].length ? `, ${n[k].length} bad: ${n[k].slice(0, 4).join(' | ')}` : ''));
    await c.close();
  };
  if (PART !== 'tools') { await scan(390, 'light', urls); await scan(360, 'dark', urls); await scan(1280, 'light', urls.filter((u) => !/^\/(hi|bn)/.test(u))); }
  if (PART !== 'pages') {
  const c = await ctx(), p = await c.newPage(); p.setDefaultTimeout(5000); const txt = (s) => p.textContent(s);
  await p.addInitScript(() => { window.__ev = []; window.__open = []; window.open = (u) => { window.__open.push(u); }; Object.defineProperty(navigator, 'share', { value: undefined }); });
  const spy = () => p.evaluate(() => { window.gtag = (...a) => window.__ev.push(a); });
  await p.goto(B + '/bike-loan-emi-calculator'); await spy(); ok('EMI start', (await txt('[data-out=main]')) === '₹3,120', await txt('[data-out=main]'));
  await p.fill('#f-rate', '0'); ok('EMI at zero interest', (await txt('[data-out=main]')) === '₹2,667'); await p.fill('#f-tenure', ''); ok('EMI with empty tenure', (await txt('[data-out=main]')) === '₹0');
  ok('tool_calc event', await p.evaluate(() => window.__ev.some((e) => e[1] === 'tool_calc')));
  await p.goto(B + '/fuel-cost-calculator'); ok('fuel cost', (await txt('[data-out=main]')) === '₹1,733', await txt('[data-out=main]'));
  await p.goto(B + '/ev-vs-petrol-calculator'); ok('EV vs petrol', (await txt('[data-out=main]')) === '₹1,505' && /20 months|1 year 8 months/.test(await txt('[data-out=even]')), await txt('[data-out=main]') + ' ' + await txt('[data-out=even]'));
  await p.goto(B + '/compare-bikes?a=yamaha-r-15&b=ola-s1-pro'); await spy(); ok('compare from link', /R15/.test(await txt('[data-h=a]')) && /S1 Pro/.test(await txt('[data-h=b]')));
  await p.selectOption('#a', 'ather-450x'); ok('compare change', /450X/.test(await txt('[data-h=a]')) && p.url().includes('a=ather-450x') && await p.evaluate(() => window.__ev.some((e) => e[1] === 'compare_used')));
  for (const [u, q, w] of [['/', 'raider', 'Raider'], ['/hi', 'यामाहा', 'Yamaha'], ['/bn', 'হোন্ডা', 'Honda'], ['/', 'r15', 'R15'], ['/', 'emi', 'EMI']]) { await p.goto(B + u); await p.click('.nav [data-search]'); await p.fill('#q', q); await p.waitForTimeout(150); ok(`search ${u} ${q}`, (await txt('.hits')).includes(w)); }
  await p.goto(B + '/royal-enfield-classic-350'); await spy(); await p.evaluate(() => scrollTo(0, 900)); await p.waitForTimeout(400); await p.click('.fab'); ok('share sheet shows price', /₹/.test(await txt('.prev')));
  await p.click('#sheet [data-ch=wa]'); const o = decodeURIComponent((await p.evaluate(() => window.__open))[0] || ''); ok('WhatsApp link', o.startsWith('https://wa.me/') && o.includes(S + '/royal-enfield-classic-350?utm_source=whatsapp')); ok('share events', await p.evaluate(() => ['share', 'share_open'].every((n) => window.__ev.some((e) => e[1] === n))));
  await p.click('.theme'); await p.reload(); ok('theme is remembered', (await p.getAttribute('html', 'data-theme')) === 'dark');
  await p.click('.menu'); ok('phone menu opens', await p.isVisible('.mobile')); await p.keyboard.press('Escape'); ok('Escape closes menu', !(await p.isVisible('.mobile')));
  await p.click('.lang summary'); await p.click('.lang a[lang=bn]'); ok('language switch keeps the page', p.url() === B + '/bn/royal-enfield-classic-350'); await c.close();
  const s = await ctx({ serviceWorkers: 'allow' }), w = await s.newPage(); await w.goto(B + '/'); await w.evaluate(() => navigator.serviceWorker.ready); await w.waitForTimeout(800); await w.goto(B + '/honda-sp-125'); await w.waitForTimeout(300); await s.setOffline(true);
  await w.goto(B + '/honda-sp-125'); ok('visited page opens offline', /SP/.test(await w.textContent('h1'))); await w.goto(B + '/tvs-bikes'); ok('offline page', /offline/i.test(await w.textContent('h1')));
  }
  await b.close(); console.log(bad.length + ' failures'); process.exit(bad.length ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
