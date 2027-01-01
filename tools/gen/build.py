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
from art import art, mark, I

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'public'
SITE = json.loads((ROOT / 'site.json').read_text())
BASE, NAME = SITE['site_url'].rstrip('/'), SITE['name']
e = lambda s: html.escape(str(s), quote=True)
h8 = lambda b: hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()[:10]
FULL = set(LANGS)

# ---------- data ----------
def load(kind): return {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT / 'data' / kind).glob('*.json'))}
MODELS, BRANDS = load('models'), load('brands')
ORDER = 'yamaha-bikes royal-enfield tvs-bikes bajaj-auto hero-bikes honda-bikes suzuki-bikes ktm-bikes jawa-bikes yezdi-bikes bmw-bikes ather-scooter ola-scooter'.split()
BR = [b for b in ORDER if b in BRANDS]
EVB = {'ather-scooter', 'ola-scooter'}

class L:
    """Text in one language. Missing translations stop the build unless --draft is given."""
    def __init__(s, lang): s.l, s.i = lang, LANGS.index(lang)
    def __call__(s, key, **kw): return s.t(S[key]).format(**kw)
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
def pic(k, seg, ev, alt, lazy=True): return img(k, alt, lazy) if k in PHOTO else art(seg, ev)
def figure(t, k, seg, ev, alt): return f'<div class="deco"><figure class="art{" photo" if k in PHOTO else ""}">{pic(k, seg, ev, alt, False)}<figcaption>{t("photo_note") if k in PHOTO else t("art_note")}</figcaption></figure></div>'

# ---------- assets ----------
def assets():
    for p in (ROOT / 'static').rglob('*'):
        if p.is_dir(): continue
        r = p.relative_to(ROOT / 'static'); b = p.read_bytes()
        if r.parts[:2] in (('assets', 'css'), ('assets', 'js'), ('assets', 'img')):
            r2 = r.with_name(f'{p.stem}.{h8(b)}{p.suffix}'); A['/' + str(r)] = '/' + str(r2); r = r2
        d = OUT / r; d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes(b)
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
    bl = ''.join(f'<a href="{t.url(b)}">{e(BRANDS[b]["name"])}</a>' for b in BR)
    tl = ''.join(f'<a href="{t.url(s)}">{t.t(x["name"])}</a>' for s, x in TOOLS.items())
    return bl, tl

def page(t, slug, title, desc, body, kind='page', crumbs=(), extra_ld=(), og=None, langs=LANGS, index=True, lastmod=None, share=True):
    lang = t.l; canon = BASE + ('' if t.url(slug) == '/' else t.url(slug)) + ('/' if t.url(slug) == '/' else '')
    alt = {l: BASE + L(l).url(slug) for l in langs}
    full = title if NAME in title else f'{title} | {NAME}'
    og = og or {}
    spec = {'title': og.get('title', title), 'support': og.get('support', desc.split('. ')[0]), 'eyebrow': og.get('eyebrow', ''), 'art': og.get('art', 'roadster'), 'ev': og.get('ev', False), 'lang': lang, 'url': BASE.split('//')[1], **({'photo': og['photo']} if og.get('photo') in PHOTO else {})}
    oname = f'{lang}-{slug or "home"}'
    if index: OG.append({'name': oname, 'spec': spec})
    ogurl = f'{BASE}/og/{oname if index else lang + "-home"}.jpg' + (f'?v={h8(json.dumps(spec, sort_keys=True))}' if index else '')
    bl, tl = nav(t, slug)
    bc = ''
    if crumbs:
        tr = [(t('home'), t.url(''))] + list(crumbs)
        bc = f'<nav class="crumbs wrap" aria-label="{t("breadcrumb")}"><ol>' + ''.join(f'<li><a href="{u}">{e(n)}</a></li>' if i < len(tr) - 1 else f'<li><span aria-current="page">{e(n)}</span></li>' for i, (n, u) in enumerate(tr)) + '</ol></nav>'
        extra_ld = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': BASE + u} for i, (n, u) in enumerate(tr)]}] + list(extra_ld)
    langm = ''.join(f'<a href="{L(l).url(slug if l in langs else "")}" lang="{l}" hreflang="{l}"{" aria-current=true" if l == lang else ""}>{LANG_NAME[l]}</a>' for l in LANGS)
    i18n = json.dumps({k: t(k) for k in ('none', 'offline', 'copied', 'copy')}, ensure_ascii=False)
    sh = lambda: ('<div class="share"><button type="button" class="wa" data-ch="wa">' + I['wa'] + '<span>WhatsApp</span></button>' + f'<button type="button" data-ch="native" hidden aria-label="{t("more")}">{I["share"]}</button>'
        + ''.join(f'<button type="button" data-ch="{k}" aria-label="{n}">{I[i]}</button>' for k, n, i in (('tg', 'Telegram', 'tg'), ('fb', 'Facebook', 'fb'), ('x', 'X', 'xx'), ('li', 'LinkedIn', 'li'), ('mail', t('email'), 'mail'), ('copy', t('copy'), 'copy'))) + '</div>')
    sblock = f'<section class="sec wrap share-block"><div class="card scard"><div><h2 class="h" style="font-size:1.15rem;margin-bottom:.2rem">{t("share_t")}</h2><p class="muted">{t("share_s")}</p></div>{sh()}</div></section>' if share else ''
    sui = (f'<button type="button" class="fab">{I["share"]}<span>{t("share")}</span></button><dialog id="sheet" aria-labelledby="sht"><div class="sheet"><div class="top"><h2 id="sht" style="font-size:1.1rem">{t("share")}</h2><button type="button" class="ib" data-close aria-label="{t("close")}">{I["x"]}</button></div><p class="prev note" style="white-space:pre-line;margin:0 0 1rem"></p>{sh()}</div></dialog><div class="toast" role="status"></div>') if share else ''
    hre = ''.join(f'<link rel="alternate" hreflang="{l}" href="{u}">\n' for l, u in alt.items()) + f'<link rel="alternate" hreflang="x-default" href="{alt["en"]}">\n' if len(langs) > 1 and index else ''
    robots = 'index,follow,max-image-preview:large' if index and SITE['indexable'] else 'noindex,follow'
    ads = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={SITE["adsense_client"]}" crossorigin="anonymous"></script>\n' if SITE['ads'] and index else ''
    foot_l = [('about-us', 'about'), ('contact-us', 'contact'), ('faq-page', 'faq')]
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
<link rel="preload" href="/assets/fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{A['/assets/css/site.css']}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-48x48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="apple-mobile-web-app-title" content="{NAME}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:locale" content="{LOCALE[lang]}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{ogurl}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{ogurl}">
{ld(*extra_ld)}{GA}
{ads}</head>
<body>
<a class="skip" href="#main">{t('skip')}</a>
<header class="nav"><div class="wrap">
<a class="brand" href="{t.url('')}">{mark()}<span>{NAME}</span></a>
<nav class="links" aria-label="{t('menu')}"><details class="drop"><summary>{t('brands')}</summary><div>{bl}</div></details><a href="{t.url('electric-scooters')}">{t('ev_nav')}</a><a href="{t.url('compare-bikes')}">{t('compare')}</a><details class="drop"><summary>{t('tools')}</summary><div>{tl}</div></details></nav>
<button type="button" class="ib" data-search aria-label="{t('search')}">{I['search']}</button>
<details class="drop lang"><summary class="ib" aria-label="{LANG_SHORT[lang]}, {t('language')}: {LANG_NAME[lang]}"><span aria-hidden="true">{LANG_SHORT[lang]}</span></summary><div>{langm}</div></details>
<div class="slot"><button type="button" class="ib install" hidden aria-label="{t('install')}">{I['install']}</button><button type="button" class="ib theme" aria-label="{t('theme')}">{I['moon']}{I['sun']}</button></div>
<button type="button" class="ib menu" aria-label="{t('menu')}" aria-expanded="false" aria-controls="menu">{I['menu']}</button>
</div></header>
<nav class="mobile" id="menu" aria-label="{t('menu')}"><h2>{t('brands')}</h2><ul>{''.join(f'<li>{x}</li>' for x in re.findall('<a.*?</a>', bl))}</ul><h2>{t('tools')}</h2><ul style="grid-template-columns:1fr"><li><a href="{t.url('compare-bikes')}">{t.t(COMPARE['name'])}</a></li>{''.join(f'<li>{x}</li>' for x in re.findall('<a.*?</a>', tl))}<li><a href="{t.url('electric-scooters')}">{t('ev_nav')}</a></li></ul></nav>
<main id="main">
{bc}
{body}
{sblock}
</main>
<footer class="foot"><div class="wrap"><div class="cols">
<div><h2>{t('brands')}</h2><ul>{''.join(f'<li>{x}</li>' for x in re.findall('<a.*?</a>', bl)[:7])}</ul></div>
<div><h2>{t('tools')}</h2><ul><li><a href="{t.url('compare-bikes')}">{t.t(COMPARE['name'])}</a></li>{''.join(f'<li>{x}</li>' for x in re.findall('<a.*?</a>', tl))}<li><a href="{t.url('electric-scooters')}">{t('ev_nav')}</a></li></ul></div>
<div><h2>{t('f_legal')}</h2><ul>{''.join(f'<li><a href="{t.url(s)}">{t(k)}</a></li>' for s, k in foot_l)}<li><a href="/privacy-policy">{t('privacy')}</a></li><li><a href="/terms-and-conditions">{t('terms')}</a></li><li><a href="{t.url('sitemap')}">{t('sitemap')}</a></li></ul></div>
</div><div class="fine"><p>{t('disclaimer')}</p><p>© <span class="wg-year ng-year">{SITE['year']}</span> | {t('product_of')} <a href="https://anupammondal.in">anupammondal.in</a><br>{t('built')}</p></div></div></footer>
{sui}
<dialog id="search" aria-label="{t('search')}" data-src="{{SEARCH_{lang}}}"><div class="sbar">{I['search'].replace('<svg', '<svg width="20" height="20"')}<input id="q" type="search" placeholder="{t('search_ph')}" aria-label="{t('search_ph')}" autocomplete="off"><button type="button" class="ib" data-close aria-label="{t('close')}">{I['x']}</button></div><ul class="hits"></ul></dialog>
<script type="application/json" id="wg-i18n">{i18n}</script>
<script src="{A['/assets/js/site.js']}" defer></script>{tjs}
</body>
</html>
'''
    PAGES.append({'lang': lang, 'slug': slug, 'html': doc, 'index': index, 'langs': langs, 'lastmod': lastmod or SITE['updated'], 'title': title, 'kind': kind})

# ---------- shared blocks ----------
def tile(t, slug):
    m = MODELS[slug]; ev = m['fuel'] == 'electric'
    return f'<li><a class="card tile" href="{t.url(slug)}"><span class="ic{" photo" if slug in PHOTO else ""}">{pic(slug, m["segment"], ev, "")}</span><h3>{e(m["name"])}</h3><span class="muted small">{t("electric") if ev else t("seg_" + m["segment"])}{" · " + num(m["headline"]["cc"]) + " cc" if m["headline"]["cc"] else ""}</span><span class="amt">{price_text(m, t)}</span></a></li>'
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
            if p: out.append({'name': m['name'] if m else (r['name'] if r['name'].startswith(BRANDS[b]['name'].split()[0]) else f"{BRANDS[b]['name']} {r['name']}"), 'slug': page_, 'brand': b, 'seg': r['segment'], 'ev': r['fuel'] == 'electric', 'cc': (m['headline']['cc'] if m else r.get('cc')), 'price': p, 'city': m['city'] if m else r['city'], 'checked': (m or BRANDS[b])['checked']})
        for s, m in MODELS.items():
            if m['brand'] == b and s not in linked and low(m):
                out.append({'name': m['name'], 'slug': s, 'brand': b, 'seg': m['segment'], 'ev': m['fuel'] == 'electric', 'cc': m['headline']['cc'], 'price': low(m), 'city': m['city'], 'checked': m['checked']})
    return sorted(out, key=lambda r: (r['price'], r['name']))
def price_table(t, rows):
    def row(r):
        n = f'<a href="{t.url(r["slug"])}">{e(r["name"])}</a>' if r['slug'] else e(r['name'])
        k = t('electric') if r['ev'] else t('seg_' + r['seg'])
        if r['cc']: k += f' · {num(r["cc"])} cc'
        return f'<tr><th scope="row">{n}</th><td class="num">{inr(r["price"])}<br><span class="muted small" style="font-weight:400">{e(t.city(r["city"]))}</span></td><td>{k}</td></tr>'
    return f'<div class="tbl"><table><thead><tr><th scope="col">{t("model")}</th><th scope="col">{t("start_price")}</th><th scope="col">{t("type")}</th></tr></thead><tbody>' + ''.join(map(row, rows)) + '</tbody></table></div>'
def sources(t, d):
    return sec(t('sources'), '<ul class="list">' + ''.join(f'<li><a href="{e(s["url"])}" rel="noopener nofollow"{" data-oem" if s["official"] else ""}>{e(s["title"])}</a> <span class="muted small">{t("checked", d=t.date(s["seen"]))}</span></li>' for s in d['sources']) + '</ul>', 'sources')
def bullets(t, v, c=''): return f'<ul class="list {c}">' + ''.join(f'<li>{e(x)}</li>' for x in t.t(v)) + '</ul>'
def cmp_url(t, a, b): return t.url('compare-bikes') + f'?a={a}&amp;b={b}'
def bands(t): return [(t.url(s), t('l_h1', p=lakh(t, v)).split(' (')[0]) for s, v in BANDS] + [(t.url('electric-scooters'), t('ev_nav'))]
BANDS = [('bikes-under-1-lakh', 100000), ('bikes-under-1-5-lakh', 150000), ('bikes-under-2-lakh', 200000)]
LATEST = max([m['checked'] for m in MODELS.values()] + [b['checked'] for b in BRANDS.values()])

# ---------- pages ----------
def model(t, s):
    m = MODELS[s]; ev = m['fuel'] == 'electric'; n = m['name']; hd = m['headline']; p = prices(m) if on_sale(m) else []
    sale = on_sale(m); city = t.city(m['city']); chk = t.date(m['checked']); b = m['brand']
    k = 'd' if not sale else 'e' if ev else 'm'
    title, desc = t(k + '_title', n=n), t(k + '_desc', n=n, c=city, d=chk)
    unoff = any(v.get('price') and not src(m, v['source'])['official'] for v in m['variants'])
    chips = [t('electric') if ev else t('petrol'), t('seg_' + m['segment'])] + ([f'{num(hd["cc"])} cc'] if hd['cc'] else []) + ([f'{num(hd["battery_kwh"])} kWh'] if hd['battery_kwh'] else []) + ([] if sale else [t('discontinued')])
    o = f'<section class="hero two wrap"><div><h1>{e(t(k + "_h1", n=n))}</h1><p class="lead">{e(t.t(m["summary"]))}</p><ul class="chips">' + ''.join(f'<li class="chip">{e(c)}</li>' for c in chips) + '</ul>'
    o += f'<div class="price" data-share><b>{price_text(m, t)}</b><p class="src">{(t("exshow", c=city) + " · ") if p else ""}{t("checked", d=chk)}</p></div>'
    o += f'<div class="btns"><a class="btn" href="{cmp_url(t, s, m["rivals"][0])}">{t("compare")}</a>' + (f'<a class="btn alt" href="#emi">{t("h_emi")}</a>' if p else '') + f'</div></div>{figure(t, s, m["segment"], ev, n)}</section>'
    if sale:
        note = lambda v: f'<br><span class="muted small" style="font-weight:400">{e(t.t(v["note"]))}</span>' if v.get('note') else ''
        tb = f'<div class="tbl"><table><caption>{t("exshow", c=city)} · {t("checked", d=chk)}</caption><thead><tr><th scope="col">{t("variant")}</th><th scope="col">{t("price_col")}</th></tr></thead><tbody>'
        tb += ''.join(f'<tr><th scope="row">{e(v["name"])}{note(v)}</th><td class="num">{inr(v["price"]) if v.get("price") else t("tbc")}</td></tr>' for v in m['variants']) + '</tbody></table></div>'
        if m.get('price_note'): tb += f'<p class="note warn">{e(t.t(m["price_note"]))}</p>'
        if unoff: tb += f'<p class="note">{t("press_note")}</p>'
        o += sec(t('h_price'), tb + f'<p class="note">{t("onroad_note")}</p>', 'price')
    elif m.get('price_note'): o += sec(t('h_price'), f'<p class="note warn" style="margin:0">{e(t.t(m["price_note"]))}</p>', 'price')
    fx = [(k, f'{num(hd[f])} {u}') for k, f, u in ((t('spec_range'), 'range_km', 'km'), (t('spec_kmpl'), 'mileage_kmpl', 'km/l'), (t.t(SPEC['power']), 'power_ps', 'PS'), (t('spec_weight'), 'kerb_kg', 'kg'), (t('spec_seat'), 'seat_mm', 'mm'), (t('spec_tank'), 'tank_l', 'L')) if hd[f]]
    if fx: o += sec(t('h_facts'), '<dl class="facts">' + ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in fx) + '</dl>', 'facts')
    mi = m['mileage']
    o += sec(t('h_range') if ev else t('h_mileage'), '<div class="card">' + (f'<p class="{"big" if len(t.t(mi["text"])) < 30 else "lead"}">{e(t.t(mi["text"]))}</p><p class="muted">{t("claimed") if src_official(m, mi["source"]) else t("arai_note")}{"." if t.l == "en" else "।"} {t("claimed_note")}</p>' if mi else f'<p>{t("no_range") if ev else t("no_mileage")}</p>') + f'<div class="btns"><a class="btn alt" href="{t.url("ev-vs-petrol-calculator" if ev else "fuel-cost-calculator")}">{t("ev_cta") if ev else t("fuel_cta")}</a></div></div>', 'mileage')
    o += sec(t('h_specs'), '<div class="tbl"><table class="specs"><tbody>' + ''.join(f'<tr><th scope="row">{t.t(SPEC[x["key"]])}</th><td>{e(t.t(x["value"]))}</td></tr>' for x in m['specs']) + '</tbody></table></div>', 'specs')
    if m.get('colours'): o += sec(t('h_colours'), '<ul class="chips" style="margin:0">' + ''.join(f'<li class="chip">{e(c)}</li>' for c in m['colours']['names']) + f'</ul><p class="src">{t("colours_note")}</p>', 'colours')
    o += sec(t('h_suits'), '<div class="card">' + bullets(t, m['suits']) + '</div>', 'suits')
    o += f'<section class="sec wrap"><div class="grid two"><div class="card"><h2 class="h" style="font-size:1.15rem">{t("h_pros")}</h2>{bullets(t, m["pros"], "good")}</div><div class="card"><h2 class="h" style="font-size:1.15rem">{t("h_cons")}</h2>{bullets(t, m["cons"], "bad")}</div></div></section>'
    rv = [s] + [r for r in m['rivals'] if r in MODELS and r != s]
    def cell(r):
        x = MODELS[r]; H = x['headline']; a = f'{num(H["battery_kwh"])} kWh' if H['battery_kwh'] else f'{num(H["cc"])} cc' if H['cc'] else '–'
        c = f'{num(H["range_km"])} km' if H['range_km'] else f'{num(H["mileage_kmpl"])} km/l' if H['mileage_kmpl'] else '–'
        nm = f'<b>{e(x["short"])}</b>' if r == s else f'<a href="{t.url(r)}">{e(x["short"])}</a>'
        return f'<tr><th scope="row">{nm}</th><td class="num">{inr(low(x)) if low(x) else t("tbc") if on_sale(x) else t("discontinued")}</td><td>{a}</td><td>{num(H["power_ps"]) + " PS" if H["power_ps"] else "–"}</td><td>{c}</td></tr>'
    o += sec(t('h_rivals'), f'<div class="tbl"><table><thead><tr><th scope="col">{t("model")}</th><th scope="col">{t("start_price")}</th><th scope="col">{t("spec_kwh") if ev else t("spec_cc")}</th><th scope="col">{t.t(SPEC["power"])}</th><th scope="col">{t("spec_range") if ev else t("spec_kmpl")}</th></tr></thead><tbody>' + ''.join(map(cell, rv)) + '</tbody></table></div>' + links(t, [(cmp_url(t, s, r), t('vs', a=m['short'], b=MODELS[r]['short'])) for r in rv[1:]]), 'rivals')
    faqs = []
    if p:
        P = p[0]; d = round(P * .2); l = P - d; i = .105 / 12; em = l * i * (1 + i) ** 36 / ((1 + i) ** 36 - 1)
        o += sec(t('h_emi'), f'<div class="card"><p>{t("emi_text", p=inr(P), d=inr(d), l=inr(l), e=inr(em))}</p><p class="muted small">{t("emi_note")}</p><div class="btns"><a class="btn alt" href="{t.url("bike-loan-emi-calculator")}">{t("emi_cta")}</a></div></div>', 'emi')
        faqs.append((t('fq_price', n=n), t('fa_price1', n=n, a=inr(p[0]), c=city, d=chk) if p[0] == p[-1] else t('fa_price2', n=n, a=inr(p[0]), b=inr(p[-1]), c=city, d=chk)))
    if mi: faqs.append((t('fq_range' if ev else 'fq_mil', n=n), t('fa_mil', v=t.t(mi['text']).rstrip('.।'))))
    faqs += [(t.t(f['q']), t.t(f['a'])) for f in m['faqs']]
    o += faq_html(t, faqs) + sources(t, m)
    same = [x for x in MODELS if x != s and x not in rv and MODELS[x]['brand'] == b]
    o += sec(t('h_related'), links(t, [(t.url(b), t('b_h1', b=BRANDS[b]['name'], k=t('k_scooters' if b in EVB else 'k_bikes')).split(':')[0])] + [(t.url(x), MODELS[x]['name']) for x in same] + [(t.url('compare-bikes'), t.t(COMPARE['name']))]))
    prod = {'@context': 'https://schema.org', '@type': 'Product', 'name': n, 'description': t.t(m['summary']), 'category': 'Electric scooter' if ev else 'Motorcycle', 'image': [BASE + A[f'/assets/img/{s}.webp']] if s in PHOTO else [f'{BASE}/og/{t.l}-{s}.jpg'], 'brand': {'@type': 'Brand', 'name': n.split()[0] if n.split()[0] != 'Royal' else 'Royal Enfield'}, 'url': BASE + t.url(s), 'offers': {'@type': 'AggregateOffer', 'priceCurrency': 'INR', 'lowPrice': p[0], 'highPrice': p[-1], 'offerCount': len(p)}} if p else None
    wp = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': BASE + t.url(s), 'inLanguage': t.l, 'dateModified': m['checked'], 'isPartOf': {'@type': 'WebSite', 'name': NAME, 'url': BASE + '/'}}
    page(t, s, title, desc, o, 'model', [(BRANDS[b]['name'], t.url(b)), (m['short'], t.url(s))], [wp, prod, faq_ld(faqs)], {'title': n, 'support': (price_text(m, t) + (' · ' + t('exshow', c=city) if p else '')), 'eyebrow': t('checked', d=chk), 'art': m['segment'], 'ev': ev, 'photo': s}, lastmod=m['checked'])

def brand(t, b):
    d = BRANDS[b]; k = t('k_scooters' if b in EVB else 'k_bikes'); rows = [r for r in rows_all() if r['brand'] == b]
    title, desc = t('b_title', b=d['name'], k=k, m=t.month(d['checked'])), t('b_desc', b=d['name'], k=k, d=t.date(d['checked']))
    mine = [s for s in MODELS if MODELS[s]['brand'] == b]; seg = rows[0]['seg'] if not mine and rows else MODELS[mine[0]]['segment'] if mine else 'roadster'
    ph = next((s for s in mine if s in PHOTO), b)
    o = f'<section class="hero two wrap"><div><h1>{e(t("b_h1", b=d["name"], k=k))}</h1><p class="lead">{e(t.t(d["intro"]))}</p><p class="src" data-share>{(d["name"] + ": " + t("from", p=inr(rows[0]["price"])) + " · ") if rows else ""}{t("checked", d=t.date(d["checked"]))}</p><div class="btns"><a class="btn alt" href="{e(d["site"])}" rel="noopener nofollow" data-oem>{t("official_site", b=d["name"])}</a></div></div>{figure(t, ph, seg, b in EVB, MODELS[ph]["name"] if ph in MODELS else d["name"])}</section>'
    if rows: o += sec(t('h_range_table', b=e(d['name'])), price_table(t, rows) + f'<p class="note">{t("onroad_note")}</p>', 'prices')
    if mine: o += sec(t('h_models'), grid(t, mine))
    fq = [(t.t(f['q']), t.t(f['a'])) for f in d['faqs']]
    o += faq_html(t, fq) + sources(t, d) + sec(t('h_other_brands'), links(t, [(t.url(x), BRANDS[x]['name']) for x in BR if x != b]))
    cp = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': title, 'url': BASE + t.url(b), 'inLanguage': t.l, 'dateModified': d['checked']}
    page(t, b, title, desc, o, 'brand', [(d['name'], t.url(b))], [cp, faq_ld(fq)], {'title': t('b_h1', b=d['name'], k=k), 'support': (t('from', p=inr(rows[0]['price'])) if rows else t('tbc_long')), 'eyebrow': t('checked', d=t.date(d['checked'])), 'art': seg, 'ev': b in EVB, 'photo': ph}, lastmod=d['checked'])

def listing(t, slug, limit):
    ev = limit is None; rows = [r for r in rows_all() if (r['ev'] if ev else r['price'] < limit)]
    d = t.date(LATEST); mo = t.month(LATEST); pr = lakh(t, limit) if limit else ''
    title, desc, h1 = (t('ev_title', m=mo), t('ev_desc', d=d), t('ev_h1')) if ev else (t('l_title', p=pr, m=mo), t('l_desc', p=pr, d=d), t('l_h1', p=pr))
    o = f'<section class="hero wrap"><div><h1>{e(h1)}</h1><p class="lead" data-share>{t("l_lead", n=len(rows))} {t("checked", d=d)}.</p></div></section>' + f'<section class="wrap">{price_table(t, rows)}<p class="note">{t("onroad_note")}</p></section>'
    if ev: o += sec(t('h_models'), grid(t, [s for s in MODELS if MODELS[s]['fuel'] == 'electric']))
    o += sec(t('h_budget'), links(t, [x for x in bands(t) if x[0] != t.url(slug)])) + sec(t('h_tools'), tool_tiles(t))
    il = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': title, 'numberOfItems': len(rows), 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': r['name'], **({'url': BASE + t.url(r['slug'])} if r['slug'] else {})} for i, r in enumerate(rows)]}
    page(t, slug, title, desc, o, 'list', [(h1.split(' (')[0].split(':')[0], t.url(slug))], [il], {'title': h1.split(' (')[0].split(':')[0], 'support': t('checked', d=d), 'art': 'scooter' if ev else 'commuter', 'ev': ev}, lastmod=LATEST)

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
    page(t, slug, n, t.t(x['desc']), o, 'tool', [(t('tools'), t.url('bike-tools')), (n, t.url(slug))], [wa, faq_ld(fq)], {'title': n, 'support': t.t(x['sub']), 'art': 'scooter' if x['tool'] == 'ev' else 'commuter', 'ev': x['tool'] == 'ev'})
def hub(t):
    o = f'<section class="hero wrap"><div><h1>{t.t(HUB["name"])}</h1><p class="lead">{t.t(HUB["lead"])}</p></div></section><section class="wrap">{tool_tiles(t)}</section>' + sec(t('h_budget'), links(t, bands(t)))
    page(t, 'bike-tools', t.t(HUB['name']), t.t(HUB['desc']), o, 'page', [(t('tools'), t.url('bike-tools'))], og={'support': t.t(HUB['lead'])})
POPULAR = [('yamaha-r-15', 'yamaha-mt-15'), ('royal-enfield-classic-350', 'royal-enfield-hunter-350'), ('tvs-raider-125', 'honda-sp-125'), ('ather-450x', 'ola-s1-pro'), ('ktm-duke-200', 'bajaj-ns-400z'), ('ather-rizta', 'ola-s1-pro')]
def compare(t):
    n = t.t(COMPARE['name']); S_ = sorted(MODELS, key=lambda s: MODELS[s]['name'])
    def v(m):
        H = m['headline']; u = lambda k, x: f'{num(H[k])} {x}' if H[k] else ''
        return {'price': inr(low(m)) if low(m) else t('tbc') if on_sale(m) else t('not_on_sale'), 'city': t.city(m['city']) if low(m) else '', 'cc': u('cc', 'cc'), 'kwh': u('battery_kwh', 'kWh'), 'power': u('power_ps', 'PS'), 'torque': u('torque_nm', 'Nm'), 'kmpl': u('mileage_kmpl', 'km/l'), 'range': u('range_km', 'km'), 'tank': u('tank_l', 'L'), 'weight': u('kerb_kg', 'kg'), 'seat': u('seat_mm', 'mm'), 'checked': t.date(m['checked'])}
    R = [('price', t('spec_price')), ('city', t('spec_city')), ('cc', t('spec_cc')), ('kwh', t('spec_kwh')), ('power', t.t(SPEC['power'])), ('torque', t.t(SPEC['torque'])), ('kmpl', t('spec_kmpl')), ('range', t('spec_range')), ('tank', t('spec_tank')), ('weight', t('spec_weight')), ('seat', t('spec_seat')), ('checked', t('spec_checked'))]
    data = {'rows': R, 'models': {s: {'name': MODELS[s]['short'], 'url': t.url(s), 'v': v(MODELS[s])} for s in S_}}
    a, b = [x for x in POPULAR if x[0] in MODELS and x[1] in MODELS][0] if any(x[0] in MODELS and x[1] in MODELS for x in POPULAR) else (S_[0], S_[1])
    opt = lambda cur: ''.join(f'<option value="{s}"{" selected" if s == cur else ""}>{e(MODELS[s]["name"])}</option>' for s in S_)
    va, vb = v(MODELS[a]), v(MODELS[b])
    static = ''.join(f'<tr><th scope="row">{l}</th><td>{va[k] or "–"}</td><td>{vb[k] or "–"}</td></tr>' for k, l in R if va[k] or vb[k])
    o = f'<section class="hero wrap"><div><h1>{n}</h1><p class="lead">{t.t(COMPARE["lead"])}</p></div></section><section class="wrap"><form class="pick" data-tool="compare"><div class="field" style="margin:0"><label for="a">{t("bike_a")}</label><select id="a" name="a">{opt(a)}</select></div><div class="field" style="margin:0"><label for="b">{t("bike_b")}</label><select id="b" name="b">{opt(b)}</select></div></form><div class="tbl"><table class="cmp"><thead><tr><td></td><th scope="col" data-h="a"><a href="{t.url(a)}">{e(MODELS[a]["short"])}</a></th><th scope="col" data-h="b"><a href="{t.url(b)}">{e(MODELS[b]["short"])}</a></th></tr></thead><tbody aria-live="polite">{static}</tbody></table></div><p class="note">{t("onroad_note")}</p></section><script type="application/json" id="wg-tool">{json.dumps(data, ensure_ascii=False, separators=(",", ":"))}</script>'
    o += sec(t('h_popular'), pop_links(t)) + sec(t('h_tools'), tool_tiles(t, 'compare-bikes'))
    page(t, 'compare-bikes', n, t.t(COMPARE['desc']), o, 'compare', [(t('compare'), t.url('compare-bikes'))], og={'support': t.t(COMPARE['sub']), 'art': 'naked'}, lastmod=LATEST)
def pop_links(t): return links(t, [(cmp_url(t, a, b), t('vs', a=MODELS[a]['short'], b=MODELS[b]['short'])) for a, b in POPULAR if a in MODELS and b in MODELS])
def brand_grid(t): return '<ul class="brands">' + ''.join(f'<li><a href="{t.url(b)}">{img("logo-" + b, "")}<span>{e(BRANDS[b]["name"])}</span></a></li>' for b in BR) + '</ul>'
def home(t):
    feat = [s for s in 'royal-enfield-classic-350 yamaha-r-15 tvs-raider-125 hero-splendor-plus honda-sp-125 yamaha-mt-15 ather-450x ktm-duke-200'.split() if s in MODELS]
    o = f'<section class="hero two wrap" style="padding-top:2rem"><div><h1>{t.t(HOME["h1"])}</h1><p class="lead">{t.t(HOME["lead"])}</p><button type="button" class="hsearch" data-search>{I["search"]}<span>{t("search_ph")}</span></button></div><div class="deco"><div class="art photo">{img("sports-bike", "", False)}</div></div></section><section class="wrap"><p class="slogan" style="margin:0"><b lang="en">{NAME}</b>{t("slogan")}</p></section>'
    o += sec(t('h_latest'), grid(t, feat), sub=t('checked', d=t.date(LATEST)))
    o += sec(t('h_budget'), links(t, bands(t))) + sec(t('h_brands'), brand_grid(t), 'brands') + sec(t('h_tools'), tool_tiles(t)) + sec(t('h_popular'), pop_links(t))
    o += sec(t('h_network'), '<ul class="grid">' + ''.join(f'<li><a class="card tile row" href="{t.t(u)}" rel="noopener"><span class="ic">{I[i]}</span><span><h3>{t.t(n)}</h3><span class="muted small">{t.t(w)}</span></span></a></li>' for u, i, n, w in NETWORK) + '</ul>')
    ws = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': NAME, 'url': BASE + '/', 'inLanguage': t.l, 'publisher': {'@type': 'Organization', 'name': 'Team Anupam Mondal', 'url': 'https://anupammondal.in'}}
    og = {'title': t.t(HOME['h1']), 'support': t.t(HOME['title']), 'art': 'roadster', 'photo': 'sports-bike'}
    page(t, '', t.t(HOME['title']), t.t(HOME['desc']), o, 'home', extra_ld=[ws], og=og, lastmod=LATEST)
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
    page(t, 'faq-page', t.t(FAQ['h1']), t.t(FAQ['desc']), f'<section class="hero wrap"><h1>{t.t(FAQ["h1"])}</h1></section>' + faq_html(t, fq).replace('class="sec wrap"', 'class="wrap"') .replace('<h2>', '<h2 class="sr">'), 'page', [(t('faq'), t.url('faq-page'))], [faq_ld(fq)], og={'support': t.t(FAQ['desc'])})
def legalp(s):
    t = L('en'); n, desc, parts = legal(SITE['ads'])[s]
    page(t, s, n, desc, f'<section class="hero wrap"><div><h1>{n}</h1><p class="src">Last updated {t.date(SITE["updated"])}</p></div></section><section class="wrap"><div class="prose">{prose(t, parts)}</div></section>', 'page', [(n, t.url(s))], langs=('en',), og={'support': desc}, share=False)
def sitemapp(t):
    g = lambda h, it: f'<section class="sec wrap"><h2>{h}</h2><div class="card"><ul class="list" style="columns:16rem">' + ''.join(f'<li><a href="{t.url(s)}" style="display:inline-flex;align-items:center;min-height:36px">{e(n)}</a></li>' for s, n in it) + '</ul></div></section>'
    o = f'<section class="hero wrap"><h1>{t("sitemap")}</h1></section>' + g(t('brands'), [(b, BRANDS[b]['name']) for b in BR]) + g(t('model'), [(s, MODELS[s]['name']) for s in sorted(MODELS, key=lambda s: MODELS[s]['name'])]) + g(t('tools'), [(s, t.t(x['name'])) for s, x in TOOLS.items()] + [('compare-bikes', t.t(COMPARE['name'])), ('electric-scooters', t('ev_h1'))] + [(s, t('l_h1', p=lakh(t, v))) for s, v in BANDS]) + g(t('f_legal'), [('about-us', t('about')), ('contact-us', t('contact')), ('faq-page', t('faq'))])
    page(t, 'sitemap', t('sitemap') + ': ' + t.t(HOME['title']), t.t(HOME['desc']), o, 'page', [(t('sitemap'), t.url('sitemap'))], og={'title': t('sitemap'), 'support': t.t(HOME['title'])}, share=False)
def small(slug, h1, p):
    t = L('en'); tri = ''.join(f'<p lang="{l}">{S[p][i] if p in S else OFF[i]}</p>' for i, l in enumerate(LANGS) if l != 'en')
    page(t, slug, S[h1][0] if h1 in S else 'You are offline', 'Wheelguru', f'<section class="hero wrap"><div><h1>{S[h1][0] if h1 in S else "You are offline"}</h1><p class="lead">{S[p][0] if p in S else OFF[0]}</p><div class="muted" style="margin-top:1rem">{tri}</div><div class="btns"><a class="btn" href="/">{t("go_home")}</a><a class="btn alt" href="/hi" lang="hi">{LANG_NAME["hi"]}</a><a class="btn alt" href="/bn" lang="bn">{LANG_NAME["bn"]}</a></div></div></section>', index=False, share=False, langs=('en',))
OFF = ('Pages you opened before still work. Connect to the internet and try again for the rest.', 'पहले खोले गए पेज अब भी चलेंगे। बाकी के लिए इंटरनेट जोड़कर फिर कोशिश करें।', 'আগে খোলা পাতাগুলো এখনও চলবে। বাকিগুলোর জন্য ইন্টারনেট চালু করে আবার চেষ্টা করুন।')

# ---------- write ----------
def norm(s): return ''.join(c for c in s.lower() if unicodedata.category(c)[0] in 'LMN')   # same rule as norm() in site.js
def search_index(t):
    it = []
    for s, m in MODELS.items(): it.append({'t': m['name'], 's': price_text(m, t), 'u': t.url(s), 'k': norm(' '.join([m['name'], s, BRANDS[m['brand']]['name'], BRAND_NATIVE[m['brand']], t('seg_' + m['segment']), t('electric') if m['fuel'] == 'electric' else '']))})
    for b in BR: it.append({'t': BRANDS[b]['name'], 's': t('brands'), 'u': t.url(b), 'k': norm(BRANDS[b]['name'] + b + BRAND_NATIVE[b])})
    for s, x in [*TOOLS.items(), ('compare-bikes', COMPARE)]: it.append({'t': t.t(x['name']), 's': t('tools'), 'u': t.url(s), 'k': norm(t.t(x['name']) + x['name'][0])})
    it.append({'t': t('ev_h1'), 's': t('ev_nav'), 'u': t.url('electric-scooters'), 'k': norm(t('ev_h1') + 'ev electric scooter')})
    for s, v in BANDS: it.append({'t': t('l_h1', p=lakh(t, v)), 's': '', 'u': t.url(s), 'k': norm(t('l_h1', p=lakh(t, v)) + s + str(v))})
    return json.dumps(it, ensure_ascii=False, separators=(',', ':'))

def main():
    keep = {p.name: p.read_bytes() for p in (OUT / 'og').glob('*.jpg')} if (OUT / 'og').exists() else {}
    icons = {p.name: p.read_bytes() for p in OUT.glob('*') if p.suffix in ('.png', '.ico')} if OUT.exists() else {}
    shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir()
    assets()
    for l in LANGS:
        t = L(l); home(t)
        for s in MODELS: model(t, s)
        for b in BR: brand(t, b)
        for s, v in BANDS: listing(t, s, v)
        listing(t, 'electric-scooters', None)
        for s in TOOLS: tool(t, s)
        hub(t); compare(t); info(t, 'about-us'); info(t, 'contact-us'); faqp(t); sitemapp(t)
    for s in ('privacy-policy', 'terms-and-conditions'): legalp(s)
    small('404', 'nf_h1', 'nf_p'); small('offline', '-', '-')
    si = {}
    for l in LANGS:
        x = search_index(L(l)); si[l] = f'/assets/search-{l}.{h8(x)}.json'; (OUT / si[l][1:]).write_text(x, encoding='utf-8')
    for p in PAGES:
        d = p['html'].replace('{SEARCH_' + p['lang'] + '}', si[p['lang']])
        f = OUT / ((('' if p['lang'] == 'en' else p['lang'] + '/') + (p['slug'] or 'index')) + '.html'); f.parent.mkdir(exist_ok=True); f.write_text(d, encoding='utf-8')
    url = lambda p: BASE + L(p['lang']).url(p['slug'])
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    for p in PAGES:
        if not p['index']: continue
        a = ''.join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{BASE + L(x).url(p["slug"])}"/>' for x in p['langs']) + f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE + L("en").url(p["slug"])}"/>' if len(p['langs']) > 1 else ''
        sm += f'<url><loc>{url(p)}</loc><lastmod>{p["lastmod"]}</lastmod>{a}</url>\n'
    (OUT / 'sitemap.xml').write_text(sm + '</urlset>\n', encoding='utf-8')
    (OUT / 'robots.txt').write_text('User-agent: *\n' + ('Allow: /\n' if SITE['indexable'] else 'Disallow: /\n') + f'\nSitemap: {BASE}/sitemap.xml\n')
    (OUT / 'favicon.svg').write_text(mark().replace(' aria-hidden="true"', ''))
    (OUT / 'site.webmanifest').write_text(json.dumps({'id': '/', 'name': 'Wheelguru: bike prices and specs', 'short_name': NAME, 'description': HOME['desc'][0], 'start_url': '/?utm_source=pwa', 'scope': '/', 'display': 'standalone', 'lang': 'en', 'background_color': '#ffffff', 'theme_color': '#dc3545', 'icons': [{'src': f'/icon-{z}.png', 'sizes': f'{z}x{z}', 'type': 'image/png', 'purpose': 'any'} for z in (192, 512)] + [{'src': '/icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}], 'shortcuts': [{'name': COMPARE['name'][0], 'url': '/compare-bikes'}, {'name': TOOLS['bike-loan-emi-calculator']['name'][0], 'url': '/bike-loan-emi-calculator'}]}, ensure_ascii=False, indent=1))
    core = ['/', '/offline', *A.values(), '/assets/fonts/inter-var.woff2', *si.values(), '/favicon.svg']
    sw = (ROOT / 'tools/gen/sw.js').read_text().replace('__CORE__', json.dumps(core)).replace('__VERSION__', 'wg-' + h8(json.dumps(core) + PAGES[0]['html'] + (ROOT / 'tools/gen/sw.js').read_text()))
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
        'headers': [{'source': '/(.*)', 'headers': [{'key': 'X-Content-Type-Options', 'value': 'nosniff'}, {'key': 'Referrer-Policy', 'value': 'strict-origin-when-cross-origin'}, {'key': 'X-Frame-Options', 'value': 'SAMEORIGIN'}]},
                    {'source': '/assets/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=31536000, immutable'}]},
                    {'source': '/serviceWorker.js', 'headers': [{'key': 'Cache-Control', 'value': 'no-cache'}]}]}, indent=2) + '\n')
    bad = [f'{p}: {h}' for p in OUT.rglob('*') if p.suffix in ('.html', '.xml', '.txt', '.js', '.json', '.webmanifest') and p.name not in {q.name for q in (ROOT / 'verification').iterdir()} for h in SITE['other_own_hosts'] if re.search(r'(?<![\w.])' + re.escape(h), p.read_text(encoding='utf-8'))]
    if bad: raise SystemExit('other own host in output:\n' + '\n'.join(bad))
    print(f'{len(PAGES)} pages, {len(OG)} share images')
if __name__ == '__main__': main()
