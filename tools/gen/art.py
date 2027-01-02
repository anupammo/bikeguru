"""Original line illustrations: one per body style, plus the Wheelguru mark and interface icons."""
def _w(x, r=33): return f'<circle cx="{x}" cy="132" r="{r}"/><circle cx="{x}" cy="132" r="{r-8}" stroke-width="1.5" opacity=".45"/><circle cx="{x}" cy="132" r="5" fill="currentColor"/>'
ACC = 'stroke="var(--primary,#dc3545)"'
FILL = 'fill="var(--primary,#dc3545)" fill-opacity=".16"'
ENG = '<rect x="132" y="102" width="44" height="31" rx="7"/><path d="M138 110h32M138 117h32" stroke-width="1.5" opacity=".5"/><path d="M170 128l44 6" opacity=".7"/>'
BODY = {
 'commuter': _w(70)+_w(250)+ENG+f'<path {ACC} {FILL} d="M150 84c8-15 24-21 45-19 9 1 15 8 16 20l-22 12h-36z"/><path {ACC} d="M76 78h70l10 8-8 9H92z"/><path d="M70 132l42-37 30 7M176 118l33-32M250 132l-34-66-6-14M196 50l20 2M216 66l10 4M78 78l-14-7"/><circle cx="226" cy="74" r="8"/>',
 'sports': _w(70)+_w(250)+ENG+f'<path {ACC} {FILL} d="M148 84c10-17 28-23 48-18l34-4 22 24-24 12-14 32-50 4-8-30z"/><path {ACC} d="M60 64l44 2 42 20-6 10-40-10z"/><path d="M70 132l52-28M250 132l-28-48M228 62l-10-18 8 2 18 24M204 62l12 2"/><path d="M234 84l12 2" stroke-width="5"/>',
 'naked': _w(70)+_w(250)+ENG+f'<path {ACC} {FILL} d="M146 86c8-20 26-28 48-24 12 2 20 12 22 26l-20 14-40-4z"/><path {ACC} d="M70 68l36 3 40 17-6 8-38-9z"/><path d="M70 132l52-28M250 132l-32-64M198 50l24 5M176 116l30-18"/><path {ACC} d="M220 62l16 8-4 14-12-3z"/>',
 'cruiser': _w(66)+_w(256)+ENG+f'<path {ACC} {FILL} d="M150 88c10-16 28-22 50-16 10 3 14 9 14 18l-24 9h-38z"/><path {ACC} d="M80 90c8-10 24-10 36-3l30 2-4 10H92z"/><path {ACC} d="M30 120c6-26 30-38 60-26M222 112c12-18 42-20 62-2" opacity=".8"/><path d="M66 132l48-32 20 4M256 132l-42-70M214 62l-24-16M176 120l30-26"/><circle cx="226" cy="76" r="10"/>',
 'roadster': _w(68)+_w(252)+ENG+f'<path {ACC} {FILL} d="M148 86c8-17 26-24 48-19 11 2 17 9 18 20l-22 11h-38z"/><path {ACC} d="M78 80h64l10 8-8 8H90c-8 0-12-6-12-16z"/><path d="M68 132l44-34 26 6M252 132l-36-68M192 50l26 4M176 118l32-28M46 104c8-8 22-12 36-10"/><circle cx="228" cy="76" r="10"/>',
 'adventure': _w(68,35)+_w(252,35)+ENG+f'<path {ACC} {FILL} d="M146 82c8-20 28-28 50-24l28 8 26 18-30 4-24 14h-42z"/><path {ACC} d="M72 70h66l12 12-10 10H88z"/><path d="M68 132l46-34 24 6M252 132l-34-76M198 44l26 4M222 56l10-26M58 66h22v20H58z"/>',
 'moped': _w(76,30)+_w(244,30)+f'<path {ACC} {FILL} d="M118 100h44c16 0 24-8 30-22l10 4c-6 22-18 34-38 34h-46z"/><path {ACC} d="M84 72h48M50 84h54" stroke-width="7"/><rect x="108" y="114" width="34" height="20" rx="6"/><path d="M76 132l36-20M108 76l10 26M96 88l-20 44M244 132l-36-78M192 50l24 2M202 82l10-18"/><circle cx="222" cy="70" r="8"/>',
 'scooter': _w(78,26)+_w(246,26)+f'<path {ACC} {FILL} d="M62 104c0-26 18-38 50-38h34l8 38 12 12h34l14-66h14l8 52c-20 4-30 14-34 30H104c-4-18-18-28-42-28z"/><path {ACC} d="M84 62h62" stroke-width="7"/><path d="M214 50l-16-8M222 50l12-4M246 132l-14-30"/><circle cx="230" cy="62" r="7"/>',
}
def art(seg, electric=False):
    b = '<path d="M134 82l-12 16h12l-5 14 15-18h-12z" fill="currentColor" stroke="none"/>' if electric else ''
    return f'<svg viewBox="20 24 284 146" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{BODY[seg]}{b}</svg>'
# The mark: a wheel whose spokes form a W
def mark(bg='#dc3545', fg='#fff', pad=0, r=15):
    s = 64 - 2*pad; k = s/64
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="{r}" fill="{bg}"/>'
            f'<g transform="translate({pad} {pad}) scale({k:.4f})" fill="none" stroke="{fg}" stroke-linecap="round" stroke-linejoin="round"><circle cx="32" cy="32" r="21" stroke-width="5.5"/>'
            f'<path d="M20 25l6.5 15L32 28l5.5 12L44 25" stroke-width="5"/></g></svg>')
def ic(p, fill=False):
    a = 'fill="currentColor"' if fill else 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    return f'<svg viewBox="0 0 24 24" {a} aria-hidden="true">{p}</svg>'
I = {
 'search': ic('<circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/>'), 'menu': ic('<path d="M4 7h16M4 12h16M4 17h16"/>'), 'x': ic('<path d="M6 6l12 12M18 6 6 18"/>'),
 'moon': '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5z"/></svg>',
 'sun': '<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.4 1.4M17.6 17.6 19 19M5 19l1.4-1.4M17.6 6.4 19 5"/></svg>',
 'install': ic('<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>'), 'share': ic('<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.6 10.5 6.8-4M8.6 13.5l6.8 4"/>'),
 'copy': ic('<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h8"/>'), 'mail': ic('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>'),
 'wa': ic('<path d="M20 11.7a8 8 0 0 1-11.9 7L4 20l1.3-4A8 8 0 1 1 20 11.7z"/><path d="M9 8.5c0 3.5 3 6.500 6.500 6.500l1-1.800-2.200-1-1 .9a6 6 0 0 1-2.400-2.400l.9-1-1-2.200z" fill="currentColor" stroke="none"/>'),
 'tg': ic('<path d="M21 4 3 11l5.500 2L18 7l-7 7.500V20l3-3.500 4 3z"/>'), 'fb': ic('<path d="M14 21v-8h3l.5-3.500H14V7.500c0-1 .4-1.800 1.900-1.800h1.700V2.600C17 2.500 16 2.400 15.100 2.400c-2.700 0-4.600 1.600-4.600 4.700v2.400H7.500V13h3v8z"/>', True), 'xx': ic('<path d="M4 4l16 16M20 4 4 20"/>'), 'li': ic('<path d="M5 9v10M5 5v.01M10 19V9M10 13c0-5 8-5.500 8 0v6"/>'),
 'emi': ic('<rect x="4" y="3" width="16" height="18" rx="3"/><path d="M8 7h8M8 12h.01M12 12h.01M16 12h.01M8 16h.01M12 16h4"/>'), 'fuel': ic('<path d="M5 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16M3 21h14M8 7h4M15 11h2a2 2 0 0 1 2 2v3a1.500 1.500 0 0 0 3 0V9l-3-3"/>'),
 'ev': ic('<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>'), 'cmp': ic('<path d="M12 3v18M5 7h4M15 7h4M4 12h5M15 12h5M5 17h4M15 17h4"/>'), 'list': ic('<path d="M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01"/>'),
 'cal': ic('<rect x="4" y="5" width="16" height="16" rx="3"/><path d="M8 3v4M16 3v4M4 10h16M12 13v5M9.500 15.500h5"/>'),
 'bank': ic('<path d="M3 10h18M5 10v8M9.500 10v8M14.500 10v8M19 10v8M3 21h18M12 3l9 5H3z"/>'), 'health': ic('<path d="M20.800 5.600a5 5 0 0 0-7.100 0L12 7.300l-1.700-1.700a5 5 0 1 0-7.100 7.100L12 21.500l8.800-8.800a5 5 0 0 0 0-7.100z"/>'), 'star': ic('<path d="M12 3a9 9 0 1 0 9 9 7 7 0 0 1-9-9z"/><path d="M18 3v4M16 5h4"/>'),
 'school': ic('<path d="m2 9 10-5 10 5-10 5z"/><path d="M6 11v5c0 1.500 2.700 3 6 3s6-1.500 6-3v-5"/>'), 'resort': ic('<path d="M3 21h18M12 4c-3 0-6 2-7 5h14c-1-3-4-5-7-5zM12 9v12"/>'), 'chrome': ic('<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3.500"/><path d="M12 8.500h8.200M9 13.700 4.900 6.700M15 13.700l-4.100 7.200"/>'), 'plugin': ic('<path d="M9 3v5M15 3v5M6 8h12v3a6 6 0 0 1-12 0zM12 17v4"/>'),
}
