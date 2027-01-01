// App screenshots for the install dialog. Serve public/ first, then: node tools/og/shots.cjs http://localhost:8123 ; then run build.py again.
const { chromium } = require('playwright'); const path = require('path'), OUT = path.join(__dirname, '../../public/icons/');
(async () => { const b = await chromium.launch();
  for (const [n, u, w, h, s] of [['phone-home', '/', 360, 640, 3], ['phone-model', '/royal-enfield-classic-350', 360, 640, 3], ['wide-compare', '/classic-350-vs-hunter-350', 1280, 720, 1.5]]) {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: s, colorScheme: 'light', serviceWorkers: 'block' });
    await p.route((x) => !x.href.startsWith(process.argv[2]), (r) => r.abort()); await p.goto(process.argv[2] + u); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
    await p.screenshot({ path: OUT + n + '.jpg', type: 'jpeg', quality: 82 }); await p.close(); }
  await b.close(); })().catch((e) => { console.error(e); process.exit(1); });
