/* Wheelguru service worker. Pages: network first, then the saved copy, then the offline page.
   Static files have a hash in the name, so a saved copy never goes stale. Other sites are never touched. */
const VERSION = 'wg-b351843e94';
const CORE = ["/", "/offline", "/assets/css/site.91490967b0.css", "/assets/js/tools.a07a067833.js", "/assets/js/site.34ef2c438a.js", "/assets/fonts/inter-var.woff2", "/assets/search-en.56112bc82d.json", "/assets/search-hi.2f1f3d6161.json", "/assets/search-bn.b79570f3f3.json", "/favicon.svg"];
self.addEventListener('install', (e) => e.waitUntil(caches.open(VERSION).then((c) => c.addAll(CORE)).then(() => self.skipWaiting())));
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((k) => Promise.all(k.filter((x) => x !== VERSION).map((x) => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', (e) => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== self.location.origin) return;
  const save = (res) => { if (res.ok && !res.redirected) { const copy = res.clone(); e.waitUntil(caches.open(VERSION).then((c) => c.put(u.pathname, copy))); } return res; };
  if (r.mode === 'navigate') { e.respondWith(fetch(r).then(save).catch(() => caches.match(u.pathname).then((h) => h || caches.match('/offline')))); return; }
  if (u.pathname.startsWith('/assets/')) e.respondWith(caches.match(u.pathname).then((h) => h || fetch(r).then(save)));
});
