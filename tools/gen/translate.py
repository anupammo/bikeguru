#!/usr/bin/env python3
"""Move text out for translation and back, so facts and English are never touched.

    translate.py export hi /tmp/hi.json royal-enfield jawa-perak ...   # every text, with any translation we already have
    translate.py import hi /tmp/hi.json                                # write the "hi" values back
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
def walk(d, path=()):
    if isinstance(d, dict):
        if 'en' in d and set(d) <= {'en', 'hi', 'bn'}: yield path, d; return
        for k, v in d.items(): yield from walk(v, path + (k,))
    elif isinstance(d, list):
        for i, v in enumerate(d): yield from walk(v, path + (i,))
def files(): return {p.stem: p for k in ('models', 'brands') for p in (ROOT / 'data' / k).glob('*.json')}
def main():
    cmd, lang, f, *slugs = sys.argv[1:]; F = files()
    if cmd == 'export':
        out = []
        for s in slugs or sorted(F):
            for p, d in walk(json.loads(F[s].read_text(encoding='utf-8'))): out.append({'id': s + ':' + '.'.join(map(str, p)), 'en': d['en'], lang: d.get(lang)})
        Path(f).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8'); print(len(out), 'texts'); return
    rows, bad, by = json.loads(Path(f).read_text(encoding='utf-8')), [], {}
    for r in rows: by.setdefault(r['id'].split(':')[0], {})[r['id']] = r
    for s, rs in by.items():
        data = json.loads(F[s].read_text(encoding='utf-8'))
        for p, d in walk(data):
            r = rs.get(s + ':' + '.'.join(map(str, p)))
            if not r or not r.get(lang): bad.append(f'{s}:{p} not translated'); continue
            if r['en'] != d['en']: bad.append(f'{r["id"]} English has changed since export'); continue
            a, b = ([x] if isinstance(x, str) else x for x in (d['en'], r[lang]))
            if type(r[lang]) is not type(d['en']) or len(a) != len(b): bad.append(f'{r["id"]} shape differs'); continue
            for x, y in zip(a, b):
                n = lambda t: sorted(re.findall(r'\d+(?:[.,]\d+)*', t))
                if n(x) != n(y): bad.append(f'{r["id"]} numbers differ: {n(x)} / {n(y)}')
                if re.search('[०-९০-৯]', y): bad.append(f'{r["id"]} use 0-9 digits')
            d[lang] = r[lang]
        if '--check' not in sys.argv: F[s].write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('\n'.join(bad)); print(len(rows), 'texts,', len(bad), 'problems'); sys.exit(bool(bad))
main()
