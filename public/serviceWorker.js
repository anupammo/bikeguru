/* Wheelguru service worker. Other sites are never touched.
   Pages: network first (4 seconds), then the saved copy, then the offline page.
   Static files have a hash in the name, so a saved copy never goes stale.
   Saved pages and photos live in their own stores, so a new version of the site does not wipe them. */
const VERSION = 'wg-07a1c8a177', PAGES = 'wg-pages', FILES = 'wg-files', MAX = { [PAGES]: 40, [FILES]: 80 };
const CORE = ["/", "/hi", "/bn", "/offline", "/assets/fonts/Inter-OFL.cc36dd53b8.txt", "/assets/fonts/inter-var.a4625d875c.woff2", "/assets/js/site.722bb99b22.js", "/assets/js/tools.a07a067833.js", "/assets/css/site.f427202029.css", "/assets/search-en.83a134596a.json", "/assets/search-hi.2a9a752d29.json", "/assets/search-bn.a54e4b30ae.json", "/favicon.svg"];
const keep = async (name, key, res) => { const c = await caches.open(name); await c.put(key, res); const k = await c.keys(); for (const x of k.slice(0, Math.max(0, k.length - MAX[name]))) await c.delete(x); };
const from = async (name, key) => (await caches.open(name)).match(key);
self.addEventListener('install', (e) => e.waitUntil(caches.open(VERSION).then((c) => c.addAll(CORE)).then(() => self.skipWaiting())));
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((k) => Promise.all(k.filter((x) => ![VERSION, PAGES, FILES].includes(x)).map((x) => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', (e) => {
  const r = e.request, u = new URL(r.url), key = u.pathname;
  if (r.method !== 'GET' || u.origin !== self.location.origin) return;
  const save = (name) => (res) => { if (res.ok && !res.redirected) { const copy = res.clone(); e.waitUntil(keep(name, key, copy).catch(() => { })); } return res; };
  if (r.mode === 'navigate') {
    const saved = async () => (await from(PAGES, key)) || (await from(VERSION, key));
    const net = fetch(r).then(save(PAGES));
    const slow = new Promise((ok) => setTimeout(ok, 4000)).then(saved).then((h) => h || net);
    e.respondWith(Promise.race([net, slow]).catch(() => saved().then((h) => h || from(VERSION, '/offline'))));
    return;
  }
  if (CORE.includes(key)) { e.respondWith(from(VERSION, key).then((h) => h || fetch(r))); return; }
  if (key.startsWith('/assets/')) e.respondWith(from(FILES, key).then((h) => h || fetch(r).then(save(FILES))));
});
