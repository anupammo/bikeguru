/* Wheelguru calculators and compare. Nothing typed here leaves the page. */
(function () {
  'use strict';
  var d = document, form = d.querySelector('[data-tool]'); if (!form) return;
  var kind = form.getAttribute('data-tool'), L = JSON.parse(d.getElementById('wg-tool').textContent), used = false;
  var inr = function (n) { return '₹' + Math.round(n).toLocaleString('en-IN'); };
  var val = function (n) { var v = parseFloat(form.elements[n].value); return isFinite(v) && v > 0 ? v : 0; };
  var out = function (k, v) { var e = d.querySelector('[data-out="' + k + '"]'); if (e) e.textContent = v; };
  var months = function (m) { m = Math.ceil(m); var y = Math.floor(m / 12), r = m % 12; return [y ? y + ' ' + (y > 1 ? L.years : L.year) : '', r ? r + ' ' + (r > 1 ? L.months : L.month) : ''].filter(Boolean).join(' '); };
  var calc = {
    emi: function () {
      var P = Math.max(0, val('price') - val('down')), i = val('rate') / 1200, n = Math.round(val('tenure')), fee = val('fee');
      var e = !n ? 0 : i ? P * i * Math.pow(1 + i, n) / (Math.pow(1 + i, n) - 1) : P / n;
      out('main', inr(e)); out('loan', inr(P)); out('interest', inr(Math.max(0, e * n - P))); out('total', inr(e * n + fee + Math.min(val('down'), val('price'))));
    },
    fuel: function () {
      var day = val('kmpl') ? val('km') / val('kmpl') * val('petrol') : 0, dm = val('days');
      out('main', inr(day * dm)); out('year', inr(day * dm * 12)); out('litres', (val('kmpl') ? val('km') * dm / val('kmpl') : 0).toFixed(1) + ' L'); out('perkm', '₹' + (val('kmpl') ? val('petrol') / val('kmpl') : 0).toFixed(2));
    },
    ev: function () {
      var km = val('km') * val('days'), p = val('kmpl') ? km / val('kmpl') * val('petrol') : 0, e = val('range') ? km / val('range') * val('battery') * 1.1 * val('tariff') : 0, s = p - e, gap = val('gap');
      out('petrol', inr(p)); out('electric', inr(e)); out('main', s > 0 ? inr(s) : '₹0'); out('year', s > 0 ? inr(s * 12) : '₹0');
      out('even', s <= 0 ? L.never : gap ? months(gap / s) : L.now);
    }
  };
  if (calc[kind]) {
    form.addEventListener('submit', function (e) { e.preventDefault(); });
    form.addEventListener('input', function () { calc[kind](); if (!used) { used = true; window.wgTrack && window.wgTrack('tool_calc', { tool: kind }); } });
    calc[kind]();
    return;
  }
  // Compare
  var body = d.querySelector('.cmp tbody'), M = L.models, a = form.elements.a, b = form.elements.b, qs = new URLSearchParams(location.search);
  if (M[qs.get('a')]) a.value = qs.get('a');
  if (M[qs.get('b')]) b.value = qs.get('b');
  var esc = function (s) { var e = d.createElement('i'); e.textContent = s; return e.innerHTML; };
  function draw() {
    var x = M[a.value], y = M[b.value];
    d.querySelector('[data-h="a"]').innerHTML = '<a href="' + esc(x.url) + '">' + esc(x.name) + '</a>';
    d.querySelector('[data-h="b"]').innerHTML = '<a href="' + esc(y.url) + '">' + esc(y.name) + '</a>';
    body.innerHTML = L.rows.map(function (r) { var m = x.v[r[0]], n = y.v[r[0]]; return !m && !n ? '' : '<tr><th scope="row">' + esc(r[1]) + '</th><td>' + esc(m || '–') + '</td><td>' + esc(n || '–') + '</td></tr>'; }).join('');
  }
  form.addEventListener('submit', function (e) { e.preventDefault(); });
  form.addEventListener('change', function () { draw(); history.replaceState(null, '', '?a=' + a.value + '&b=' + b.value); window.wgTrack && window.wgTrack('compare_used', { a: a.value, b: b.value }); });
  draw();
})();
