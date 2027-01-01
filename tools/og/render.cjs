// Draws share images and app icons with the pre-installed Chromium. Called by render.py.
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => {
  const w = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), b = await chromium.launch();
  try {
    const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
    await p.goto('file://' + path.join(__dirname, 'template.html'));
    await p.evaluate(async () => { for (const x of [600, 800]) for (const [f, t] of [['Inter', 'A1₹'], ['Deva', 'कीमत'], ['Beng', 'দাম']]) await document.fonts.load(`${x} 40px ${f}`, t); });
    for (const j of w.jobs) { const r = await p.evaluate((s) => window.draw(s), j.spec); if (!r.ok) { console.error('does not fit:', j.out); process.exitCode = 3; } await p.evaluate(() => Promise.all([...document.images].map((i) => i.decode()))); await p.screenshot({ path: j.out, type: 'jpeg', quality: 82 }); }
    for (const i of w.icons) { const q = await b.newPage({ viewport: { width: i.size, height: i.size } }); await q.setContent(`<style>*{margin:0}svg{display:block;width:100vw;height:100vh}</style>${i.svg}`); await q.screenshot({ path: i.out, omitBackground: true }); await q.close(); }
  } finally { await b.close(); }
})().catch((e) => { console.error(e); process.exit(1); });
