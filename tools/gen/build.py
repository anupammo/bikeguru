#!/usr/bin/env python3
"""Build the whole site into public/. No dependencies. Same input always gives the same output.

    python3 tools/gen/build.py           # build
    python3 tools/og/render.py           # then draw any share image that is new or changed
"""
import hashlib, html, json, re, shutil, sys, unicodedata
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from strings import *            # noqa
from copy_text import *          # noqa
from seo_text import *           # noqa
from cat_text import CATS, CT, TYPE_NOTE
S.update(T); S.update(CT)
from art import art, mark, I

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'public'
SITE = json.loads((ROOT / 'site.json').read_text())
BASE, NAME = SITE['site_url'].rstrip('/'), SITE['name']
e = lambda s: html.escape(str(s), quote=True)
h8 = lambda b: hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()[:10]
FULL = set(LANGS)
NAMES = json.loads((ROOT / 'data/names.json').read_text(encoding='utf-8'))

# ---------- data ----------
def load(kind): return {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT / 'data' / kind).glob('*.json'))}
MODELS, BRANDS = load('models'), load('brands')
ORDER = 'yamaha-bikes royal-enfield tvs-bikes bajaj-auto hero-bikes honda-bikes suzuki-bikes ktm-bikes jawa-bikes yezdi-bikes bmw-bikes'.split()   # shown first; the rest follow by name
BR = sorted(BRANDS, key=lambda b: (ORDER.index(b) if b in ORDER else 99, BRANDS[b]['name']))
EVB = {b for b in BR if BRANDS[b]['range'] and all(r['fuel'] == 'electric' for r in BRANDS[b]['range'])}   # electric only
EVA = [b for b in BR if b not in EVB and any(r['fuel'] == 'electric' for r in BRANDS[b]['range'])]   # petrol brands that also sell electric
UP = json.loads((ROOT / 'data/upcoming.json').read_text(encoding='utf-8'))
BY_NAME = {d['name'].lower(): b for b, d in BRANDS.items()}

def bn_gen(x): return re.sub(r'\b(Honda|Hero|Ola|Yamaha|Suzuki|Jawa|Yezdi|Rizta|BMW|S1 Pro|Vida|Vespa|Aprilia|Ducati|Kawasaki|Benelli|Husqvarna|Keeway|Simple Energy|BSA|VX2|N160|SP160|India|OBD2B|FZ-S Fi|4V|Heavy Duty|Activa e:|Bajaj Auto)-এর', r'\1-র', re.sub(r'\b(India|Bajaj Auto)-এ(?!র)', r'\1-তে', x))   # Bengali: -র after a vowel sound
class L:
    """Text in one language. Missing translations stop the build unless --draft is given."""
    def __init__(s, lang): s.l, s.i = lang, LANGS.index(lang)
    def __call__(s, key, **kw): return bn_gen(s.t(S[key]).format(**kw))
    def t(s, v):
        if isinstance(v, (str, list)): return v
        if isinstance(v, tuple): return v[s.i]
        if s.l in v: return v[s.l]
        if '--draft' in sys.argv: return v['en']
        raise SystemExit(f'missing {s.l} text: {str(v)[:120]}')
    def date(s, iso): d = date.fromisoformat(iso); return f'{d.day} {MONTHS[s.l][d.month-1]} {d.year}'
    def month(s, iso): d = date.fromisoformat(iso); return f'{MONTHS[s.l][d.month-1]} {d.year}'
    def city(s, c):
        if c in CITY: return CITY[c][s.i]
        if s.l == 'en' or '--draft' in sys.argv: return c
        raise SystemExit(f'add city {c!r} to strings.CITY')
    def url(s, slug): p = '' if s.l == 'en' else '/' + s.l; return (p + ('/' + slug if slug else '')) or '/'

def nat(t, kind, s): return NAMES[kind][s].get(t.l, '')
def tname(s): return NAMES['seo'].get(s, MODELS[s]['name'])   # the name people search for
def fit(t, v, iso, room=60, **kw):
    """A title; the month gives way to the year when it would not fit."""
    v = t.t(v) if isinstance(v, (str, tuple)) else v; y = iso[:4]
    x = bn_gen(v.format(m=t.month(iso), y=y, **kw))
    return x if len(x) <= room else bn_gen(v.format(m=y, y=y, **kw))
def label(b): return BRAND_LABEL.get(b, BRANDS[b]['name'])
def inr(n):
    s = str(int(round(n)))
    if len(s) > 3:
        a, b = s[:-3], s[-3:]; a = re.sub(r'(?<=\d)(?=(\d\d)+$)', ',', a); s = a + ',' + b
    return '₹' + s
LAKH = ('lakh', 'लाख', 'লাখ')
def lakh(t, n): return f'₹{n / 100000:g} {t.t(LAKH)}'
def num(x): return f'{x:g}'
def prices(m): return sorted(v['price'] for v in m['variants'] if v.get('price'))
def on_sale(m): return m['status'] == 'on-sale'
def low(m): p = prices(m); return p[0] if p and on_sale(m) else None
def src(d, i): return next(s for s in d['sources'] if s['id'] == i)
def price_text(m, t): p = low(m); return t('from', p=inr(p)) if p else t('not_on_sale') if not on_sale(m) else t('tbc_long')

# ---------- photos from the original site ----------
def dims(p):
    b = p.read_bytes(); k = b[12:16]   # WebP header
    if k == b'VP8X': return int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1
    if k == b'VP8 ': return int.from_bytes(b[26:28], 'little') & 0x3fff, int.from_bytes(b[28:30], 'little') & 0x3fff
    v = int.from_bytes(b[21:25], 'little'); return (v & 0x3fff) + 1, ((v >> 14) & 0x3fff) + 1
PHOTO = {p.stem: dims(p) for p in sorted((ROOT / 'static/assets/img').glob('*.webp'))}
def img(k, alt, lazy=True):
    w, h = PHOTO[k]; w, h = (round(w * 330 / h), 330) if not lazy and h > 330 else (w, h); return f'<img src="{A[f"/assets/img/{k}.webp"]}" width="{w}" height="{h}" alt="{e(alt)}" ' + ('loading="lazy" decoding="async">' if lazy else 'fetchpriority="high">')
CREDIT = json.loads((ROOT / 'data/photos.json').read_text(encoding='utf-8'))   # freely licensed photos: who took them and under which licence
def credit(t, k):
    c = CREDIT.get(k)
    return f'<a href="{e(c["page"])}" rel="noopener nofollow">{e(c["by"])}</a>, ' + (f'<a href="{e(c["licence_url"])}" rel="noopener nofollow license">{e(c["licence"])}</a>' if c.get('licence_url') else e(c['licence'])) if c else ''
def pnote(t, k): return t('photo_note') + (f' <span class="credit">{t("photo_by")} {credit(t, k)}. {t("photo_edit")}</span>' if k in CREDIT else '')
def pic(k, seg, ev, alt, lazy=True): return img(k, alt, lazy) if k in PHOTO else art(seg, ev)
def figure(t, k, seg, ev, alt): return f'<div class="deco"><figure class="art{" photo" if k in PHOTO else ""}">{pic(k, seg, ev, alt, False)}<figcaption>{pnote(t, k) if k in PHOTO else t("art_note")}</figcaption></figure></div>'

# ---------- assets ----------
def assets():
    for d in ('img', 'fonts', 'js', 'css', None):   # style sheets last: they name the font file
        for p in sorted((ROOT / 'static').rglob('*')):
            r = p.relative_to(ROOT / 'static'); k = r.parts[1] if r.parts[0] == 'assets' and len(r.parts) > 2 else None
            if p.is_dir() or k != d: continue
            b = p.read_bytes()
            if d == 'css': b = re.sub(rb'/assets/fonts/[\w.-]+', lambda m: A[m[0].decode()].encode(), b)
            if d: r2 = r.with_name(f'{p.stem}.{h8(b)}{p.suffix}'); A['/' + str(r)] = '/' + str(r2); r = r2
            o = OUT / r; o.parent.mkdir(parents=True, exist_ok=True); o.write_bytes(b)
A, PAGES, OG = {}, [], []
THEME_JS = "(function(){var t;try{t=localStorage.getItem('wg-theme')}catch(e){}if(t!=='light'&&t!=='dark')t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';document.documentElement.setAttribute('data-theme',t)})();"
GA = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={SITE["ga4"]}"></script>\n'
      f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{SITE['ga4']}');</script>")
def ld(*items): return ''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>\n' for x in items if x)
def faq_ld(f): return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in f]} if f else None
def faq_html(t, f): return f'<section class="sec wrap" id="faq"><h2>{t("h_faq")}</h2><div class="faq">' + ''.join(f'<details{" open" if i == 0 else ""}><summary><h3>{e(q)}</h3></summary><p>{e(a)}</p></details>' for i, (q, a) in enumerate(f)) + '</div></section>' if f else ''
def sec(hd, body, id='', sub=''):
    i, s = f' id="{id}"' if id else '', f'<p class="sub">{sub}</p>' if sub else ''
    return f'<section class="sec wrap"{i}><h2>{hd}</h2>{s}{body}</section>'
def links(t, items): return '<ul class="chips">' + ''.join(f'<li><a class="chip" href="{u}">{e(x)}</a></li>' for u, x in items) + '</ul>'

def brand_label(t, b): return BRANDS[b]['name']
def nav(t, slug):
    al = lambda q: ''.join(f'<a href="{t.url(b)}">{e(BRANDS[b]["name"])}</a>' for b in q)
    tl = ''.join(f'<a href="{t.url(s)}">{t.t(x["name"])}</a>' for s, x in TOOLS.items())
    cl = ''.join(f'<a href="{t.url(s)}">{t.t(x["name"])}</a>' for s, x in CATS.items())
    return al([b for b in BR if b not in EVB]), al([b for b in BR if b in EVB]), tl, cl

def page(t, slug, title, desc, body, kind='page', crumbs=(), extra_ld=(), og=None, langs=LANGS, index=True, lastmod=None, share=True):
    lang = t.l; canon = BASE + ('' if t.url(slug) == '/' else t.url(slug)) + ('/' if t.url(slug) == '/' else '')
    alt = {l: BASE + L(l).url(slug) for l in langs}
    full = f'{title} | {NAME}' if NAME not in title and len(f'{title} | {NAME}') <= 60 else title
    og = og or {}
    spec = {'title': og.get('title', title), 'support': og.get('support', desc.split('. ')[0]), 'eyebrow': og.get('eyebrow', ''), 'art': og.get('art', 'roadster'), 'ev': og.get('ev', False), 'lang': lang, 'url': BASE.split('//')[1], **({'photo': og['photo'], 'v': A[f"/assets/img/{og['photo']}.webp"][-15:]} if og.get('photo') in PHOTO else {}), **({'pair': og['pair'], 'v': ''.join(A[f'/assets/img/{k}.webp'][-15:] for k in og['pair'] if k in PHOTO)} if og.get('pair') else {})}
    oname = f'{lang}-{slug or "home"}'
    if index: OG.append({'name': oname, 'spec': spec})
    ogurl = f'{BASE}/og/{oname if index else lang + "-home"}.jpg' + (f'?v={h8(json.dumps(spec, sort_keys=True))}' if index else '')
    bl, el, tl, cl = nav(t, slug); li = lambda x: ''.join(f'<li>{a}</li>' for a in re.findall('<a.*?</a>', x))
    bc = ''
    if crumbs:
        tr = [(t('home'), t.url(''))] + list(crumbs)
        bc = f'<nav class="crumbs wrap" aria-label="{t("breadcrumb")}"><ol>' + ''.join(f'<li><a href="{u}">{e(n)}</a></li>' if i < len(tr) - 1 else f'<li><span aria-current="page">{e(n)}</span></li>' for i, (n, u) in enumerate(tr)) + '</ol></nav>'
        extra_ld = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': BASE + u} for i, (n, u) in enumerate(tr)]}] + list(extra_ld)
    if index:
        photo = og.get('photo') if og.get('photo') in PHOTO and kind in ('model', 'brand') else None
        extra_ld = [{'@context': 'https://schema.org', '@type': 'CollectionPage' if kind in ('brand', 'list') else 'WebPage', '@id': canon + '#page', 'name': title, 'description': desc, 'url': canon, 'inLanguage': lang, 'dateModified': lastmod or SITE['updated'], 'isPartOf': {'@type': 'WebSite', '@id': BASE + '/#website', 'name': NAME, 'url': BASE + '/'}, 'publisher': {'@type': 'Organization', '@id': BASE + '/#org', 'name': NAME, 'url': BASE + '/'},
            **({'primaryImageOfPage': {'@type': 'ImageObject', 'url': BASE + A[f'/assets/img/{photo}.webp'], 'width': PHOTO[photo][0], 'height': PHOTO[photo][1]}} if photo else {})}] + list(extra_ld)
    langm = ''.join(f'<a href="{L(l).url(slug if l in langs else "")}" lang="{l}" hreflang="{l}"{" aria-current=true" if l == lang else ""}>{LANG_NAME[l]}</a>' for l in LANGS)
    i18n = json.dumps({k: t(k) for k in ('none', 'offline', 'copied', 'copy', 'ios_t', 'ios_p', 'close')}, ensure_ascii=False)
    sh = lambda: ('<div class="share"><button type="button" class="wa" data-ch="wa">' + I['wa'] + '<span>WhatsApp</span></button>' + f'<button type="button" data-ch="native" hidden aria-label="{t("more")}">{I["share"]}</button>'
        + ''.join(f'<button type="button" data-ch="{k}" aria-label="{n}">{I[i]}</button>' for k, n, i in (('tg', 'Telegram', 'tg'), ('fb', 'Facebook', 'fb'), ('x', 'X', 'xx'), ('li', 'LinkedIn', 'li'), ('mail', t('email'), 'mail'), ('copy', t('copy'), 'copy'))) + '</div>')
    sblock = f'<section class="sec wrap share-block"><div class="card scard"><div><h2 class="h" style="font-size:1.15rem;margin-bottom:.2rem">{t("share_t")}</h2><p class="muted">{t("share_s")}</p></div>{sh()}</div></section>' if share else ''
    sui = (f'<button type="button" class="fab">{I["share"]}<span>{t("share")}</span></button><dialog id="sheet" aria-labelledby="sht"><div class="sheet"><div class="top"><h2 id="sht" style="font-size:1.1rem">{t("share")}</h2><button type="button" class="ib" data-close aria-label="{t("close")}">{I["x"]}</button></div><p class="prev note" style="white-space:pre-line;margin:0 0 1rem"></p>{sh()}</div></dialog><div class="toast" role="status"></div>') if share else ''
    hre = ''.join(f'<link rel="alternate" hreflang="{l}" href="{u}">\n' for l, u in alt.items()) + f'<link rel="alternate" hreflang="x-default" href="{alt["en"]}">\n' if len(langs) > 1 and index else ''
    robots = 'index,follow,max-image-preview:large' if index and SITE['indexable'] else 'noindex,follow'
    ads = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={SITE["adsense_client"]}" crossorigin="anonymous"></script>\n' if SITE['ads'] and index else ''
    foot_l = [('about-us', 'about'), ('contact-us', 'contact'), ('faq-page', 'faq')] + ([('photo-credits', 'credits')] if CREDIT else [])
    tjs = f'\n<script src="{A["/assets/js/tools.js"]}" defer></script>' if kind in ('tool', 'compare') else ''
    doc = f'''<!doctype html>
<html lang="{lang}" data-kind="{kind}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canon}">
{hre}<script>{THEME_JS}</script>
<meta name="color-scheme" content="light dark">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#ffffff">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#16191c">
<link rel="preload" href="{A['/assets/fonts/inter-var.woff2']}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{A['/assets/css/site.css']}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-48x48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="apple-mobile-web-app-title" content="{NAME}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:locale" content="{LOCALE[lang]}">
{''.join(f'<meta property="og:locale:alternate" content="{LOCALE[l]}">' + chr(10) for l in langs if l != lang)}<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{ogurl}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{ogurl}">
<meta name="twitter:image:alt" content="{e(title)}">
{ld(*extra_ld)}{GA}
{ads}</head>
<body>
<a class="skip" href="#main">{t('skip')}</a>
<header class="nav"><div class="wrap">
<a class="brand" href="{t.url('')}">{mark()}<span>{NAME}</span></a>
<nav class="links" aria-label="{t('menu')}"><details class="drop"><summary>{t('brands')}</summary><div class="wide"><b>{t('b_petrol')}</b>{bl}<b>{t('b_ev')}</b>{el}</div></details><a href="{t.url('ev')}">{t('ev_nav')}</a><a href="{t.url('upcoming-bikes')}">{t('up_nav')}</a><a href="{t.url('compare-bikes')}">{t('compare')}</a><details class="drop"><summary>{t('tools')}</summary><div>{tl}</div></details></nav>
<button type="button" class="ib" data-search aria-label="{t('search')}">{I['search']}</button>
<details class="drop lang"><summary class="ib" aria-label="{LANG_SHORT[lang]}, {t('language')}: {LANG_NAME[lang]}"><span aria-hidden="true">{LANG_SHORT[lang]}</span></summary><div>{langm}</div></details>
<div class="slot"><button type="button" class="ib install" hidden aria-label="{t('install')}">{I['install']}</button><button type="button" class="ib theme" aria-label="{t('theme')}">{I['moon']}{I['sun']}</button></div>
<button type="button" class="ib menu" aria-label="{t('menu')}" aria-expanded="false" aria-controls="menu">{I['menu']}</button>
</div></header>
<nav class="mobile" id="menu" aria-label="{t('menu')}"><h2>{t('cats')}</h2><ul class="one">{li(cl)}</ul><h2>{t('b_petrol')}</h2><ul>{li(bl)}</ul><h2>{t('b_ev')}</h2><ul>{li(el)}</ul><h2>{t('tools')}</h2><ul class="one"><li><a href="{t.url('compare-bikes')}">{t.t(COMPARE['name'])}</a></li>{li(tl)}</ul></nav>
<main id="main">
{bc}
{body}
{sblock}
</main>
<footer class="foot"><div class="wrap"><div class="cols">
<div><h2>{t('cats')}</h2><ul>{li(cl)}<li><a href="{t.url('electric-scooters')}">{t('up_es')}</a></li></ul></div>
<div><h2>{t('tools')}</h2><ul><li><a href="{t.url('compare-bikes')}">{t.t(COMPARE['name'])}</a></li>{li(tl)}</ul></div>
<div><h2>{t('f_legal')}</h2><ul>{''.join(f'<li><a href="{t.url(s)}">{t(k)}</a></li>' for s, k in foot_l)}<li><a href="/privacy-policy">{t('privacy')}</a></li><li><a href="/terms-and-conditions">{t('terms')}</a></li><li><a href="{t.url('sitemap')}">{t('sitemap')}</a></li></ul></div>
</div><div class="fine"><p>{t('disclaimer')}</p><p>© <span class="wg-year ng-year">{SITE['year']}</span> | {t('product_of')} <a href="https://anupammondal.in">anupammondal.in</a><br>{t('built')}</p></div></div></footer>
{sui}
<dialog id="search" aria-label="{t('search')}" data-src="{{SEARCH_{lang}}}"><div class="sbar">{I['search'].replace('<svg', '<svg width="20" height="20"')}<input id="q" type="search" placeholder="{t('search_ph')}" aria-label="{t('search_ph')}" autocomplete="off"><button type="button" class="ib" data-close aria-label="{t('close')}">{I['x']}</button></div><ul class="hits"></ul></dialog>
<script type="application/json" id="wg-i18n">{i18n}</script>
<script src="{A['/assets/js/site.js']}" defer></script>{tjs}
</body>
</html>
'''
    PAGES.append({'lang': lang, 'slug': slug, 'html': doc, 'index': index, 'langs': langs, 'lastmod': lastmod or SITE['updated'], 'title': title, 'kind': kind, 'photos': [x for x in (og.get('pair') or [og.get('photo')]) if x in PHOTO and kind in ('model', 'brand', 'vs')]})

# ---------- shared blocks ----------
def tile(t, slug):
    m = MODELS[slug]; ev = m['fuel'] == 'electric'
    return f'<li><a class="card tile" href="{t.url(slug)}"><span class="ic{" photo" if slug in PHOTO else ""}">{pic(slug, m["segment"], ev, "")}</span><h3>{e(m["name"])}</h3><span class="muted small">{t("electric") if ev else (t("cng") + " · " if m.get("cng") else "") + t("seg_" + m["segment"])}{" · " + num(m["headline"]["cc"]) + " cc" if m["headline"]["cc"] else ""}</span><span class="amt">{price_text(m, t)}</span></a></li>'
def grid(t, slugs): return '<ul class="grid">' + ''.join(tile(t, s) for s in slugs) + '</ul>'
def src_official(m, i): return next(x['official'] for x in m['sources'] if x['id'] == i)
def rows_all():
    """Every model we have a checked starting price for: our pages plus the brand price lists."""
    out = []
    for b in BR:
        links_ = [r['model'] for r in BRANDS[b]['range'] if r.get('model')]; linked = set(links_)
        for r in BRANDS[b]['range']:
            s = r.get('model'); page_ = s if s in MODELS else None
            m = MODELS[s] if page_ and links_.count(s) == 1 else None  # one page for a whole series: keep each row's own name and price
            p = low(m) if m else r['price_from']
            if p: out.append({'name': m['name'] if m else (r['name'] if r['name'].startswith(BRANDS[b]['name'].split()[0]) else f"{label(b)} {r['name']}"), 'slug': page_, 'brand': b, 'seg': r['segment'], 'ev': r['fuel'] == 'electric', 'cc': (m['headline']['cc'] if m else r.get('cc')), 'price': p, 'city': m['city'] if m else r['city'], 'checked': (m or BRANDS[b])['checked'], 'press': not (src(m, next(v['source'] for v in m['variants'] if v.get('price') == p)) if m else src(BRANDS[b], r['source']))['official'], 'also': {**r['also'], 'who': src(BRANDS[b], r['also']['source'])['title'].split(':')[0]} if r.get('also') and p == r['price_from'] else None})
        for s, m in MODELS.items():
            if m['brand'] == b and s not in linked and low(m):
                out.append({'name': m['name'], 'slug': s, 'brand': b, 'seg': m['segment'], 'ev': m['fuel'] == 'electric', 'cc': m['headline']['cc'], 'price': low(m), 'city': m['city'], 'checked': m['checked']})
    return sorted(out, key=lambda r: (r['price'], r['name']))
def also(m):
    """Second price source: its name, lowest and highest price, and the name of the main source."""
    a = sorted((v['also']['price'], src(m, v['also']['source'])['title'].split(':')[0]) for v in m['variants'] if v.get('also'))
    if 2 * len(a) < len(prices(m)): return {}   # only a version or two: the table shows it, the page does not speak for the whole range
    return {'w2': a[0][1], 'q': inr(a[0][0]), 'q2': inr(a[-1][0]), 'w1': src(m, m['variants'][0]['source'])['title'].split(':')[0]} if a else {}
def second(m, v): return f'<br><span class="alt">{e(src(m, v["also"]["source"])["title"].split(":")[0])}: {inr(v["also"]["price"])}</span>' if v.get('also') else ''
def price_table(t, rows, cc_only=False):   # cc_only: the heading already names the type
    def row(r):
        n = f'<a href="{t.url(r["slug"])}">{e(r["name"])}</a>' if r['slug'] else e(r['name'])
        k = t('electric') if r['ev'] else t('seg_' + r['seg'])
        if r['cc']: k = (f'{k} · ' if not cc_only else '') + f'{num(r["cc"])} cc'
        if r['slug'] and MODELS[r['slug']].get('cng'): k = f'{t("cng")} · {k}'
        x = f'<br><span class="alt">{e(r["also"]["who"])}: {inr(r["also"]["price"])}</span>' if r.get('also') else ''
        return f'<tr><th scope="row">{n}</th><td class="num">{inr(r["price"])}<br><span class="muted small" style="font-weight:400">{e(t.city(r["city"]))}</span>{x}</td><td>{k}</td></tr>'
    return f'<div class="tbl"><table><thead><tr><th scope="col">{t("model")}</th><th scope="col">{t("start_price")}</th><th scope="col">{t("engine_cc") if cc_only else t("type")}</th></tr></thead><tbody>' + ''.join(map(row, rows)) + '</tbody></table></div>'
def press(t, rows):
    """Said once under a list when some of its prices are not from the maker."""
    return (f'<p class="note">{t("press_note")}' + (f' {t("also_note" if any(r.get("also") and r["ev"] for r in rows) else "also_note_p")}' if any(r.get('also') for r in rows) else '') + '</p>') if any(r.get('press') for r in rows) else ''
def sources(t, d):
    return sec(t('sources'), '<ul class="list">' + ''.join(f'<li><a href="{e(s["url"])}" rel="noopener nofollow"{" data-oem" if s["official"] else ""}>{e(s["title"])}</a> <span class="muted small">{t("checked", d=t.date(s["seen"]))}</span></li>' for s in d['sources']) + '</ul>', 'sources')
def bullets(t, v, c=''): return f'<ul class="list {c}">' + ''.join(f'<li>{e(x)}</li>' for x in t.t(v)) + '</ul>'
VS = {frozenset((x['a'], x['b'])): k for k, x in PAIRS.items()}
def cmp_url(t, a, b): return t.url(VS[frozenset((a, b))]) if frozenset((a, b)) in VS else t.url('compare-bikes') + f'?a={a}&amp;b={b}'
def l_kw(t, v): x = lakh(t, v); return {'p': x, 'x': x.lstrip('₹')}
def cc_links(t, skip=None): return links(t, [(t.url(s), t.t(x['short'])) for s, x in LISTS.items() if s != skip])
def bands(t): return [(t.url(s), t('l_h1', **l_kw(t, v)).split(' (')[0]) for s, v in BANDS] + [(t.url('electric-scooters'), t('up_es'))]
BANDS = [('bikes-under-1-lakh', 100000), ('bikes-under-1-5-lakh', 150000), ('bikes-under-2-lakh', 200000)]
LATEST = max([m['checked'] for m in MODELS.values()] + [b['checked'] for b in BRANDS.values()])

# ---------- pages ----------
def model(t, s):
    m = MODELS[s]; ev = m['fuel'] == 'electric'; n = m['name']; hd = m['headline']; p = prices(m) if on_sale(m) else []
    sale = on_sale(m); city = t.city(m['city']); chk = t.date(m['checked']); b = m['brand']; al = also(m) if p else {}
    tn = tname(s); k = 'd' if not sale else 'e' if ev else ('m' if m['mileage'] else 'x') + ('1' if len(m['variants']) == 1 else ''); X = MODEL_X.get(s, {})
    title = fit(t, X.get('title', {}).get(t.i) or T[k + '_title'], m['checked'], n=tn)
    h1 = (X.get('h1', {}).get(t.i) or t.t(T[k + '_h1'])).format(n=tn, nv=nat(t, 'models', s))
    if p:
        it = ([t('i_var', v=len(m['variants']))] if len(m['variants']) > 1 else []) + ([t('i_range') if ev else t('i_mil')] if m['mileage'] else []) + [t('i_specs')] + ([t('i_col')] if m.get('colours') else []) + [t('i_riv')]
        while True:
            desc = t('desc_also' if al else 'desc' if p[0] != p[-1] else 'desc1', n=tn, **al, p=inr(p[0]), c=city, d=chk, list=it[0] if len(it) == 1 else ', '.join(it[:-1]) + t('and') + it[-1])
            if t.l == 'bn' and m['city'].startswith('India'): desc = desc.replace('ভারতে ', '', 1)   # the place in brackets is already India
            if len(desc) <= 155 or len(it) == 1: break
            it.pop()
    else: desc = t('d_desc', n=tn, c=city, d=chk)
    unoff = any(v.get('price') and not src(m, v['source'])['official'] for v in m['variants'])
    al_line = f'<p class="src">{e(t("from_also", **al))}</p>' if al else ''
    chips = [t('electric') if ev else t('cng') if m.get('cng') else t('petrol'), t('seg_' + m['segment'])] + ([f'{num(hd["cc"])} cc'] if hd['cc'] else []) + ([f'{num(hd["battery_kwh"])} kWh'] if hd['battery_kwh'] else []) + ([] if sale else [t('discontinued')])
    o = f'<section class="hero two wrap"><div><h1>{e(h1)}</h1><p class="lead">{e(t.t(m["summary"]))}</p><ul class="chips">' + ''.join(f'<li class="chip">{e(c)}</li>' for c in chips) + '</ul>'
    o += f'<div class="price" data-share><b>{price_text(m, t)}</b>{al_line}<p class="src">{(t("exshow", c=city) + " · ") if p else ""}{t("checked", d=chk)}</p></div>'
    o += f'<div class="btns"><a class="btn" href="{cmp_url(t, s, next((r for r in m["rivals"] if r in MODELS and frozenset((s, r)) in VS), m["rivals"][0]))}">{t("compare")}</a>' + (f'<a class="btn alt" href="#emi">{t("h_emi")}</a>' if p else '') + f'</div></div>{figure(t, s, m["segment"], ev, n)}</section>'
    if sale:
        note = lambda v: f'<br><span class="muted small" style="font-weight:400">{e(t.t(v["note"]).rstrip(".।"))}</span>' if v.get('note') else ''
        tb = f'<div class="tbl"><table><caption>{t("exshow", c=city)} · {t("checked", d=chk)}</caption><thead><tr><th scope="col">{t("variant")}</th><th scope="col">{t("price_col")}</th></tr></thead><tbody>'
        tb += ''.join(f'<tr><th scope="row">{e(v["name"])}{note(v)}</th><td class="num">{inr(v["price"]) if v.get("price") else t("tbc")}{second(m, v)}</td></tr>' for v in m['variants']) + '</tbody></table></div>'
        if m.get('price_note'): tb += f'<p class="note warn">{e(t.t(m["price_note"]))}</p>'
        if (unoff or any(v.get('also') for v in m['variants'])) and not m.get('price_note'): tb += f'<p class="note">{t("press_note")}' + (f' {t("also_note")}' if any(v.get('also') for v in m['variants']) else '') + '</p>'
        o += sec(t('h_price'), tb + f'<p class="note">{t("onroad_note")} <a href="{t.url("faq-page")}">{t("see_onroad")}</a></p>', 'price')
    elif m.get('price_note'): o += sec(t('h_price'), f'<p class="note warn" style="margin:0">{e(t.t(m["price_note"]))}</p>', 'price')
    fx = [(k, f'{num(hd[f])} {u}' + (f'<br><span class="muted small" style="font-weight:400">{t("petrol")}</span>' if f == 'mileage_kmpl' and m.get('cng') else '')) for k, f, u in ((t('spec_range'), 'range_km', 'km'), (t('spec_kmpl'), 'mileage_kmpl', 'km/l'), (t.t(SPEC['power']), 'power_ps', 'PS'), (t('spec_weight'), 'kerb_kg', 'kg'), (t('spec_seat'), 'seat_mm', 'mm'), (t('spec_tank'), 'tank_l', 'L')) if hd[f]]
    if fx: o += sec(t('h_facts'), '<dl class="facts">' + ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in fx) + '</dl>' + (f'<p class="src">{t("facts_for", v=e(m["headline_for"]))}</p>' if m.get('headline_for') else '') + (f'<p class="more"><a href="{t.url("bike-seat-height-list")}">{t("see_seat")}</a></p>' if hd['seat_mm'] and sale else ''), 'facts')
    mi = m['mileage']
    o += sec(t('h_range') if ev else t('h_mileage'), '<div class="card">' + (f'<p class="{"big" if len(t.t(mi["text"])) < 30 else "lead"}">{e(t.t(mi["text"]))}</p><p class="muted">{"" if m.get("cng") else (t("claimed") if src_official(m, mi["source"]) else t("arai_note")) + ("." if t.l == "en" else "।") + " "}{t("claimed_note")}</p>' if mi else f'<p>{t("no_range") if ev else t("no_mileage")}</p>') + f'<div class="btns"><a class="btn alt" href="{t.url("ev-vs-petrol-calculator" if ev else "fuel-cost-calculator")}">{t("ev_cta") if ev else t("fuel_cta")}</a>' * (not m.get('battery_plan')) + ('' if ev else f'<a class="btn alt" href="{t.url("bike-mileage-list")}">{t("see_mil")}</a>') + '</div></div>', 'mileage')
    o += sec(t('h_specs'), '<div class="tbl"><table class="specs"><tbody>' + ''.join(f'<tr><th scope="row">{t.t(SPEC[x["key"]])}</th><td>{e(t.t(x["value"]))}</td></tr>' for x in m['specs']) + '</tbody></table></div>', 'specs')
    if m.get('colours'): o += sec(t('h_colours'), '<ul class="chips" style="margin:0">' + ''.join(f'<li class="chip">{e(c)}</li>' for c in m['colours']['names']) + f'</ul><p class="src">{t("colours_note" if src_official(m, m["colours"]["source"]) else "colours_press")}</p>', 'colours')
    o += sec(t('h_suits'), '<div class="card">' + bullets(t, m['suits']) + '</div>', 'suits')
    o += f'<section class="sec wrap"><div class="grid two"><div class="card"><h2 class="h" style="font-size:1.15rem">{t("h_pros")}</h2>{bullets(t, m["pros"], "good")}</div><div class="card"><h2 class="h" style="font-size:1.15rem">{t("h_cons")}</h2>{bullets(t, m["cons"], "bad")}</div></div></section>'
    rv = [s] + [r for r in m['rivals'] if r in MODELS and r != s]
    def cell(r):
        x = MODELS[r]; H = x['headline']; kl = sorted(float(k) for k in re.findall(r'([\d.]+) km/l', x['mileage']['text']['en'])) if x['mileage'] else []
        a = f'{num(H["battery_kwh"])} kWh' if H['battery_kwh'] else x['battery_text'] if x.get('battery_text') else f'{num(H["cc"])} cc' if H['cc'] else '–'
        c = f'{num(H["range_km"])} km' if H['range_km'] else x['range_text'] if x.get('range_text') else f'{num(H["mileage_kmpl"])} km/l' + on_petrol(t, x) if H['mileage_kmpl'] else f'{num(kl[0])}–{num(kl[-1])} km/l' if len(kl) > 1 else '–'
        rtr = r == 'tvs-rtr'; sh = 'Apache RTR 160 4V' if rtr else x['short']; lo = next(v['price'] for v in x['variants'] if v['name'] == sh) if rtr else low(x)   # the RTR headline figures are for the 160 4V only
        nm = f'<b>{e(sh)}</b>' if r == s else f'<a href="{t.url(r)}">{e(sh)}</a>'
        return f'<tr><th scope="row">{nm}</th><td class="num">{inr(lo) if lo else t("tbc") if on_sale(x) else t("discontinued")}{f"<br><span class='muted small' style='font-weight:400'>{e(t.city(x['city']))}</span>" if x["city"] != m["city"] else ""}{f"<br><span class='alt'>{e(also(x)['w2'])}: {also(x)['q']}</span>" if also(x) else ""}</td><td>{a}</td><td>{num(H["power_ps"]) + " PS" if H["power_ps"] else x.get("power_text", "–")}</td><td>{c}</td></tr>'
    o += sec(t('h_rivals'), f'<div class="tbl"><table><thead><tr><th scope="col">{t("model")}</th><th scope="col">{t("start_price")}</th><th scope="col">{t("spec_kwh") if ev else t("spec_cc")}</th><th scope="col">{t.t(SPEC["power"])}</th><th scope="col">{t("spec_range") if ev else t("spec_kmpl")}</th></tr></thead><tbody>' + ''.join(map(cell, rv)) + '</tbody></table></div>' + (f'<p class="src">{t("rv_note")}{" " + t("rv_also") if any(also(MODELS[r]) for r in rv) else ""}{" " + t("emi_plan") if m.get("battery_plan") else ""}</p>' if ev else '') + links(t, [(cmp_url(t, s, r), t('vs', a=m['short'], b=MODELS[r]['short'])) for r in rv[1:]]), 'rivals')
    faqs = []
    if p:
        P = p[0]; d = round(P * .2); l = P - d; i = .105 / 12; em = l * i * (1 + i) ** 36 / ((1 + i) ** 36 - 1)
        o += sec(t('h_emi'), f'<div class="card"><p>{t("emi_text", p=inr(P), d=inr(d), l=inr(l), e=inr(em))}</p><p class="muted small">{t("emi_also", **al) + " " if al else ""}{t("emi_note")}{" " + t("emi_plan") if m.get("battery_plan") else ""}</p><div class="btns"><a class="btn alt" href="{t.url("bike-loan-emi-calculator")}">{t("emi_cta")}</a></div></div>', 'emi')
        faqs.append((t('fq_price', n=n), t('fa_price_also', n=n, a=inr(p[0]), b=inr(p[-1]), c=city, d=chk, **al) if al and p[0] != p[-1] else t('fa_price1', n=n, a=inr(p[0]), c=city, d=chk) if p[0] == p[-1] else t('fa_price2', n=n, a=inr(p[0]), b=inr(p[-1]), c=city, d=chk)))
    if mi: faqs.append((t('fq_range' if ev else 'fq_mil', n=n), t('fa_mil', v=t.t(mi['text']).rstrip('.।'))))
    faqs += [(t.t(f['q']), t.t(f['a'])) for f in m['faqs']]
    o += faq_html(t, faqs) + sources(t, m)
    same = [x for x in MODELS if x != s and x not in rv and MODELS[x]['brand'] == b]
    o += sec(t('h_related'), links(t, [(t.url(b), t('b_link', b=label(b)))] + [(t.url(x), t.t(LISTS[x]['short'])) for x in LISTS if m['segment'] != 'scooter' and 'cc' in LISTS[x] and hd['cc'] and LISTS[x]['cc'][0] <= hd['cc'] < LISTS[x]['cc'][1]] + ([(t.url('electric-scooters'), t('up_es')) if ev else (t.url('scooters'), t('up_ps'))] if m['segment'] == 'scooter' else [(t.url('electric-bikes'), t('ev_link'))] if ev else []) + [(t.url(x), MODELS[x]['name']) for x in same] + [(t.url('compare-bikes'), t.t(COMPARE['name']))]))
    prod = {'@context': 'https://schema.org', '@type': 'Product', 'name': n, 'description': t.t(m['summary']), 'category': ('Electric ' if ev else '') + ('scooter' if ev else 'Scooter') if m['segment'] == 'scooter' else 'Moped' if m['segment'] == 'moped' else 'Electric motorcycle' if ev else 'Motorcycle', **({'image': [BASE + A[f'/assets/img/{s}.webp']]} if s in PHOTO else {}), **({'alternateName': [x for x in (tn if tn != n else '', nat(t, 'models', s)) if x]} if tn != n or t.l != 'en' else {}), 'brand': {'@type': 'Brand', 'name': n.split()[0] if n.split()[0] != 'Royal' else 'Royal Enfield'}, 'url': BASE + t.url(s), 'offers': {'@type': 'AggregateOffer', 'priceCurrency': 'INR', 'lowPrice': p[0], 'highPrice': p[-1], 'offerCount': len(p)}} if p else None
    page(t, s, title, desc, o, 'model', [(BRANDS[b]['name'], t.url(b)), (m['short'], t.url(s))], [prod, faq_ld(faqs)], {'title': tn, 'support': (price_text(m, t) + (' · ' + t('exshow', c=city) if p else '')), 'eyebrow': t('checked', d=chk), 'art': m['segment'], 'ev': ev, 'photo': s}, lastmod=m['checked'])

def brand(t, b):
    d = BRANDS[b]; rows = [r for r in rows_all() if r['brand'] == b]; X = BRAND_X.get(b, {}); lb = label(b); sc = {r['seg'] == 'scooter' for r in rows}; k = t({(0, 0): 'k_bikes', (0, 1): 'kb_s', (0, 2): 'k_both', (1, 0): 'kb_eb', (1, 1): 'kb_es', (1, 2): 'kb_e'}[b in EVB, 2 if len(sc) > 1 else int(True in sc)])
    title = fit(t, X.get('title', CT['bk_title'] if b in EVB or sc == {True} else T['b_title']), d['checked'], b=lb, r=len(rows), k=k); h1 = t.t(X.get('h1', T['b_h1'])).format(b=lb, nv=nat(t, 'brands', b), k=k)
    desc = t('b_desc', b=lb, r=len(rows), p=inr(rows[0]['price']), d=t.date(d['checked']))
    mine = [s for s in MODELS if MODELS[s]['brand'] == b]; seg = rows[0]['seg'] if not mine and rows else MODELS[mine[0]]['segment'] if mine else 'roadster'
    ph = next((s for s in mine if s in PHOTO), b)
    o = f'<section class="hero two wrap"><div><h1>{e(h1)}</h1><p class="lead">{e(t.t(d["intro"]))}</p><p class="src" data-share>{(d["name"] + ": " + t("from", p=inr(rows[0]["price"])) + " · ") if rows else ""}{t("checked", d=t.date(d["checked"]))}</p><div class="btns"><a class="btn alt" href="{e(d["site"])}" rel="noopener nofollow" data-oem>{t("official_site", b=d["name"])}</a></div></div>{figure(t, ph, seg, b in EVB, MODELS[ph]["name"] if ph in MODELS else d["name"])}</section>'
    if rows: o += sec(t('h_range_table', b=e(d['name'])), price_table(t, rows) + press(t, rows) + f'<p class="note">{t("onroad_note")}</p>', 'prices')
    if mine: o += sec(t('h_models'), grid(t, mine))
    nx = [r for r in UP['items'] if BY_NAME.get(r['brand'].lower()) == b]
    if nx: o += sec(t('up_mod'), up_cards(t, nx), 'upcoming')
    fq = [(t.t(f['q']), t.t(f['a'])) for f in d['faqs']]
    o += faq_html(t, fq) + sources(t, d) + sec(t('h_other_brands'), links(t, [(t.url(x), BRANDS[x]['name']) for x in BR if x != b]))
    page(t, b, title, desc, o, 'brand', [(d['name'], t.url(b))], [faq_ld(fq)], {'title': re.sub(r' \(.*?\)', '', h1), 'support': (t('from', p=inr(rows[0]['price'])) if rows else t('tbc_long')), 'eyebrow': t('checked', d=t.date(d['checked'])), 'art': seg, 'ev': b in EVB, 'photo': ph}, lastmod=d['checked'])

def item_list(t, title, rows):
    """Only models that have a page of their own, in the order shown."""
    x = [r for r in rows if r['slug']]; seen = []
    for r in x:
        if r['slug'] not in [q['slug'] for q in seen]: seen.append(r)
    return {'@context': 'https://schema.org', '@type': 'ItemList', 'name': title, 'numberOfItems': len(seen), 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': r['name'], 'url': BASE + t.url(r['slug'])} for i, r in enumerate(seen)]} if seen else None
def note_onroad(t, rows=()): return press(t, rows) + f'<p class="note">{t("onroad_note")} <a href="{t.url("faq-page")}">{t("see_onroad")}</a> {t("src_where")}</p>'
def is_bike(r): return r['seg'] != 'scooter' and not r['ev']
def listing(t, slug, limit):
    ev = limit is None; rows = [r for r in rows_all() if (r['ev'] and r['seg'] == 'scooter' if ev else r['price'] < limit)]
    d = t.date(LATEST); kw = {} if ev else l_kw(t, limit)
    k = 'ev' if ev else 'l'; title, desc, h1 = fit(t, T[k + '_title'], LATEST, r=len(rows), **kw), t(k + '_desc', d=d, r=len(rows), b=len({r['brand'] for r in rows}), **kw), t(k + '_h1', **kw)
    lower = [v for _, v in BANDS if not ev and v < limit]
    if ev: parts = [(None, rows)]
    elif not lower: parts = [(t('bikes'), [r for r in rows if r['seg'] != 'scooter']), (t('scooters'), [r for r in rows if r['seg'] == 'scooter'])]
    else:   # the part only this page has comes first
        v = lower[-1]; z = l_kw(t, v); parts = [(t('l_band', a=z['p'], xa=z['x'], **kw), [r for r in rows if r['price'] >= v]), (t('l_short', **z), [r for r in rows if r['price'] < v])]
    o = f'<section class="hero wrap"><div><h1>{e(h1)}</h1><p class="lead" data-share>{t("l_lead", n=len(rows))} {t("checked", d=d)}{"." if t.l == "en" else "।"}</p></div></section>'
    o += ''.join(sec(f'{h} <span class="muted">({len(x)})</span>', price_table(t, x)) if h else f'<section class="wrap">{price_table(t, x)}</section>' for h, x in parts) + f'<section class="wrap">{note_onroad(t, rows)}</section>'
    if ev: o += f'<section class="wrap"><p class="note">{t("ev_more")} <a href="{t.url("electric-bikes")}">{t("ev_link")}</a></p></section>' + sec(t('h_models'), grid(t, [s for s in MODELS if MODELS[s]['fuel'] == 'electric' and MODELS[s]['segment'] == 'scooter'])) + sec(t('h_popular'), pop_links(t, True))
    o += sec(t('h_budget'), links(t, [x for x in bands(t) if x[0] != t.url(slug)])) + sec(t('h_cc'), cc_links(t)) + sec(t('h_tools'), tool_tiles(t))
    sh = h1.split(' (')[0]
    page(t, slug, title, desc, o, 'list', ([(t.t(CATS['ev']['name']), t.url('ev'))] if ev else []) + [(sh, t.url(slug))], [item_list(t, title, [r for _, x in parts for r in x])], {'title': sh, 'support': t('checked', d=d), 'art': 'scooter' if ev else 'commuter', 'ev': ev, 'photo': 'ather-rizta' if ev else 'honda-sp-125'}, lastmod=LATEST)

def on_petrol(t, m): return f' ({t("petrol").lower()})' if m.get('cng') else ''   # a CNG bike's km/l is for petrol only
def detail_table(t, slugs, order):
    """Checked figures for models that have a page. order: headline fields, main one first."""
    C = {'kmpl': (t('spec_kmpl'), 'mileage_kmpl', 'km/l'), 'seat': (t('spec_seat'), 'seat_mm', 'mm'), 'kerb': (t('spec_weight'), 'kerb_kg', 'kg'), 'power': (t.t(SPEC['power']), 'power_ps', 'PS')}
    h = ''.join(f'<th scope="col">{C[k][0]}</th>' for k in order)
    def row(s):
        H = MODELS[s]['headline']; n, p = MODELS[s]['name'], low(MODELS[s])
        if s == 'tvs-rtr': n = 'TVS Apache RTR 160 4V'; p = next(v['price'] for v in MODELS[s]['variants'] if v['name'] == 'Apache RTR 160 4V')   # the headline figures are for this bike only
        vn = MODELS[s].get('headline_for'); mi = MODELS[s]['mileage']; kl = sorted(float(k) for k in re.findall(r'([\d.]+) km/l', mi['text']['en'])) if mi and not H['mileage_kmpl'] else []
        gap = f'{num(kl[0])}–{num(kl[-1])} km/l' if len(kl) > 1 else '–'   # sources disagree: same range as the rivals table
        return f'<tr><th scope="row"><a href="{t.url(s)}">{e(n)}</a>' + (f'<br><span class="muted small" style="font-weight:400">{e(vn)}</span>' if vn else '') + '</th>' + ''.join(f'<td class="num">{num(H[C[k][1]]) + " " + C[k][2] + (on_petrol(t, MODELS[s]) if k == "kmpl" else "") if H[C[k][1]] else gap if k == "kmpl" else "–"}</td>' for k in order) + f'<td class="num">{inr(p)}</td></tr>'
    return f'<div class="tbl"><table><thead><tr><th scope="col">{t("model")}</th>{h}<th scope="col">{t("start_price")}</th></tr></thead><tbody>' + ''.join(row(s) for s in slugs) + '</tbody></table></div>'
def mileage_rows(t):
    """Petrol models on sale with a claimed figure, and who stated it. The X440 and RTR figures belong to one version each."""
    R = []
    for s, m in MODELS.items():
        mi = m['mileage']
        if m['fuel'] == 'electric' or not on_sale(m) or not mi: continue
        x = mi['text']['en']; by = 'by_wmtc' if re.match(r'[\d.]+ km/l \(WMTC', x) else 'by_arai' if not src_official(m, mi['source']) else 'by_maker'
        n, p = m['name'], low(m)
        if s == 'tvs-rtr': n = 'TVS Apache RTR 160 4V'; p = next(v['price'] for v in m['variants'] if v['name'] == 'Apache RTR 160 4V')
        if s == 'harley-davidson-x440': n = 'Harley-Davidson X440 T'; p = next(v['price'] for v in m['variants'] if v['name'] == 'X440 T')
        R.append({'slug': s, 'name': n, 'price': p, 'v': float(re.match(r'[\d.]+', x)[0]), 'by': by, 'city': m['city']})
    return sorted(R, key=lambda r: (-r['v'], r['price']))
def special(t, slug):
    x = LISTS[slug]; d = t.date(LATEST); al = rows_all(); kw = {}
    if 'cc' in x:
        a, z = x['cc']; rows = [r for r in al if is_bike(r) and r['cc'] and a <= r['cc'] < z]; cc = [r['cc'] for r in rows]
        kw = {'p': inr(rows[0]['price']), 'band': t.t(x['band']).format(lo=int(min(cc)), hi=int(max(cc) + .5))}
        if 'groups' in x:
            g = [[], [], []]
            for r in rows: g[0 if r['brand'] in ('royal-enfield', 'honda-bikes') else 1 if r['brand'] in ('jawa-bikes', 'yezdi-bikes') else 2].append(r)
            parts = [(t.t(n), r) for n, r in zip(x['groups'], g)]
        else: parts = [(t('h_all'), rows)]
        body = ''.join(sec(h, price_table(t, r)) for h, r in parts) + f'<section class="wrap">{note_onroad(t, rows)}</section>'
        det = list(dict.fromkeys(r['slug'] for r in rows if r['slug'] and (r['slug'] != 'tvs-rtr' or r['name'] == 'TVS Apache RTR 160 4V'))); body += sec(t('h_detail'), detail_table(t, det, ('power', 'kerb', 'seat', 'kmpl')) + grid(t, det).replace('<ul class="grid">', '<ul class="grid" style="margin-top:1rem">'))
        il = [r for _, q in parts for r in q]; n = len(rows)
    elif slug == 'bike-mileage-list':
        il = mileage_rows(t); n = len(il)
        body = '<section class="wrap"><div class="tbl"><table><thead><tr>' + ''.join(f'<th scope="col">{h}</th>' for h in (t('model'), t('spec_kmpl'), t('who'), t('start_price'))) + '</tr></thead><tbody>' + ''.join(f'<tr><th scope="row"><a href="{t.url(r["slug"])}">{e(r["name"])}</a></th><td class="num">{num(r["v"])} km/l{on_petrol(t, MODELS[r["slug"]])}</td><td>{t(r["by"])}</td><td class="num">{inr(r["price"])}<br><span class="muted small" style="font-weight:400">{e(t.city(r["city"]))}</span></td></tr>' for r in il) + f'</tbody></table></div>{note_onroad(t)}</section>'
        body += sec(t('h_nofig'), f'<p>{t.t(x["nofig"])}</p>' + links(t, [(t.url(s), m['name']) for s, m in MODELS.items() if m['fuel'] != 'electric' and on_sale(m) and not m['mileage']])) + sec(t('h_tools'), tool_tiles(t))
    else:
        q = sorted([s for s, m in MODELS.items() if on_sale(m) and m['headline']['seat_mm']], key=lambda s: (MODELS[s]['headline']['seat_mm'], MODELS[s]['headline']['kerb_kg'] or 0))
        il = [{'slug': s, 'name': MODELS[s]['name']} for s in q]; n = len(q); body = f'<section class="wrap">{detail_table(t, q, ("seat", "kerb"))}{note_onroad(t)}</section>'
    title = fit(t, x['title'], LATEST, r=n); h1 = t.t(x['h1'])
    o = f'<section class="hero wrap"><div><h1>{e(h1)}</h1><p class="lead">{e(t.t(x["text"]))}</p><p class="src" data-share>{t("checked", d=d)}</p></div></section>' + body
    o += sec(t('h_popular'), pop_links(t)) + sec(t('h_cc'), cc_links(t, slug)) + sec(t('h_budget'), links(t, bands(t)))
    ph = {'125cc-bikes': 'honda-sp-125', '150cc-160cc-bikes': 'yamaha-mt-15', '350cc-bikes': 'royal-enfield-classic-350', 'bike-mileage-list': 'hero-splendor-plus', 'bike-seat-height-list': 'jawa-perak'}[slug]
    page(t, slug, title, t.t(x['desc']).format(r=n, d=d, **kw), o, 'list', [(t.t(x['short']), t.url(slug))], [item_list(t, title, il)], {'title': h1.split(':')[0], 'support': t('checked', d=d), 'art': x['art'], 'photo': ph}, lastmod=LATEST)
def versus(t, slug):
    x = PAIRS[slug]; a, b = x['a'], x['b']; ma, mb = MODELS[a], MODELS[b]; na, nb = x['na'], x['nb']; chk = max(ma['checked'], mb['checked']); pa, pb = low(ma), low(mb)
    sp = lambda m: {y['key']: t.t(y['value']) for y in m['specs']}
    sa, sb = sp(ma), sp(mb); pt = lambda m: inr(low(m)) + (f' ({also(m)["w1"]}); {also(m)["q"]} ({also(m)["w2"]})' if also(m) else ''); R = [(t('spec_price'), pt(ma), pt(mb)), (t('spec_city'), t.city(ma['city']), t.city(mb['city']))]
    if ma['mileage'] or mb['mileage']: R.append((t('spec_range') if ma['fuel'] == 'electric' else t('spec_kmpl'),) + tuple(t.t(m['mileage']['text']) if m['mileage'] else '–' for m in (ma, mb)))
    R += [(t.t(SPEC[k]), sa[k], sb[k]) for k in sa if k in sb and k != 'range_claimed']
    ct = lambda m: f' ({e(t.city(m["city"]))})' if ma['city'] != mb['city'] else ''
    th = lambda s, n: f'<th scope="col"><a href="{t.url(s)}">{e(n)}</a></th>'
    pic2 = lambda s, n: f'<figure class="art{" photo" if s in PHOTO else ""}">{pic(s, MODELS[s]["segment"], ma["fuel"] == "electric", MODELS[s]["name"], False)}<figcaption>{e(n)}</figcaption></figure>'
    o = f'<section class="hero wrap"><div><h1>{e(t("v_h1", a=na, b=nb))}</h1><p class="lead">{e(t.t(x["lead"]))}</p><p class="src" data-share>{e(na)}: {t("from", p=inr(pa))}{ct(ma)} · {e(nb)}: {t("from", p=inr(pb))}{ct(mb)} · {t("checked", d=t.date(chk))}</p></div></section><section class="wrap"><div class="duo">{pic2(a, na)}{pic2(b, nb)}</div><p class="src">{t("photo_note") if a in PHOTO and b in PHOTO else t("art_note") if a not in PHOTO and b not in PHOTO else t("photo_note") + " " + t("duo_note")}{"".join(f" {e(n)}: {credit(t, s)}." for s, n in ((a, na), (b, nb)) if s in CREDIT)}</p></section>'
    o += sec(t('v_suits'), '<div class="grid two">' + ''.join(f'<div class="card"><h3 class="h" style="font-size:1.1rem">{e(t("v_pick", a=n))}</h3>{bullets(t, x[k], "good")}<div class="btns"><a class="btn alt" href="{t.url(s)}">{e(t("v_full", a=n))}</a></div></div>' for s, n, k in ((a, na, 'pa'), (b, nb, 'pb'))) + f'</div><p class="note">{e(t.t(x["note"]))}</p>', 'suits')
    o += sec(t('v_table'), f'<div class="tbl"><table class="cmp vs"><thead><tr><td></td>{th(a, na)}{th(b, nb)}</tr></thead><tbody>' + ''.join(f'<tr{"" if u == v else " class=diff"}><th scope="row">{l}</th><td>{e(u)}</td><td>{e(v)}</td></tr>' for l, u, v in R) + f'</tbody></table></div><p class="src">{t("v_note")}</p>', 'specs')
    vt = lambda s, n: f'<div class="tbl"><table><caption>{e(n)} · {t("exshow", c=t.city(MODELS[s]["city"]))}</caption><tbody>' + ''.join(f'<tr><th scope="row">{e(v["name"])}</th><td class="num">{inr(v["price"]) if v.get("price") else t("tbc")}{second(MODELS[s], v)}</td></tr>' for v in MODELS[s]['variants']) + '</tbody></table></div>'
    o += sec(t('v_prices'), f'<div class="grid two" style="align-items:start">{vt(a, na)}{vt(b, nb)}</div>{note_onroad(t)}', 'price')
    fq = []
    auto = not x.get('plain')   # 'plain': prices or sizes are not like for like, so no automatic answers
    if auto and pa != pb:
        lo, hi = ((na, pa), (nb, pb)) if pa < pb else ((nb, pb), (na, pa)); fq.append((t('v_q1', a=na, b=nb), t('v_a1', lo=lo[0], pl=inr(lo[1]), hi=hi[0], ph=inr(hi[1]))))
    ha, hb = ma['headline']['seat_mm'], mb['headline']['seat_mm']
    if auto and ha and hb and abs(ha - hb) > 2:
        lo, hi = ((na, ha), (nb, hb)) if ha < hb else ((nb, hb), (na, ha)); fq.append((t('v_q2', a=na, b=nb), t('v_a2', lo=lo[0], sl=num(lo[1]), hi=hi[0], sh=num(hi[1]))))
    o += faq_html(t, fq) + sec(t('h_popular'), pop_links(t, skip=slug) + f'<div class="btns"><a class="btn alt" href="{t.url("compare-bikes")}?a={a}&amp;b={b}">{t("v_more")}</a></div>')
    title = t.t(x['title']).format(a=na, b=nb)
    page(t, slug, title, t('v_desc' if ha and hb else 'v_desc0', a=na, b=nb, pa=inr(pa), pb=inr(pb), d=t.date(chk)), o, 'vs', [(t('compare'), t.url('compare-bikes')), (f'{na} vs {nb}', t.url(slug))], [item_list(t, title, [{'slug': a, 'name': ma['name']}, {'slug': b, 'name': mb['name']}]), faq_ld(fq)], {'title': f'{na} vs {nb}', 'support': f'{inr(pa)} · {inr(pb)}', 'eyebrow': t('checked', d=t.date(chk)), 'art': ma['segment'], 'ev': ma['fuel'] == 'electric', 'pair': [a, b]}, lastmod=chk)

def tool_tiles(t, skip=None):
    return '<ul class="grid">' + ''.join(f'<li><a class="card tile row" href="{t.url(s)}"><span class="ic">{I[x["icon"]]}</span><span><h3>{t.t(x["name"])}</h3><span class="muted small">{t.t(x["sub"])}</span></span></a></li>' for s, x in [*TOOLS.items(), ('compare-bikes', COMPARE)] if s != skip) + '</ul>'
UNIT = {'mo': ('months', 'महीने', 'মাস'), 'd': ('days', 'दिन', 'দিন')}
def tool(t, slug):
    x = TOOLS[slug]; n = t.t(x['name'])
    f = ''.join(f'<div class="field"><label for="f-{k}">{t.t(lb)}</label><div class="in"><input id="f-{k}" name="{k}" type="number" inputmode="decimal" min="0" step="any" value="{v:g}"><span class="u">{t.t(UNIT.get(u, u))}</span></div></div>' for k, v, u, lb in x['fields'])
    js = json.dumps({k: t(k) for k in ('year', 'years', 'month', 'months', 'never', 'now')}, ensure_ascii=False)
    o = f'<section class="hero wrap"><div><h1>{n}</h1><p class="lead">{t.t(x["lead"])}</p></div></section><section class="wrap calc"><form class="card" data-tool="{x["tool"]}">{f}</form><div class="card out" aria-live="polite"><h2 class="h" style="font-size:1.05rem">{t("result")}</h2><p class="muted" style="margin:0">{t.t(x["main"])}</p><p class="big" data-out="main">–</p><dl class="kv">' + ''.join(f'<div><dt>{t.t(lb)}</dt><dd data-out="{k}">–</dd></div>' for k, lb in x['outs']) + f'</dl></div></section><script type="application/json" id="wg-tool">{js}</script>'
    o += sec({'en': 'How it is worked out', 'hi': 'हिसाब कैसे होता है', 'bn': 'হিসাব কীভাবে হয়'}[t.l], f'<div class="card"><p>{t.t(x["how"])}</p></div>')
    fq = [(t.t(q), t.t(a)) for q, a in x['faqs']]
    o += faq_html(t, fq) + sec({'en': 'More tools', 'hi': 'और टूल', 'bn': 'আরও টুল'}[t.l], tool_tiles(t, slug) + (f'<p class="note"><a href="https://nivesguru.in{t.url(NIVES[0][1:])}" rel="noopener">{t.t(NIVES[1])}</a></p>' if x['tool'] == 'emi' else ''))
    wa = {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': n, 'url': BASE + t.url(slug), 'inLanguage': t.l, 'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Any', 'description': t.t(x['desc']), 'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'INR'}}
    if x['tool'] == 'fuel': o += f'<section class="wrap"><p class="more"><a href="{t.url("bike-mileage-list")}">{t("see_mil")}</a></p></section>'
    page(t, slug, t.t(TITLES[slug]), t.t(x['desc']), o, 'tool', [(t('tools'), t.url('bike-tools')), (n, t.url(slug))], [wa, faq_ld(fq)], {'title': n, 'support': t.t(x['sub']), 'art': 'scooter' if x['tool'] == 'ev' else 'commuter', 'ev': x['tool'] == 'ev'})
def hub(t):
    o = f'<section class="hero wrap"><div><h1>{t.t(HUB["name"])}</h1><p class="lead">{t.t(HUB["lead"])}</p></div></section>' + sec(t('h_tools'), tool_tiles(t)) + sec(t('h_budget'), links(t, bands(t))) + sec(t('h_cc'), cc_links(t))
    page(t, 'bike-tools', t.t(TITLES['bike-tools']), t.t(HUB['desc']), o, 'page', [(t('tools'), t.url('bike-tools'))], og={'title': t.t(HUB['name']), 'support': t.t(HUB['lead'])})
POPULAR = [(x['a'], x['b']) for x in PAIRS.values()] + [('ather-450x', 'ola-s1-pro')]
def compare(t):
    n = t.t(COMPARE['name']); S_ = sorted(MODELS, key=lambda s: MODELS[s]['name'])
    def v(m):
        H = m['headline']; u = lambda k, x: f'{num(H[k])} {x}' if H[k] else ''
        return {'price': inr(low(m)) if low(m) else t('tbc') if on_sale(m) else t('not_on_sale'), 'city': t.city(m['city']) if low(m) else '', 'cc': u('cc', 'cc'), 'kwh': u('battery_kwh', 'kWh'), 'power': u('power_ps', 'PS'), 'torque': u('torque_nm', 'Nm'), 'kmpl': u('mileage_kmpl', 'km/l' + on_petrol(t, m)), 'range': u('range_km', 'km'), 'tank': u('tank_l', 'L'), 'weight': u('kerb_kg', 'kg'), 'seat': u('seat_mm', 'mm'), 'checked': t.date(m['checked'])}
    R = [('price', t('spec_price')), ('city', t('spec_city')), ('cc', t('spec_cc')), ('kwh', t('spec_kwh')), ('power', t.t(SPEC['power'])), ('torque', t.t(SPEC['torque'])), ('kmpl', t('spec_kmpl')), ('range', t('spec_range')), ('tank', t('spec_tank')), ('weight', t('spec_weight')), ('seat', t('spec_seat')), ('checked', t('spec_checked'))]
    data = {'rows': R, 'models': {s: {'name': MODELS[s].get('headline_for') or MODELS[s]['short'], 'url': t.url(s), 'v': v(MODELS[s])} for s in S_}}
    a, b = [x for x in POPULAR if x[0] in MODELS and x[1] in MODELS][0] if any(x[0] in MODELS and x[1] in MODELS for x in POPULAR) else (S_[0], S_[1])
    opt = lambda cur: ''.join(f'<option value="{s}"{" selected" if s == cur else ""}>{e(MODELS[s]["name"])}</option>' for s in S_)
    va, vb = v(MODELS[a]), v(MODELS[b])
    static = ''.join(f'<tr><th scope="row">{l}</th><td>{va[k] or "–"}</td><td>{vb[k] or "–"}</td></tr>' for k, l in R if va[k] or vb[k])
    o = f'<section class="hero wrap"><div><h1>{n}</h1><p class="lead">{t.t(COMPARE["lead"])}</p></div></section><section class="wrap"><form class="pick" data-tool="compare"><div class="field" style="margin:0"><label for="a">{t("bike_a")}</label><select id="a" name="a">{opt(a)}</select></div><div class="field" style="margin:0"><label for="b">{t("bike_b")}</label><select id="b" name="b">{opt(b)}</select></div></form><div class="tbl"><table class="cmp"><thead><tr><td></td><th scope="col" data-h="a"><a href="{t.url(a)}">{e(MODELS[a]["short"])}</a></th><th scope="col" data-h="b"><a href="{t.url(b)}">{e(MODELS[b]["short"])}</a></th></tr></thead><tbody aria-live="polite">{static}</tbody></table></div><p class="note">{t("onroad_note")}</p></section><script type="application/json" id="wg-tool">{json.dumps(data, ensure_ascii=False, separators=(",", ":"))}</script>'
    o += sec(t('h_popular'), pop_links(t, n=None)) + sec(t('h_tools'), tool_tiles(t, 'compare-bikes'))
    page(t, 'compare-bikes', t.t(TITLES['compare-bikes']), t.t(COMPARE['desc']), o, 'compare', [(t('compare'), t.url('compare-bikes'))], og={'title': n, 'support': t.t(COMPARE['sub']), 'pair': ['yamaha-r-15', 'yamaha-mt-15']}, lastmod=LATEST)
def pop_links(t, ev=False, skip=None, n=10, seg=None):
    """Comparison links. On a comparison page the ones that share a model come first; n caps the list."""
    q = [(a, b) for a, b in POPULAR if a in MODELS and b in MODELS and (not ev or MODELS[a]['fuel'] == 'electric') and (not seg or (MODELS[a]['segment'] == seg and MODELS[a]['fuel'] != 'electric')) and (not skip or VS.get(frozenset((a, b))) != skip)]
    if skip:
        x = PAIRS[skip]; me = {x['a'], x['b']}; kind = lambda s: (MODELS[s]['segment'] == 'scooter', MODELS[s]['fuel'] == 'electric')
        q.sort(key=lambda p: (not me & set(p), kind(p[0]) != kind(x['a'])))
    return links(t, [(cmp_url(t, a, b), t('vs', a=MODELS[a]['short'], b=MODELS[b]['short'])) for a, b in q[:n]])
def brand_grid(t, only=None):
    """Logos where the old site had one, the plain name where it did not."""
    def one(b): return f'<li><a href="{t.url(b)}">{img("logo-" + b, "") + "<span>" + e(BRANDS[b]["name"]) + "</span>" if "logo-" + b in PHOTO else "<b>" + e(BRANDS[b]["name"]) + "</b>"}</a></li>'
    return '<ul class="brands">' + ''.join(map(one, BR if only is None else only)) + '</ul>'
def cat_tiles(t, skip=None):
    c = [(k, x['icon'], t.t(x['name']), t.t(x['sub'])) for k, x in CATS.items()]; c.insert(3, ('electric-scooters', 'ev', t('up_es'), t.t(CATS['scooters']['sub'])))
    return '<ul class="grid three">' + ''.join(f'<li><a class="card tile row" href="{t.url(k)}"><span class="ic">{I[i]}</span><span><h3>{n}</h3><span class="muted small">{u}</span></span></a></li>' for k, i, n, u in c if k != skip) + '</ul>'
def window(t, w):
    """A launch window exactly as the source gives it: one month, a run of months, or a whole year."""
    if not w: return t('up_none')
    (y1, m1), (y2, m2) = [map(int, w[k].split('-')) for k in ('from', 'to')]; M = MONTHS[t.l]
    if (y1, m1) == (y2, m2): return f'{M[m1 - 1]} {y1}'
    if y1 == y2 and (m1, m2) == (1, 12): return t.t((f'During {y1}', f'{y1} में', f'{y1} সালে'))
    a, b = f'{M[m1 - 1]}' + (f' {y1}' if y1 != y2 else ''), f'{M[m2 - 1]} {y2}'
    return t.t((f'{a} to {b}', f'{a} से {b}', f'{a} থেকে {b}'))
def up_sort(q): return sorted(q, key=lambda r: ((r['when'] or {'from': '9999'})['from'], (r['when'] or {'to': '9999'})['to'], r['name']))
def up_cards(t, items, h='h3'):
    """One card per model that is not on sale yet: when, price if a source gives one, and who says so."""
    def one(r):
        k = (t('electric') + ' · ' if r['fuel'] == 'electric' else '') + t('seg_' + r['segment']) + (f' · {num(r["cc"])} cc' if r['cc'] else '')
        pr = inr(r['price']) + (f' – {inr(r["price_to"])}' if r.get('price_to') else '') if r['price'] else ''
        so = ''.join(f'<li><a href="{e(src(UP, i)["url"])}" rel="noopener nofollow">{e(src(UP, i)["title"])}</a></li>' for i in r['sources'])
        return f'<li class="card upc"><{h}>{e(r["name"])}</{h}><p class="muted small">{k}</p><dl><div><dt>{t("up_when")}</dt><dd>{window(t, r["when"])}</dd></div>' + (f'<div><dt>{t("up_said" if r["price_basis"] == "maker" else "up_price")}</dt><dd>{pr}</dd></div>' if pr else '') + f'</dl><p>{e(t.t(r["note"]))}</p><p class="who"><span class="tag{" ok" if r["basis"] == "maker" else ""}">{t("up_maker" if r["basis"] == "maker" else "up_press")}</span></p><ul class="small srcs" aria-label="{t("sources")}">{so}</ul></li>'
    return '<ul class="ups">' + ''.join(map(one, up_sort(items))) + '</ul>'
def is_ev_bike(r): return r['ev'] and r['seg'] != 'scooter'
def is_ev_scooter(r): return r['ev'] and r['seg'] == 'scooter'
def more_btn(t, slug, n): return f'<p class="more"><a href="{t.url(slug)}">{t("see_all", n=n)}</a></p>'
def category(t, slug):
    """The five category pages. Each row comes from rows_all(), so a price is never typed here."""
    x = CATS[slug]; al = rows_all(); day = UP['checked'] if slug == 'upcoming-bikes' else LATEST; d = t.date(day); nm = t.t(x['name']); kw = {}; il = []; note = lambda q: f'<section class="wrap">{note_onroad(t, q)}</section>'
    if slug == 'bikes-by-type':
        rows = [r for r in al if is_bike(r)]; g = [(k, [r for r in rows if r['seg'] == k]) for k in TYPE_NOTE]; g = [(k, v) for k, v in g if v]; n = len(rows); il = [r for _, v in g for r in v]
        body = f'<section class="wrap">{links(t, [(f"#{k}", t("seg_" + k) + f" ({len(v)})") for k, v in g])}</section>' + ''.join(sec(f'{t("seg_" + k)} <span class="muted">({len(v)})</span>', price_table(t, v, True), k, t.t(TYPE_NOTE[k])) for k, v in g) + note(rows) + sec(t('h_cc'), cc_links(t))
        og = ('naked', False, 'yamaha-mt-15')
    elif slug == 'scooters':
        il = [r for r in al if r['seg'] == 'scooter' and not r['ev']]; n = len(il); og = ('scooter', False, None)
        body = f'<section class="wrap">{price_table(t, il, True)}{note_onroad(t, il)}</section>' + sec(t('h_models'), grid(t, [s for s in MODELS if MODELS[s]['segment'] == 'scooter' and MODELS[s]['fuel'] != 'electric'])) + sec(t('h_popular'), pop_links(t, seg='scooter'))
    elif slug == 'electric-bikes':
        il = [r for r in al if is_ev_bike(r)]; n = len(il); og = ('naked', True, None)
        body = f'<section class="wrap">{price_table(t, il)}{note_onroad(t, il)}</section>' + up_sec(t, lambda r: r['fuel'] == 'electric' and r['segment'] != 'scooter')
    elif slug == 'ev':
        sc, bk = [r for r in al if is_ev_scooter(r)], [r for r in al if is_ev_bike(r)]; n = len(sc) + len(bk); kw = {'s': len(sc), 'k': len(bk), 'b': len({r['brand'] for r in sc + bk})}; og = ('scooter', True, 'ather-rizta')
        body = sec(t('h_ev_sc'), price_table(t, sc[:8]) + (more_btn(t, 'electric-scooters', len(sc)) if len(sc) > 8 else '')) + sec(t('h_ev_bk'), price_table(t, bk[:8]) + (more_btn(t, 'electric-bikes', len(bk)) if len(bk) > 8 else '')) + note(sc[:8] + bk[:8])
        body += sec(t('h_ev_brands'), brand_grid(t, [b for b in BR if b in EVB])) + sec(t('h_ev_also'), brand_grid(t, EVA))
        body += sec(t('h_models'), grid(t, [s for s in MODELS if MODELS[s]['fuel'] == 'electric'])) + up_sec(t, lambda r: r['fuel'] == 'electric') + sec(t('h_tools'), tool_tiles(t))
    else:
        it = UP['items']; n = len(it); og = ('adventure', False, None)
        g = [(k, [r for r in it if (r['fuel'] == 'electric') == ev and (r['segment'] == 'scooter') == sct]) for k, ev, sct in (('up_pb', 0, 0), ('up_ps', 0, 1), ('up_es', 1, 1), ('up_eb', 1, 0))]; g = [(k, v) for k, v in g if v]
        body = f'<section class="wrap">{links(t, [(f"#{k}", f"{t(k)} ({len(v)})") for k, v in g])}<p class="note">{t("up_note")}</p></section>' + ''.join(sec(f'{t(k)} <span class="muted">({len(v)})</span>', up_cards(t, v), k) for k, v in g)
        bs = [b for b in BR if b in {BY_NAME.get(r['brand'].lower()) for r in it}]; body += sec(t('h_up_brand'), links(t, [(t.url(b), BRANDS[b]['name']) for b in bs]))
    kw.update(r=n, d=d); title = fit(t, x['title'], day, **{k: v for k, v in kw.items() if k != 'd'}); h1 = t.t(x['h1'])
    o = f'<section class="hero wrap"><div><h1>{e(h1)}</h1><p class="lead">{e(bn_gen(t.t(x["lead"]).format(**kw)))}</p><p class="src" data-share>{t("checked", d=d)}</p></div></section>' + body + sec(t('h_cats'), cat_tiles(t, slug)) + ('' if slug == 'upcoming-bikes' else sec(t('h_budget'), links(t, bands(t))))
    cr = ([(t.t(CATS['ev']['name']), t.url('ev'))] if slug == 'electric-bikes' else []) + [(nm, t.url(slug))]
    page(t, slug, title, bn_gen(t.t(x['desc']).format(**kw)), o, 'list', cr, [item_list(t, title, il)], {'title': h1.split(':')[0], 'support': t('checked', d=d), 'art': og[0], 'ev': og[1], **({'photo': og[2]} if og[2] else {})}, lastmod=day)
def up_sec(t, f, h='h_ev_up', n=6):
    q = up_sort([r for r in UP['items'] if f(r)])
    return sec(t(h), up_cards(t, q[:n]) + more_btn(t, 'upcoming-bikes', len(UP['items']))) if q else ''
def home(t):
    feat = [s for s in 'royal-enfield-classic-350 yamaha-r-15 tvs-raider-125 hero-splendor-plus honda-activa-110 yamaha-mt-15 tvs-iqube suzuki-access-125'.split() if s in MODELS]
    o = f'<section class="hero two wrap" style="padding-top:2rem"><div><h1>{t.t(HOME["h1"])}</h1><p class="lead">{t.t(HOME["lead"])}</p><button type="button" class="hsearch" data-search>{I["search"]}<span>{t("search_ph")}</span></button></div><div class="deco"><div class="art photo">{img("sports-bike", "", False)}</div></div></section><section class="wrap"><p class="slogan" style="margin:0"><b lang="en">{NAME}</b>{t("slogan")}</p></section>'
    o += sec(t('h_cats'), cat_tiles(t))
    o += sec(t('h_latest'), grid(t, feat), sub=t('checked', d=t.date(LATEST)))
    o += sec(t('h_budget'), links(t, bands(t))) + sec(t('h_cc'), cc_links(t)) + sec(t('h_brands'), f'<h3 class="bh">{t("b_petrol")}</h3>' + brand_grid(t, [b for b in BR if b not in EVB]) + f'<h3 class="bh">{t("b_ev")}</h3>' + brand_grid(t, [b for b in BR if b in EVB]), 'brands') + sec(t('h_tools'), tool_tiles(t)) + sec(t('h_popular'), pop_links(t))
    o += sec(t('h_network'), '<ul class="grid">' + ''.join(f'<li><a class="card tile row" href="{t.t(u)}" rel="noopener"><span class="ic">{I[i]}</span><span><h3>{t.t(n)}</h3><span class="muted small">{t.t(w)}</span></span></a></li>' for u, i, n, w in NETWORK) + '</ul>')
    ttl = fit(t, TITLES[''], LATEST)
    org = {'@context': 'https://schema.org', '@type': 'Organization', '@id': BASE + '/#org', 'name': NAME, 'url': BASE + '/', 'logo': {'@type': 'ImageObject', 'url': BASE + '/icon-512.png', 'width': 512, 'height': 512}, 'parentOrganization': {'@type': 'Organization', 'name': 'Team Anupam Mondal', 'url': 'https://anupammondal.in'}}
    ws = {'@context': 'https://schema.org', '@type': 'WebSite', '@id': BASE + '/#website', 'name': NAME, 'url': BASE + '/', 'inLanguage': list(LANGS), 'publisher': {'@id': BASE + '/#org'}}
    og = {'title': t.t(HOME['h1']), 'support': ttl, 'art': 'roadster', 'photo': 'sports-bike'}
    page(t, '', ttl, t.t(HOME['desc']), o, 'home', extra_ld=[org, ws], og=og, lastmod=LATEST)
def prose(t, parts):
    o = ''
    lk = lambda s: re.sub(r'https://[^\s<]+[^\s<.]', lambda m: f'<a href="{m[0]}" rel="noopener">{m[0]}</a>', e(s))
    for k, v in parts:
        v = t.t(v) if k != 'btn' else v
        o += {'p': lambda: f'<p>{lk(v)}</p>', 'h2': lambda: f'<h2>{e(v)}</h2>', 'ul': lambda: '<ul>' + ''.join(f'<li>{lk(x)}</li>' for x in v) + '</ul>', 'btn': lambda: f'<p><a class="btn" href="{v[0]}" rel="noopener">{t.t(v[1])}</a></p>'}[k]()
    return o
def info(t, s):
    x = INFO[s]; h1 = t.t(x['h1'])
    page(t, s, h1, t.t(x['desc']), f'<section class="hero wrap"><h1>{h1}</h1></section><section class="wrap"><div class="prose">{prose(t, x["body"])}</div></section>', 'page', [(t('about') if s == 'about-us' else t('contact'), t.url(s))], og={'support': t.t(x['desc'])}, share=s != 'contact-us')
def faqp(t):
    fq = [(t.t(q), t.t(a)) for q, a in FAQ['faqs']]
    page(t, 'faq-page', t.t(TITLES['faq-page']), t.t(FAQ['desc']), f'<section class="hero wrap"><h1>{t.t(FAQ["h1"])}</h1></section>' + faq_html(t, fq).replace('class="sec wrap"', 'class="wrap"') .replace('<h2>', '<h2 class="sr">'), 'page', [(t('faq'), t.url('faq-page'))], [faq_ld(fq)], og={'title': t.t(FAQ['h1']), 'support': t.t(FAQ['desc'])})
def legalp(s):
    t = L('en'); n, desc, parts = legal(SITE['ads'])[s]
    page(t, s, n, desc, f'<section class="hero wrap"><div><h1>{n}</h1><p class="src">Last updated {t.date(SITE["updated"])}</p></div></section><section class="wrap"><div class="prose">{prose(t, parts)}</div></section>', 'page', [(n, t.url(s))], langs=('en',), og={'support': desc}, share=False)
def creditsp(t):
    nm = lambda k: MODELS[k]['name'] if k in MODELS else BRANDS[k]['name']
    rows = ''.join(f'<li><a href="{t.url(k)}">{e(nm(k))}</a>: {e(c["title"])}. {t("photo_by")} {credit(t, k)}</li>' for k, c in sorted(CREDIT.items(), key=lambda x: nm(x[0])))
    page(t, 'photo-credits', t('credits_h1'), t('credits_desc'), f'<section class="hero wrap"><div><h1>{t("credits_h1")}</h1><p class="lead">{t("credits_lead")}</p></div></section><section class="wrap"><ul class="list credits">{rows}</ul></section>', 'page', [(t('credits'), t.url('photo-credits'))], og={'support': t('credits_desc')}, share=False)
def sitemapp(t):
    g = lambda h, it: f'<section class="sec wrap"><h2>{h}</h2><div class="card"><ul class="list" style="columns:16rem">' + ''.join(f'<li><a href="{t.url(s)}" style="display:inline-flex;align-items:center;min-height:44px">{e(n)}</a></li>' for s, n in it) + '</ul></div></section>'
    o = f'<section class="hero wrap"><h1>{t("sitemap")}</h1></section>' + g(t('brands'), [(b, BRANDS[b]['name']) for b in BR]) + g(t('cats'), [(s, t.t(x['name'])) for s, x in CATS.items()] + [('electric-scooters', t('ev_h1'))]) + g(t('model'), [(s, MODELS[s]['name']) for s in sorted(MODELS, key=lambda s: MODELS[s]['name'])]) + g(t('tools'), [(s, t.t(x['name'])) for s, x in TOOLS.items()] + [('compare-bikes', t.t(COMPARE['name']))] + [(s, t('l_h1', **l_kw(t, v))) for s, v in BANDS] + [(s, t.t(x['short'])) for s, x in LISTS.items()]) + g(t('h_popular'), [(s, f"{x['na']} vs {x['nb']}") for s, x in PAIRS.items()]) + g(t('f_legal'), [('about-us', t('about')), ('contact-us', t('contact')), ('faq-page', t('faq'))] + ([('photo-credits', t('credits'))] if CREDIT else []))
    page(t, 'sitemap', t.t(TITLES['sitemap']), t.t(SITEMAP_DESC), o, 'page', [(t('sitemap'), t.url('sitemap'))], og={'title': t('sitemap'), 'support': t.t(SITEMAP_DESC)}, share=False)
def small(slug, h1, p):
    t = L('en'); tri = ''.join(f'<p lang="{l}">{S[p][i] if p in S else OFF[i]}</p>' for i, l in enumerate(LANGS) if l != 'en')
    page(t, slug, S[h1][0] if h1 in S else 'You are offline', 'Wheelguru', f'<section class="hero wrap"><div><h1>{S[h1][0] if h1 in S else "You are offline"}</h1><p class="lead">{S[p][0] if p in S else OFF[0]}</p><div class="muted" style="margin-top:1rem">{tri}</div><div class="btns"><a class="btn" href="/">{t("go_home")}</a><a class="btn alt" href="/hi" lang="hi">{LANG_NAME["hi"]}</a><a class="btn alt" href="/bn" lang="bn">{LANG_NAME["bn"]}</a></div></div></section>', index=False, share=False, langs=('en',))
OFF = ('Pages you opened before still work. Connect to the internet and try again for the rest.', 'पहले खोले गए पेज अब भी चलेंगे। बाकी के लिए इंटरनेट जोड़कर फिर कोशिश करें।', 'আগে খোলা পাতাগুলো এখনও চলবে। বাকিগুলোর জন্য ইন্টারনেট চালু করে আবার চেষ্টা করুন।')

# ---------- write ----------
def norm(s): return ''.join(c for c in s.lower() if unicodedata.category(c)[0] in 'LMN')   # same rule as norm() in site.js
def search_index(t):
    it = []
    for s, m in MODELS.items(): it.append({'t': m['name'], 's': price_text(m, t), 'u': t.url(s), 'k': norm(' '.join([m['name'], s, tname(s), BRANDS[m['brand']]['name'], BRAND_NATIVE.get(m['brand'], ''), *NAMES['models'][s].values(), *NAMES['search'].get(s, []), t('seg_' + m['segment']), t('electric') if m['fuel'] == 'electric' else t('cng') if m.get('cng') else '']))})
    for b in BR: it.append({'t': BRANDS[b]['name'], 's': t('brands'), 'u': t.url(b), 'k': norm(BRANDS[b]['name'] + b + BRAND_NATIVE.get(b, '') + ''.join(NAMES['brands'][b].values()) + ''.join(NAMES['search'].get(b, [])))})
    for s, x in [*TOOLS.items(), ('compare-bikes', COMPARE)]: it.append({'t': t.t(x['name']), 's': t('tools'), 'u': t.url(s), 'k': norm(t.t(x['name']) + x['name'][0])})
    for s, x in CATS.items(): it.append({'t': t.t(x['name']), 's': t.t(x['sub']), 'u': t.url(s), 'k': norm(''.join(x['name']) + s + t.t(x['h1']))})
    for r in up_sort(UP['items']): it.append({'t': r['name'], 's': t('up_nav') + ' · ' + window(t, r['when']), 'u': t.url('upcoming-bikes'), 'k': norm(r['name'] + r['brand'] + 'upcoming' + t('up_nav'))})
    it.append({'t': t('ev_h1'), 's': t('ev_nav'), 'u': t.url('electric-scooters'), 'k': norm(t('ev_h1') + 'ev electric scooter')})
    for s, v in BANDS: it.append({'t': t('l_h1', **l_kw(t, v)), 's': '', 'u': t.url(s), 'k': norm(t('l_h1', **l_kw(t, v)) + s + str(v))})
    for s, x in LISTS.items(): it.append({'t': t.t(x['short']), 's': '', 'u': t.url(s), 'k': norm(t.t(x['short']) + x['short'][0] + s)})
    for s, x in PAIRS.items(): it.append({'t': f"{x['na']} vs {x['nb']}", 's': t('compare'), 'u': t.url(s), 'k': norm(x['na'] + x['nb'] + s + ''.join(NAMES['models'][x['a']].values()) + ''.join(NAMES['models'][x['b']].values()))})
    return json.dumps(it, ensure_ascii=False, separators=(',', ':'))

SHORTCUTS = [('Compare bikes and scooters', 'Compare', '/compare-bikes', 'cmp'), ('Bike loan EMI calculator', 'EMI', '/bike-loan-emi-calculator', 'emi'), ('Bike fuel cost calculator', 'Fuel cost', '/fuel-cost-calculator', 'fuel'), ('Electric bikes and scooters', 'Electric', '/ev', 'ev')]
SHOTS = [('phone-home', '1080x1920', 'narrow', 'Bike and scooter prices with the date checked'), ('phone-model', '1080x1920', 'narrow', 'Price, variants and figures for each model'), ('wide-compare', '1920x1080', 'wide', 'Two models side by side')]
def main():
    keep = {p.name: p.read_bytes() for p in (OUT / 'og').glob('*.jpg')} if (OUT / 'og').exists() else {}
    icons = {p.name: p.read_bytes() for p in OUT.glob('*') if p.suffix in ('.png', '.ico')} if OUT.exists() else {}
    more = {p.name: p.read_bytes() for p in (OUT / 'icons').glob('*')} if (OUT / 'icons').exists() else {}
    shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(); (OUT / 'icons').mkdir()
    for n, b in more.items(): (OUT / 'icons' / n).write_bytes(b)   # drawn by render.py and tools/og/shots.cjs
    assets()
    for l in LANGS:
        t = L(l); home(t)
        for s in MODELS: model(t, s)
        for b in BR: brand(t, b)
        for s, v in BANDS: listing(t, s, v)
        listing(t, 'electric-scooters', None)
        for s in CATS: category(t, s)
        for s in LISTS: special(t, s)
        for s in PAIRS: versus(t, s)
        for s in TOOLS: tool(t, s)
        hub(t); compare(t); info(t, 'about-us'); info(t, 'contact-us'); faqp(t); sitemapp(t)
        if CREDIT: creditsp(t)
    for s in ('privacy-policy', 'terms-and-conditions'): legalp(s)
    small('404', 'nf_h1', 'nf_p'); small('offline', '-', '-')
    si = {}
    for l in LANGS:
        x = search_index(L(l)); si[l] = f'/assets/search-{l}.{h8(x)}.json'; (OUT / si[l][1:]).write_text(x, encoding='utf-8')
    for p in PAGES:
        d = p['html'].replace('{SEARCH_' + p['lang'] + '}', si[p['lang']])
        f = OUT / ((('' if p['lang'] == 'en' else p['lang'] + '/') + (p['slug'] or 'index')) + '.html'); f.parent.mkdir(exist_ok=True); f.write_text(d, encoding='utf-8')
    url = lambda p: BASE + L(p['lang']).url(p['slug'])
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
    for p in PAGES:
        if not p['index']: continue
        a = ''.join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{BASE + L(x).url(p["slug"])}"/>' for x in p['langs']) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE + L("en").url(p["slug"])}"/>' if len(p['langs']) > 1 else ''
        im = ''.join(f'<image:image><image:loc>{BASE}{A[f"/assets/img/{x}.webp"]}</image:loc></image:image>' for x in p['photos'])
        sm += f'<url><loc>{url(p)}</loc><lastmod>{p["lastmod"]}</lastmod>{a}{im}</url>\n'
    (OUT / 'sitemap.xml').write_text(sm + '</urlset>\n', encoding='utf-8')
    (OUT / 'robots.txt').write_text('User-agent: *\n' + ('Allow: /\n' if SITE['indexable'] else 'Disallow: /\n') + f'\nSitemap: {BASE}/sitemap.xml\n')
    (OUT / 'favicon.svg').write_text(mark().replace(' aria-hidden="true"', ''))
    (OUT / 'site.webmanifest').write_text(json.dumps({'id': '/', 'name': 'Wheelguru: bike prices and specs', 'short_name': NAME, 'description': HOME['desc'][0], 'start_url': '/?utm_source=pwa', 'scope': '/', 'display': 'standalone', 'lang': 'en', 'dir': 'ltr', 'categories': ['shopping', 'auto', 'finance'], 'background_color': '#ffffff', 'theme_color': '#dc3545',
        'screenshots': [{'src': f'/icons/{n}.jpg', 'sizes': z, 'type': 'image/jpeg', 'form_factor': ff, 'label': lb} for n, z, ff, lb in SHOTS if (OUT / f'icons/{n}.jpg').exists()], 'icons': [{'src': f'/icon-{z}.png', 'sizes': f'{z}x{z}', 'type': 'image/png', 'purpose': 'any'} for z in (192, 512)] + [{'src': '/icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}], 'shortcuts': [{'name': n, 'short_name': sn, 'url': u + '?utm_source=pwa', 'icons': [{'src': f'/icons/{i}.png', 'sizes': '96x96', 'type': 'image/png'}]} for n, sn, u, i in SHORTCUTS]}, ensure_ascii=False, indent=1))
    core = ['/', '/hi', '/bn', '/offline', *[v for k, v in A.items() if '/img/' not in k], *si.values(), '/favicon.svg']
    sw = (ROOT / 'tools/gen/sw.js').read_text().replace('__CORE__', json.dumps(core)).replace('__VERSION__', 'wg-' + h8(json.dumps(core) + ''.join(p['html'] for p in PAGES if p['slug'] in ('', 'offline')) + (ROOT / 'tools/gen/sw.js').read_text()))
    (OUT / 'serviceWorker.js').write_text(sw)
    for p in (ROOT / 'verification').iterdir(): (OUT / p.name).write_bytes(p.read_bytes())
    (OUT / 'og').mkdir(exist_ok=True)
    names = {o['name'] + '.jpg' for o in OG}
    for n, b in keep.items():
        if n in names: (OUT / 'og' / n).write_bytes(b)
    for n, b in icons.items(): (OUT / n).write_bytes(b)
    (ROOT / 'tools/og/jobs.json').write_text(json.dumps([{**o, 'hash': h8(json.dumps(o['spec'], sort_keys=True))} for o in OG], ensure_ascii=False, indent=0), encoding='utf-8')
    red = [x.split() for x in (ROOT / 'docs/url-map.txt').read_text().splitlines() if x and x[0] != '#' and x.split()[1][0] == '/']
    for u in [x.split()[0] for x in (ROOT / 'docs/url-map.txt').read_text().splitlines() if x and x.endswith(' page')]:
        if not (OUT / ((u[1:] or 'index') + '.html')).exists() and '--draft' not in sys.argv: raise SystemExit(f'old address has no page: {u}')
    (ROOT / 'vercel.json').write_text(json.dumps({'$schema': 'https://openapi.vercel.sh/vercel.json', 'framework': None, 'buildCommand': None, 'installCommand': None, 'outputDirectory': 'public', 'cleanUrls': True, 'trailingSlash': False,
        'redirects': [{'source': a, 'destination': b, 'permanent': True} for a, b in red],
        'headers': [{'source': '/(.*)', 'headers': [{'key': 'X-Content-Type-Options', 'value': 'nosniff'}, {'key': 'Referrer-Policy', 'value': 'strict-origin-when-cross-origin'}, {'key': 'X-Frame-Options', 'value': 'SAMEORIGIN'}, {'key': 'Permissions-Policy', 'value': 'camera=(), microphone=(), geolocation=()'}, {'key': 'Content-Security-Policy', 'value': "frame-ancestors 'self'; base-uri 'self'; object-src 'none'"}]},
                    *[{'source': x, 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=86400, stale-while-revalidate=604800'}]} for x in ('/og/(.*)', '/icons/(.*)', '/(icon-.*|favicon.*|apple-touch-icon)\\.(png|ico|svg)')],
                    {'source': '/assets/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=31536000, immutable'}]},
                    {'source': '/serviceWorker.js', 'headers': [{'key': 'Cache-Control', 'value': 'no-cache'}]}]}, indent=2) + '\n')
    bad = [f'{p}: {h}' for p in OUT.rglob('*') if p.suffix in ('.html', '.xml', '.txt', '.js', '.json', '.webmanifest') and p.name not in {q.name for q in (ROOT / 'verification').iterdir()} for h in SITE['other_own_hosts'] if re.search(r'(?<![\w.])' + re.escape(h), p.read_text(encoding='utf-8'))]
    if bad: raise SystemExit('other own host in output:\n' + '\n'.join(bad))
    print(f'{len(PAGES)} pages, {len(OG)} share images')
if __name__ == '__main__': main()
