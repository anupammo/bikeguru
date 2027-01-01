/* Wheelguru: theme, menus, search, share kit, install button. Text comes from the page's #wg-i18n block. */
(function () {
  'use strict';
  var d = document, root = d.documentElement, $ = function (s, c) { return (c || d).querySelector(s); };
  var T = JSON.parse($('#wg-i18n').textContent);
  function store(k, v) { try { localStorage.setItem(k, v); } catch (e) { } }
  function read(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function track(n, p) { try { if (window.gtag) window.gtag('event', n, p || {}); } catch (e) { } }
  window.wgTrack = track;
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  // Theme
  $('.theme').addEventListener('click', function () {
    var t = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', t); store('wg-theme', t);
  });
  // Year in the footer (the HTML already holds the build year)
  d.querySelectorAll('.wg-year').forEach(function (e) { var y = new Date().getFullYear(); if (y > +e.textContent) e.textContent = y; });

  // Menus
  var menu = $('.menu'), panel = $('.mobile');
  function setMenu(on) { panel.classList.toggle('open', on); menu.setAttribute('aria-expanded', on); d.body.style.overflow = on ? 'hidden' : ''; }
  menu.addEventListener('click', function () { setMenu(!panel.classList.contains('open')); });
  d.addEventListener('click', function (e) { d.querySelectorAll('.drop[open]').forEach(function (x) { if (!x.contains(e.target)) x.open = false; }); });
  d.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    if (panel.classList.contains('open')) { setMenu(false); menu.focus(); }
    d.querySelectorAll('.drop[open]').forEach(function (x) { x.open = false; $('summary', x).focus(); });
  });

  // Search
  var dlg = $('#search'), q = $('#q'), hits = $('.hits'), index = null;
  function norm(s) { return s.toLowerCase().replace(/[^\p{L}\p{M}\p{N}]+/gu, ''); }
  function draw() {
    if (!index) return;
    var words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean).map(norm);
    var r = index.filter(function (x) { return words.every(function (w) { return x.k.indexOf(w) >= 0; }); }).slice(0, 12);
    hits.innerHTML = r.length ? r.map(function (x) { return '<li><a href="' + esc(x.u) + '"><span>' + esc(x.t) + '</span><small>' + esc(x.s) + '</small></a></li>'; }).join('') : '<li class="note">' + esc(T.none) + '</li>';
  }
  function openSearch() {
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', '');
    q.focus();
    if (index) return draw();
    fetch(dlg.getAttribute('data-src')).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) { index = j; draw(); })
      .catch(function () { hits.innerHTML = '<li class="note">' + esc(T.offline) + '</li>'; });
  }
  d.querySelectorAll('[data-search]').forEach(function (b) { b.addEventListener('click', openSearch); });
  q.addEventListener('input', draw);
  q.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); var a = $('a', hits); if (a) location.href = a.href; } });
  d.querySelectorAll('dialog').forEach(function (x) { x.addEventListener('click', function (e) { if (e.target === x || e.target.closest('[data-close]')) x.close(); }); });
  d.addEventListener('keydown', function (e) { if (e.key === '/' && !/INPUT|SELECT|TEXTAREA/.test(e.target.tagName) && !dlg.open) { e.preventDefault(); openSearch(); } });

  // Links to manufacturers
  d.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('a[data-oem]'); if (a) track('outbound_oem', { link_url: a.href }); });

  // Share kit
  var blk = $('.share-block'), fab = $('.fab'), sheet = $('#sheet');
  if (blk && fab) {
    var canon = $('link[rel="canonical"]').href, h1 = $('h1').textContent.replace(/\s+/g, ' ').trim(), native = !!navigator.share, coarse = matchMedia('(pointer: coarse)').matches;
    var link = function (s) { return canon + '?utm_source=' + s + '&utm_medium=share&utm_campaign=page_share'; };
    var text = function () { var p = $('[data-share]'), t = p && p.textContent.replace(/\s+/g, ' ').trim(); return h1 + (t ? '\n' + t : ''); };
    var toast = function (m) { var t = $('.toast'); t.textContent = m; t.classList.add('on'); setTimeout(function () { t.classList.remove('on'); }, 2200); };
    var go = function (ch) {
      var t = text(), e = encodeURIComponent, u;
      track('share', { method: ch, content_type: root.getAttribute('data-kind'), item_id: location.pathname });
      if (ch === 'native') return navigator.share({ title: d.title, text: t, url: link('native') }).catch(function () { });
      if (ch === 'copy') {
        var s = t + '\n' + link('copy');
        return navigator.clipboard ? navigator.clipboard.writeText(s).then(function () { toast(T.copied); }, function () { window.prompt(T.copy, s); }) : window.prompt(T.copy, s);
      }
      u = { wa: 'https://wa.me/?text=' + e(t + '\n' + link('whatsapp')), tg: 'https://t.me/share/url?url=' + e(link('telegram')) + '&text=' + e(t),
        fb: 'https://www.facebook.com/sharer/sharer.php?u=' + e(link('facebook')), x: 'https://twitter.com/intent/tweet?text=' + e(t) + '&url=' + e(link('x')),
        li: 'https://www.linkedin.com/sharing/share-offsite/?url=' + e(link('linkedin')), mail: 'mailto:?subject=' + e(h1) + '&body=' + e(t + '\n' + link('email')) }[ch];
      if (ch === 'mail') location.href = u; else window.open(u, '_blank', 'noopener');
    };
    if (native) d.querySelectorAll('[data-ch="native"]').forEach(function (b) { b.hidden = false; });
    d.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('[data-ch]'); if (b) { go(b.getAttribute('data-ch')); if (sheet.open) sheet.close(); } });
    fab.addEventListener('click', function () { if (native && coarse) return go('native'); $('.prev', sheet).textContent = text(); sheet.showModal(); track('share_open', { item_id: location.pathname }); });
    var ready = false, near = {}, show = function () { fab.classList.toggle('on', ready && !near.b && !near.f); };
    addEventListener('scroll', function () { if (!ready && scrollY > 240) { ready = true; show(); } }, { passive: true });
    setTimeout(function () { ready = true; show(); }, 6000);
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (en) { en.forEach(function (x) { near[x.target === blk ? 'b' : 'f'] = x.isIntersecting; }); show(); });
      io.observe(blk); io.observe($('.foot'));
    }
    if ($('script[src*="adsbygoogle"]')) setInterval(function () {
      var a = $('ins.adsbygoogle[data-anchor-status="displayed"]'), r = a && a.getBoundingClientRect();
      root.style.setProperty('--lift', (r && r.height && r.top > innerHeight / 2 ? Math.max(0, innerHeight - r.top) : 0) + 'px');
    }, 1500);
  }

  // Install: the button sits in the theme button's slot on phones, so the bar never moves
  var inst = $('.install'), ev = null;
  addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); ev = e; inst.hidden = false; });
  inst.addEventListener('click', function () { if (!ev) return; ev.prompt(); ev.userChoice.then(function (r) { track('pwa_prompt_result', { outcome: r.outcome }); ev = null; inst.hidden = true; }); });
  // iPhone and iPad have no install prompt, so the button explains the two taps
  var ios = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  if (ios && !read('wg-ios') && !navigator.standalone && !matchMedia('(display-mode: standalone)').matches) {
    inst.hidden = false;
    inst.addEventListener('click', function () {
      var x = $('#ios');
      if (!x) {
        x = d.createElement('dialog'); x.id = 'ios'; x.setAttribute('aria-labelledby', 'iost');
        x.innerHTML = '<div class="sheet"><h2 id="iost" style="font-size:1.1rem">' + esc(T.ios_t) + '</h2><p>' + esc(T.ios_p) + '</p><button type="button" class="btn">' + esc(T.close) + '</button></div>';
        x.addEventListener('click', function (e) { if (e.target === x || e.target.closest('button')) x.close(); }); d.body.appendChild(x);
      }
      x.showModal(); track('pwa_ios_help'); store('wg-ios', '1'); inst.hidden = true;
    });
  }
  addEventListener('appinstalled', function () { inst.hidden = true; track('pwa_installed'); });
  if ('serviceWorker' in navigator) addEventListener('load', function () {
    // First visit: the photos loaded before the worker took over, so ask for them once more (from the browser cache) to save them
    if (!navigator.serviceWorker.controller) navigator.serviceWorker.addEventListener('controllerchange', function () { d.querySelectorAll('main img').forEach(function (i) { if (i.complete && i.currentSrc) fetch(i.currentSrc).catch(function () { }); }); }, { once: true });
    navigator.serviceWorker.register('/serviceWorker.js').catch(function () { });
  });
})();
