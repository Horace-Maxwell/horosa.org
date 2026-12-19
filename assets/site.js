/* horosa.org — first-party script, no network requests, no storage. */
(function () {
  'use strict';
  var I = JSON.parse(document.getElementById('i18n').textContent);
  var D2R = Math.PI / 180;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- astronomy (Meeus, low precision: Sun ~0.01°, Moon ~0.1°) ---------- */
  function jdNow() { return Date.now() / 86400000 + 2440587.5; }
  function norm(a) { a %= 360; return a < 0 ? a + 360 : a; }
  function sunLon(jd) {
    var T = (jd - 2451545) / 36525;
    var L0 = 280.46646 + 36000.76983 * T + 0.0003032 * T * T;
    var M = (357.52911 + 35999.05029 * T - 0.0001537 * T * T) * D2R;
    var C = (1.914602 - 0.004817 * T - 0.000014 * T * T) * Math.sin(M) + (0.019993 - 0.000101 * T) * Math.sin(2 * M) + 0.000289 * Math.sin(3 * M);
    var om = (125.04 - 1934.136 * T) * D2R;
    return norm(L0 + C - 0.00569 - 0.00478 * Math.sin(om));
  }
  function moonLon(jd) {
    var T = (jd - 2451545) / 36525;
    var L = 218.3164477 + 481267.88123421 * T;
    var D = (297.8501921 + 445267.1114034 * T) * D2R;
    var M = (357.5291092 + 35999.0502909 * T) * D2R;
    var Mp = (134.9633964 + 477198.8675055 * T) * D2R;
    var F = (93.2720950 + 483202.0175233 * T) * D2R;
    var s = Math.sin;
    return norm(L + 6.288774 * s(Mp) + 1.274027 * s(2 * D - Mp) + 0.658314 * s(2 * D) + 0.213618 * s(2 * Mp)
      - 0.185116 * s(M) - 0.114332 * s(2 * F) + 0.058793 * s(2 * D - 2 * Mp) + 0.057066 * s(2 * D - M - Mp)
      + 0.053322 * s(2 * D + Mp) + 0.045758 * s(2 * D - M) - 0.040923 * s(M - Mp) - 0.034720 * s(D) - 0.030383 * s(M + Mp));
  }
  /* first moment after jd when the Sun reaches longitude `target` */
  function whenSunAt(target, jd) {
    var t = jd + norm(target - sunLon(jd)) / 0.98565;
    for (var i = 0; i < 5; i++) {
      var d = norm(target - sunLon(t) + 180) - 180;
      t += d / 0.98565;
    }
    return t;
  }
  function jdToDate(jd) { return new Date((jd - 2440587.5) * 86400000); }

  /* ---------- dial ---------- */
  var box = document.getElementById('dial');
  if (box) buildDial(box);

  function el(tag, attrs, parent) {
    var n = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  /* screen angle: spring (0°) at left/east, summer (90°) on top/south, increasing clockwise — the Chinese layout with south up */
  function pt(lon, r) { var a = (180 - lon) * D2R; return [300 + r * Math.cos(a), 300 - r * Math.sin(a)]; }
  function arcPath(l0, l1, r0, r1) {
    var a = pt(l0, r1), b = pt(l1, r1), c = pt(l1, r0), d = pt(l0, r0);
    return 'M' + a + 'A' + r1 + ',' + r1 + ' 0 0 1 ' + b + 'L' + c + 'A' + r0 + ',' + r0 + ' 0 0 0 ' + d + 'Z';
  }
  function txt(parent, cls, lon, r, s) {
    var p = pt(lon, r);
    var t = el('text', { x: p[0].toFixed(1), y: p[1].toFixed(1), 'class': cls, 'text-anchor': 'middle', 'dominant-baseline': 'central' }, parent);
    t.textContent = s;
    return t;
  }

  function buildDial(svg) {
    var jd = jdNow();
    var sun = sunLon(jd), moon = moonLon(jd);
    var cur = Math.floor(sun / 15);
    var rings = el('g', { 'class': 'rings' }, svg);

    // 24 solar terms (outer)
    var R1 = 286, R2 = 248;
    for (var i = 0; i < 24; i++) {
      var g = el('g', { 'class': 'g-term' + (i === cur ? ' now' : ''), 'data-i': i }, rings);
      el('path', { d: arcPath(i * 15, i * 15 + 15, R2, R1), 'class': 'seg' }, g);
      var a = pt(i * 15, R2), b = pt(i * 15, R1);
      el('line', { x1: a[0], y1: a[1], x2: b[0], y2: b[1], 'class': 'tick minor' }, g);
      txt(g, 't-term', i * 15 + 7.5, (R1 + R2) / 2, I.terms[i]);
    }
    el('circle', { cx: 300, cy: 300, r: R1, 'class': 'ring strong' }, rings);
    el('circle', { cx: 300, cy: 300, r: R2, 'class': 'ring' }, rings);

    // zodiac (tropical, aligned with the terms: Aries 0° = Spring Equinox)
    var Z1 = 248, Z2 = 206;
    for (var d = 0; d < 360; d += 5) {
      var big = d % 30 === 0;
      var p1 = pt(d, Z1), p2 = pt(d, Z1 - (big ? Z1 - Z2 : 6));
      el('line', { x1: p1[0], y1: p1[1], x2: p2[0], y2: p2[1], 'class': big ? 'tick' : 'tick minor' }, rings);
    }
    var glyphs = ['♈', '♉', '♊', '♋', '♌', '♍', '♎', '♏', '♐', '♑', '♒', '♓'];
    for (var s = 0; s < 12; s++) txt(rings, 't-sign', s * 30 + 15, (Z1 + Z2) / 2 - 2, glyphs[s] + '︎');
    el('circle', { cx: 300, cy: 300, r: Z2, 'class': 'ring' }, rings);

    // twelve branches as solar-term months: 子 centred on the Winter Solstice (270°)
    var B1 = 206, B2 = 168;
    var br = '子丑寅卯辰巳午未申酉戌亥';
    for (var k = 0; k < 12; k++) {
      var c = 270 + 30 * k;
      var e1 = pt(c - 15, B1), e2 = pt(c - 15, B2);
      el('line', { x1: e1[0], y1: e1[1], x2: e2[0], y2: e2[1], 'class': 'tick minor' }, rings);
      txt(rings, 't-branch', c, (B1 + B2) / 2, br[k]);
    }
    el('circle', { cx: 300, cy: 300, r: B2, 'class': 'ring strong' }, rings);

    // Later Heaven trigrams by direction: Li south (top), Kan north, Zhen east (left), Dui west
    // dial angle: S=90 (top), SW=135, W=180, NW=225, N=270, NE=315, E=0 (left), SE=45
    // I.gua order: Li, Kun, Dui, Qian, Kan, Gen, Zhen, Xun
    var gua = [['☲', 90], ['☷', 135], ['☱', 180], ['☰', 225],
               ['☵', 270], ['☶', 315], ['☳', 0], ['☴', 45]];
    gua.forEach(function (g, n) {
      txt(rings, 't-gua', g[1], 128, g[0]);
      txt(rings, 't-guaname', g[1], 98, I.gua[n]);
    });
    el('circle', { cx: 300, cy: 300, r: 72, 'class': 'ring' }, rings);
    el('circle', { cx: 300, cy: 300, r: 40, 'class': 'center' }, rings);
    var core = el('text', { x: 300, y: 300, 'class': 't-branch', 'text-anchor': 'middle', 'dominant-baseline': 'central' }, rings);
    core.textContent = I.core;

    // Sun gnomon + Sun + Moon
    var mark = el('g', { 'class': 'marks' }, svg);
    var gn = el('line', { 'class': 'gnomon' }, mark);
    var halo = el('circle', { r: 15, 'class': 'sunhalo' }, mark);
    var sd = el('circle', { r: 8, 'class': 'sun' }, mark);
    var md = el('circle', { r: 5.5, 'class': 'moon' }, mark);
    function place(lonS) {
      var a = pt(lonS, 40), b = pt(lonS, R1 + 6), c = pt(lonS, 227);
      gn.setAttribute('x1', a[0]); gn.setAttribute('y1', a[1]); gn.setAttribute('x2', b[0]); gn.setAttribute('y2', b[1]);
      halo.setAttribute('cx', c[0]); halo.setAttribute('cy', c[1]);
      sd.setAttribute('cx', c[0]); sd.setAttribute('cy', c[1]);
    }
    var mp = pt(moon, 227);
    md.setAttribute('cx', mp[0]); md.setAttribute('cy', mp[1]);

    if (!reduce && !document.hidden && 'requestAnimationFrame' in window) {
      svg.classList.add('intro');
      var from = norm(sun - 120), t0 = null;
      md.style.opacity = 0;
      requestAnimationFrame(function step(ts) {
        if (t0 === null) t0 = ts;
        var k = Math.min(1, (ts - t0) / 1800), e = 1 - Math.pow(1 - k, 3);
        place(from + 120 * e);
        if (k < 1) requestAnimationFrame(step); else { md.style.transition = 'opacity .6s'; md.style.opacity = 1; }
      });
      // if frames stall (tab sent to background mid-animation), land on the true position anyway
      setTimeout(function () { place(sun); md.style.opacity = 1; }, 2600);
    } else place(sun);

    // caption
    var cap = document.getElementById('dialcap');
    var nextIdx = (cur + 1) % 24;
    var nextJd = whenSunAt(nextIdx * 15, jd);
    var now = new Date(), nd = jdToDate(nextJd);
    // calendar dates in the page's reference zone (Beijing time for Chinese, Japan time for Japanese, the visitor's own zone otherwise)
    var zone = I.tz ? { timeZone: I.tz } : {};
    function ymd(d) {
      var p = {};
      new Intl.DateTimeFormat('en-US', Object.assign({ year: 'numeric', month: 'numeric', day: 'numeric' }, zone))
        .formatToParts(d).forEach(function (x) { p[x.type] = +x.value; });
      return Date.UTC(p.year, p.month - 1, p.day);
    }
    var days = Math.round((ymd(nd) - ymd(now)) / 86400000);
    var df = new Intl.DateTimeFormat(I.locale, Object.assign({ month: 'long', day: 'numeric' }, zone));
    var dfy = new Intl.DateTimeFormat(I.locale, Object.assign({ year: 'numeric', month: 'long', day: 'numeric' }, zone));
    var elong = norm(moon - sun), phase = I.phases[Math.floor(norm(elong + 22.5) / 45) % 8];
    function fill(tpl, o) { return tpl.replace(/\{(\w+)\}/g, function (_, k) { return o[k]; }); }
    var nextName = I.termNames[nextIdx];
    var when = fill(I.when[Math.min(days, 2)], { next: nextName, date: df.format(nd), days: days });
    var line = fill(I.caption, {
      today: df.format(now), lon: sun.toFixed(1), term: I.termNames[cur], when: when, phase: phase
    });
    cap.innerHTML = line + '<span class="peek" aria-live="polite"></span>';
    var peek = cap.querySelector('.peek');
    svg.setAttribute('aria-label', cap.textContent);

    // hover a term: show when it next begins
    Array.prototype.forEach.call(svg.querySelectorAll('.g-term'), function (g) {
      var i = +g.getAttribute('data-i');
      g.addEventListener('mouseenter', function () {
        var when = jdToDate(whenSunAt(i * 15, jd));
        peek.textContent = fill(I.peek, { term: I.termNames[i], date: dfy.format(when), lon: i * 15 });
      });
      g.addEventListener('mouseleave', function () { peek.textContent = ''; });
    });
  }

  /* ---------- platform-aware primary button ---------- */
  var ua = navigator.userAgent || '';
  var touchMac = /Macintosh/.test(ua) && navigator.maxTouchPoints > 1; // iPadOS reports itself as a Mac
  var plat = (/iPhone|iPad|iPod|Android/i.test(ua) || touchMac) ? 'mobile'
    : /Windows/i.test(ua) ? 'win' : /Linux/i.test(ua) ? 'linux' : null;
  var primary = document.getElementById('primary-dl');
  var pick = plat === 'mobile' ? I.mobile : plat ? I.dl[plat] : null;
  if (pick && primary) {
    primary.href = pick.href;
    primary.querySelector('span').textContent = pick.label;
    primary.querySelector('small').textContent = pick.note;
  }

  /* ---------- screenshot tour ---------- */
  var tabs = document.querySelectorAll('.tabs [role=tab]');
  var shotImg = document.getElementById('shot-img'), shotSrc = document.getElementById('shot-src');
  var shotT = document.getElementById('shot-title'), shotC = document.getElementById('shot-cap'), shotN = document.getElementById('shot-n');
  function select(i, focus) {
    var b = tabs[i];
    Array.prototype.forEach.call(tabs, function (t) { t.setAttribute('aria-selected', 'false'); t.tabIndex = -1; });
    b.setAttribute('aria-selected', 'true'); b.tabIndex = 0;
    if (focus) b.focus();
    var base = b.getAttribute('data-base');
    shotSrc.srcset = base + '-dark.webp';
    shotImg.src = base + '-light.webp';
    shotImg.alt = b.getAttribute('data-title');
    shotT.textContent = b.getAttribute('data-title');
    shotC.textContent = b.getAttribute('data-cap');
    shotN.textContent = (i + 1) + ' / ' + tabs.length;
    document.getElementById('shot').setAttribute('aria-labelledby', b.id);
  }
  Array.prototype.forEach.call(tabs, function (b, i) {
    b.addEventListener('click', function () { select(i); });
    b.addEventListener('keydown', function (e) {
      var n = tabs.length, j = null;
      if (e.key === 'ArrowRight') j = (i + 1) % n;
      else if (e.key === 'ArrowLeft') j = (i - 1 + n) % n;
      else if (e.key === 'Home') j = 0;
      else if (e.key === 'End') j = n - 1;
      if (j !== null) { e.preventDefault(); select(j, true); }
    });
  });

  /* ---------- catalog expand / collapse all ---------- */
  var ex = document.getElementById('expand-all');
  if (ex) ex.addEventListener('click', function () {
    var mods = document.querySelectorAll('.mod');
    var open = ex.getAttribute('data-open') !== '1';
    Array.prototype.forEach.call(mods, function (m) { m.open = open; });
    ex.setAttribute('data-open', open ? '1' : '0');
    ex.textContent = open ? I.collapseAll : I.expandAll;
  });

  /* ---------- language hint (no storage: shown only when the browser language differs) ---------- */
  var hint = document.getElementById('hint');
  if (hint) {
    var langs = (navigator.languages || [navigator.language || '']).map(function (l) { return l.toLowerCase(); });
    var want = null;
    for (var i = 0; i < langs.length && !want; i++) {
      var l = langs[i];
      if (/^zh-(tw|hk|mo)|^zh-hant/.test(l)) want = 'hant';
      else if (/^zh/.test(l)) want = 'hans';
      else if (/^ja/.test(l)) want = 'ja';
      else if (/^en/.test(l)) want = 'en';
    }
    var offer = want && want !== I.lang && I.hints[want];
    if (offer) {
      hint.querySelector('a').href = offer.href;
      hint.querySelector('a').textContent = offer.text;
      hint.querySelector('a').setAttribute('lang', offer.lang);
      hint.hidden = false;
      hint.querySelector('button').addEventListener('click', function () { hint.hidden = true; });
    }
  }
})();
