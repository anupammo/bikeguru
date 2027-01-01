#!/usr/bin/env python3
"""Check the built site: links, anchors, tags, structured data, languages, old addresses, repeat build.
It rebuilds public/, so do not run it while the browser tests are reading the site."""
import hashlib, html, json, re, subprocess, sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; OUT = ROOT / 'public'
SITE = json.loads((ROOT / 'site.json').read_text()); BASE = SITE['site_url']
VER = {p.name for p in (ROOT / 'verification').iterdir()}; bad = []
def err(p, m): bad.append(f'{p}: {m}')
class P(HTMLParser):
    def __init__(s): super().__init__(); s.ids = []; s.links = []; s.tags = []; s.text = []; s.skip = 0
    def handle_starttag(s, t, a):
        a = dict(a); s.tags.append((t, a))
        if 'id' in a: s.ids.append(a['id'])
        if t == 'a' and 'href' in a: s.links.append(a['href'])
        if t in ('script', 'style'): s.skip = 1
    def handle_endtag(s, t):
        if t in ('script', 'style'): s.skip = 0
    def handle_data(s, d):
        if not s.skip: s.text.append(d)
pages = {}
for f in sorted(OUT.rglob('*.html')):
    if f.name in VER: continue
    u = '/' + str(f.relative_to(OUT))[:-5]; u = re.sub(r'/?index$', '', u) or '/'
    raw = f.read_text(encoding='utf-8'); p = P(); p.feed(raw); pages[u] = (raw, p)
def squash(x): return re.sub(r'\s+', '', html.unescape(x))
titles, descs, heads = Counter(), Counter(), Counter()
for u, (raw, p) in pages.items():
    one = lambda rx: (re.findall(rx, raw) or [''])[0]
    lang = one(r'<html lang="(\w+)"'); noindex = 'noindex' in one(r'name="robots" content="([^"]*)"')
    if sum(t == 'h1' for t, _ in p.tags) != 1: err(u, 'needs exactly one h1')
    if sum(t == 'main' for t, _ in p.tags) != 1: err(u, 'needs one main')
    for i, n in Counter(p.ids).items():
        if n > 1: err(u, f'duplicate id {i}')
    for w in p.links:
        if w.startswith('/') or w.startswith('#'):
            path, _, h = w.partition('#'); path = path.split('?')[0] or u
            if path not in pages and not (OUT / path[1:]).is_file(): err(u, f'broken link {w}')
            elif h and h not in pages[path][1].ids: err(u, f'broken anchor {w}')
    for t, a in p.tags:
        for k in ('src', 'href'):
            v = a.get(k, '') or ''
            if t in ('script', 'link', 'img') and v.startswith('/') and a.get('rel') != 'alternate' and not (OUT / v[1:]).is_file() and v not in pages: err(u, f'missing file {v}')
        if t == 'img' and 'alt' not in a: err(u, 'image without alt')
    vis = squash(''.join(p.text))
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', raw, re.S):
        try: d = json.loads(j)
        except ValueError as x: err(u, f'bad JSON-LD {x}'); continue
        if re.search(r'aggregateRating|"review"|ratingValue', j): err(u, 'ratings markup is not allowed')
        if d['@type'] == 'FAQPage':
            for q in d['mainEntity']:
                if squash(q['name']) not in vis or squash(q['acceptedAnswer']['text']) not in vis: err(u, f'FAQ not visible: {q["name"]}')
        if d['@type'] == 'Product' and d['offers']['lowPrice'] > d['offers']['highPrice']: err(u, 'price order')
    if not noindex:
        t, d = html.unescape(one(r'<title>([^<]*)')), html.unescape(one(r'name="description" content="([^"]*)"')); titles[t] += 1; heads[lang, squash(one(r'<h1[^>]*>(.*?)</h1>'))] += 1; descs[lang, d] += 1
        if len(t) > 60: err(u, f'title {len(t)} characters')
        if not 50 <= len(d) <= 155: err(u, f'description {len(d)} characters')
        if one(r'rel="canonical" href="([^"]*)"') != BASE + u: err(u, 'canonical')
        al = dict(re.findall(r'rel="alternate" hreflang="([\w-]+)" href="([^"]*)"', raw))
        if al and (set(al) != {'en', 'hi', 'bn', 'x-default'} or al[lang] != BASE + u): err(u, 'hreflang set')
        for l, x in al.items():
            if x[len(BASE):] not in pages: err(u, f'hreflang to missing page {x}')
        og = one(r'property="og:image" content="([^"]*)"').split('?')[0]
        if not (OUT / og[len(BASE) + 1:]).is_file(): err(u, f'share image missing {og}')
    if SITE['ga4'] not in raw: err(u, 'no analytics')
    if ('adsbygoogle' in raw) != (SITE['ads'] and not noindex): err(u, 'ads flag')
    if lang != 'en' and re.search(r'[०-९০-৯]', ''.join(p.text)): err(u, 'use 0-9 digits')
    if re.search(r'\bNone\b|\{[a-z]+\}|undefined', re.sub(r'<script.*?</script>', '', raw, flags=re.S)): err(u, 'template leftover')
for t, n in titles.items():
    if n > 1: err('titles', f'{n} pages share: {t}')
for (l, h), n in heads.items():
    if n > 1: err('headings', f'{n} {l} pages share: {h}')
for (l, d), n in descs.items():
    if n > 1: err('descriptions', f'{n} {l} pages share: {d[:60]}')
red = {r['source']: r['destination'] for r in json.loads((ROOT / 'vercel.json').read_text())['redirects']}
n = 0
for x in (ROOT / 'docs/url-map.txt').read_text().splitlines():
    if not x or x[0] == '#': continue
    a, b = x.split(); n += 1
    if b == 'page' and a not in pages: err('old address', a)
    if b == 'file' and (OUT / a[1:]).read_bytes() != (ROOT / 'verification' / a[1:]).read_bytes(): err('old file changed', a)
    if b[0] == '/':
        q, _, h = b.partition('#')
        if red.get(a) != b or q not in pages or h not in pages[q][1].ids: err('old redirect', x)
sm = re.findall(r'<loc>([^<]*)', (OUT / 'sitemap.xml').read_text())
want = {BASE + u for u, (r, _) in pages.items() if 'noindex' not in re.findall(r'name="robots" content="([^"]*)"', r)[0]}
if set(sm) != want or len(sm) != len(want): err('sitemap', 'does not match the pages')
def sig(): return hashlib.sha256(b''.join(str(p).encode() + p.read_bytes() for p in sorted(OUT.rglob('*')) if p.is_file())).hexdigest()
if '--quick' not in sys.argv:
    a = sig(); subprocess.run([sys.executable, str(ROOT / 'tools/gen/build.py')] + (['--draft'] if '--draft' in sys.argv else []), check=True, capture_output=True)
    if sig() != a: err('build', 'a second build gives different files')
print('\n'.join(bad)); print(f'{len(pages)} pages, {n} old addresses, {len(bad)} problems'); sys.exit(bool(bad))
