#!/usr/bin/env python3
"""Draw share images that are new or changed, and the app icons. Run after tools/gen/build.py."""
import json, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / 'tools/gen'))
from art import art, mark, I
HERE, OUT = ROOT / 'tools/og', ROOT / 'public'
jobs = json.loads((HERE / 'jobs.json').read_text(encoding='utf-8')); mf = HERE / 'manifest.json'
done = json.loads(mf.read_text()) if mf.exists() and '--all' not in sys.argv else {}
todo = [j for j in jobs if done.get(j['name']) != j['hash'] or not (OUT / 'og' / (j['name'] + '.jpg')).exists()]
mk = mark()
def pic(x, s):
    if 'pair' in s: return '<div class="pair">' + ''.join(pic(x, {'photo': k, 'art': s['art'], 'ev': s['ev']}) for k in s['pair']) + '</div>'
    return f'<img src="../../static/assets/img/{s["photo"]}.webp">' if s.get('photo') and (ROOT / f'static/assets/img/{s["photo"]}.webp').exists() else art(s['art'], s['ev'])
work = {'jobs': [{'out': str(OUT / 'og' / (j['name'] + '.jpg')), 'spec': {**j['spec'], 'artSvg': pic(j['name'], j['spec']), 'mark': mk}} for j in todo], 'icons': []}
if '--icons' in sys.argv or not (OUT / 'icon-512.png').exists():
    (OUT / 'icons').mkdir(exist_ok=True); tool = lambda k: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96"><rect width="96" height="96" rx="22" fill="#dc3545"/><g transform="translate(22 22)" color="#fff">' + I[k].replace('<svg ', '<svg width="52" height="52" ') + '</g></svg>'
    full = mark(r=0); safe = mark(pad=8, r=0)
    work['icons'] = [{'out': str(OUT / n), 'size': z, 'svg': s} for n, z, s in [('favicon-16x16.png', 16, mk), ('favicon-32x32.png', 32, mk), ('favicon-48x48.png', 48, mk), ('icon-192.png', 192, mk), ('icon-512.png', 512, mk), ('icon-maskable-512.png', 512, safe), ('apple-touch-icon.png', 180, full)] + [(f'icons/{k}.png', 96, tool(k)) for k in ('cmp', 'emi', 'fuel', 'ev')]]
with tempfile.NamedTemporaryFile('w', suffix='.json') as f:
    json.dump(work, f); f.flush()
    r = subprocess.run(['node', str(HERE / 'render.cjs'), f.name]).returncode
if r: sys.exit(r)
if work['icons']:
    b = (OUT / 'favicon-32x32.png').read_bytes()   # a PNG inside an ICO wrapper
    (OUT / 'favicon.ico').write_bytes(b'\0\0\1\0\1\0' + bytes([32, 32, 0, 0, 1, 0, 32, 0]) + len(b).to_bytes(4, 'little') + (22).to_bytes(4, 'little') + b)
mf.write_text(json.dumps({j['name']: j['hash'] for j in jobs}, indent=0, sort_keys=True) + '\n')
print(len(todo), 'images,', len(work['icons']), 'icons')
