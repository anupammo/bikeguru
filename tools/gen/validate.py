#!/usr/bin/env python3
"""Check data/models and data/brands. Usage: validate.py [--langs en,hi,bn] [slug ...]"""
import json, re, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = set('''engine displacement power torque gearbox cooling fuel_tank battery motor range_claimed charging
top_speed kerb_weight seat_height ground_clearance wheelbase dimensions front_brake rear_brake abs
front_suspension rear_suspension front_tyre rear_tyre features warranty'''.split())
SEG = {'commuter', 'sports', 'naked', 'cruiser', 'roadster', 'scooter', 'adventure', 'moped'}
HEAD = {'cc', 'power_ps', 'torque_nm', 'kerb_kg', 'seat_mm', 'tank_l', 'mileage_kmpl', 'battery_kwh', 'range_km'}
MONEY = re.compile(r'₹|\bRs\.?\s?\d|\b\d[\d.,]*\s*(lakh|लाख|লাখ|লক্ষ)', re.I)
HYPE = re.compile(r'\b(best-in-class|unmatched|ultimate|beast|undisputed|gold standard|our experts|we tested|our test|stunning)\b', re.I)
FRESH_DAYS = 90


def check(d, kind, langs, slugs):
    e, w = [], []
    ids = {s.get('id') for s in d.get('sources', [])}
    off = {s['id']: s.get('official') for s in d.get('sources', []) if 'id' in s}

    def need(*ks):
        for k in ks:
            if k not in d: e.append(f'missing {k}')

    def text(v, where, lst=False, prose=True):
        if not isinstance(v, dict): e.append(f'{where}: must be a language object'); return
        n = None
        for l in langs:
            x = v.get(l)
            if not x: e.append(f'{where}: no {l}'); continue
            if lst and not isinstance(x, list): e.append(f'{where}.{l}: must be a list'); continue
            n = n or len(x)
            if lst and len(x) != n: e.append(f'{where}.{l}: {len(x)} items, other language has {n}')
            for t in (x if lst else [x]):
                if prose and MONEY.search(t): e.append(f'{where}.{l}: rupee amount in prose: {t[:60]}')
                if HYPE.search(t): e.append(f'{where}.{l}: hype or test claim: {t[:60]}')
                if re.search(r'[०-९০-৯]', t): e.append(f'{where}.{l}: use 0-9 digits')

    def src(x, where):
        if x not in ids: e.append(f'{where}: unknown source {x!r}')

    need('slug', 'name', 'checked', 'sources')
    for s in d.get('sources', []):
        for k in ('id', 'title', 'url', 'official', 'seen'):
            if k not in s: e.append(f'source {s.get("id")}: missing {k}')
        if not str(s.get('url', '')).startswith('https://'): e.append(f'source {s.get("id")}: bad url')
    try:
        if (date.today() - date.fromisoformat(d['checked'])).days > FRESH_DAYS: w.append(f'checked more than {FRESH_DAYS} days ago')
    except Exception: e.append('bad checked date')
    for i, f in enumerate(d.get('faqs', [])):
        text(f.get('q'), f'faqs[{i}].q'); text(f.get('a'), f'faqs[{i}].a')
    if kind == 'models':
        need('brand', 'short', 'status', 'fuel', 'segment', 'city', 'variants', 'headline', 'mileage', 'specs', 'colours', 'rivals')
        if d.get('segment') not in SEG: e.append('bad segment')
        if d.get('status') not in ('on-sale', 'discontinued'): e.append('bad status')
        if d.get('fuel') not in ('petrol', 'electric'): e.append('bad fuel')
        if not (ROOT / 'data/brands' / f"{d.get('brand')}.json").exists(): w.append(f"brand file {d.get('brand')} missing")
        for v in d.get('variants', []):
            p = v.get('price')
            if p is not None and not (isinstance(p, int) and 40000 < p < 5000000): e.append(f"variant {v.get('name')}: bad price {p!r}")
            if p is not None: src(v.get('source'), f"variant {v.get('name')}")
            if p is not None and not off.get(v.get('source')): w.append(f"variant {v.get('name')}: price from a non-official source")
            if v.get('note'): text(v['note'], f"variant {v.get('name')}.note", prose=False)
            if v.get('also'):
                src(v['also'].get('source'), f"variant {v.get('name')}: second price")
                if not isinstance(v['also'].get('price'), int): e.append(f"variant {v.get('name')}: second price must be an integer")
        if all(v.get('price') is None for v in d.get('variants', [])): w.append('no confirmed price')
        if any(v.get('price') is None for v in d.get('variants', [])) and not d.get('price_note'): e.append('null price without price_note')
        if d.get('price_note'): text(d['price_note'], 'price_note', prose=False)
        if set(d.get('headline', {})) != HEAD: e.append('headline keys must be exactly: ' + ' '.join(sorted(HEAD)))
        for k, v in d.get('headline', {}).items():
            if v is not None and not isinstance(v, (int, float)): e.append(f'headline.{k} must be a number or null')
        if d.get('headline_for') and d['headline_for'] not in [v.get('name') for v in d.get('variants', [])]: e.append('headline_for must be the name of a variant')
        if any(v is not None for v in d.get('headline', {}).values()): src(d.get('headline_source'), 'headline_source')
        if d.get('fuel') and not d.get('mileage') and (d.get('headline', {}).get('range_km') or d.get('headline', {}).get('mileage_kmpl') or any(x.get('key') == 'range_claimed' for x in d.get('specs', []))): e.append('mileage is empty but a range or mileage figure exists')
        if d.get('mileage'): text(d['mileage'].get('text'), 'mileage.text', prose=False); src(d['mileage'].get('source'), 'mileage')
        if d.get('colours'): src(d['colours'].get('source'), 'colours')
        seen = set()
        for s in d.get('specs', []):
            k = s.get('key')
            if k not in SPEC: e.append(f'bad spec key {k}')
            if k in seen: e.append(f'duplicate spec {k}')
            seen.add(k); text(s.get('value'), f'spec {k}', prose=False); src(s.get('source'), f'spec {k}')
        text(d.get('summary'), 'summary')
        for k in ('suits', 'pros', 'cons'): text(d.get(k), k, lst=True)
        for r in d.get('rivals', []):
            if r not in slugs: w.append(f'rival {r} has no data file')
    else:
        need('site', 'intro', 'range')
        text(d.get('intro'), 'intro')
        for r in d.get('range', []):
            if r.get('segment') not in SEG: e.append(f"range {r.get('name')}: bad segment")
            if not isinstance(r.get('price_from'), int): e.append(f"range {r.get('name')}: price_from must be an integer")
            src(r.get('source'), f"range {r.get('name')}")
            if r.get('also'):
                src(r['also'].get('source'), f"range {r.get('name')}: second price")
                if not isinstance(r['also'].get('price'), int): e.append(f"range {r.get('name')}: second price must be an integer")
            if not r.get('city'): e.append(f"range {r.get('name')}: no city")
    return e, w


def check_upcoming(d, langs):
    """data/upcoming.json: models that are announced or reported but not yet delivered."""
    e, w = [], []; ids = {s['id'] for s in d['sources']}; today = date.today().isoformat(); off = {s['id'] for s in d['sources'] if s['official']}
    if (date.today() - date.fromisoformat(d['checked'])).days > 30: w.append('launch news is more than 30 days old: read the sources again')
    for s in d['sources']:
        if not s['url'].startswith('https://') or not all(k in s for k in ('title', 'official', 'seen')): e.append(f'source {s["id"]}: incomplete')
    sold = {r['name'].lower() for p in (ROOT / 'data/brands').glob('*.json') for r in json.loads(p.read_text(encoding='utf-8'))['range']}
    for r in d['items']:
        n = r['name']; x = r.get('when')
        if r['segment'] not in SEG or r['fuel'] not in ('petrol', 'electric'): e.append(f'{n}: bad segment or fuel')
        if r['basis'] not in ('maker', 'press'): e.append(f'{n}: basis must be maker or press')
        if not r['sources'] or not set(r['sources']) <= ids: e.append(f'{n}: needs a known source')
        if x and not (re.fullmatch(r'\d{4}-\d\d', x['from']) and re.fullmatch(r'\d{4}-\d\d', x['to']) and x['from'] <= x['to']): e.append(f'{n}: bad launch window')
        elif x and x['to'] < today[:7]: w.append(f'{n}: launch window has passed')
        if bool(r.get('price')) != bool(r.get('price_basis')) or not isinstance(r.get('price') or 0, int): e.append(f'{n}: a price needs price_basis, and both must be present or null')
        if n.lower() in sold or n.lower().replace(r['brand'].lower() + ' ', '', 1) in sold: e.append(f'{n}: already in a price list')
        for l in langs:
            v = r['note'].get(l, '')
            if not v: e.append(f'{n}: no {l} note')
            if MONEY.search(v) or HYPE.search(v) or re.search(r'[०-९০-৯]', v): e.append(f'{n}.{l}: rupee amount, hype or non 0-9 digits in the note')
    return e, w


def main():
    a = sys.argv[1:]; langs = ['en']
    if '--langs' in a: i = a.index('--langs'); langs = a[i + 1].split(','); del a[i:i + 2]
    slugs = {p.stem for p in (ROOT / 'data/models').glob('*.json')}
    bad = 0
    for kind in ('models', 'brands'):
        for p in sorted((ROOT / 'data' / kind).glob('*.json')):
            if a and p.stem not in a: continue
            try: d = json.loads(p.read_text(encoding='utf-8'))
            except ValueError as x: print(f'FAIL {kind}/{p.stem}: {x}'); bad += 1; continue
            e, w = check(d, kind, langs, slugs)
            if d.get('slug') != p.stem: e.append('slug does not match file name')
            for x in e: print(f'FAIL {kind}/{p.stem}: {x}')
            for x in w: print(f'warn {kind}/{p.stem}: {x}')
            bad += bool(e)
    if not a:
        e, w = check_upcoming(json.loads((ROOT / 'data/upcoming.json').read_text(encoding='utf-8')), langs)
        for x in e: print(f'FAIL upcoming: {x}')
        for x in w: print(f'warn upcoming: {x}')
        bad += bool(e)
    print('files with errors:', bad)
    return bad


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
