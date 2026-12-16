/* ---- JVM Workbench · more things for the lesson stage: the stories of boot, cls, perf and dop ----
   The same rules, helpers and look as things-jvm.js. A name is in one things file only. */
(function () {
  'use strict';
  var D = window.IsoDiagram, G = D.geo, prism = D.prism, cyl = D.cyl;
  var INK = '#211e1b', SHADOW = '#6b5236';
  var n = function (v) { return Math.round(v * 100) / 100; };
  var P = function (p) { return n(p[0]) + ',' + n(p[1]); };
  var poly = function (a) { return 'M' + a.map(P).join(' L') + ' Z'; };
  // (x, y) moved u px along U (down-right), v px along V (up-right), z px up
  var Q = function (x, y, u, v, z) { return [x + u + v, y + u / 2 - v / 2 - (z || 0)]; };
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var NS = ' vector-effect="non-scaling-stroke"';
  var PAPER = { top: '#fdfaf5', side: '#e7ddd0' }, WOOD = { top: '#ecd2a6', side: '#d6ab72' }, DARK = { top: '#3d3947', side: '#2b2833' };
  var PEN = '#b79ce6';   // the colour of the pen, and of the packet "mine": the thing that moves is the pen
  // the left face (front, along U) of a prism at (x, y): local (a along U, z down from the top edge)
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  var onTop = function (x, y) { return 'matrix(1 .5 1 -.5 ' + n(x) + ' ' + n(y) + ')'; };
  // the green floor mark of an active thing, the same as in library.js (the page gives it the accent)
  function ring(x, fy, hu, hv) {
    return '<path d="' + poly([Q(x, fy, -hu, -hv), Q(x, fy, -hu, hv), Q(x, fy, hu, hv), Q(x, fy, hu, -hv)]) + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6" stroke-linejoin="round"/>';
  }
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }
  // a text that stays on its shape: wider than max, it first gets smaller (to 80%), then squeezes to fit
  function txt(x, y, t, size, o) {
    o = o || {}; t = String(t); var fit = '';
    if (o.max) {
      var w = (D.measure ? D.measure(t) : t.length * 6.3) / 10.5;
      if (w * size > o.max) { var s2 = Math.max(size * .8, o.max / w); y -= .35 * (size - s2); size = +n(s2); if (w * size > o.max + .05) fit = '" textLength="' + n(o.max) + '" lengthAdjust="spacingAndGlyphs'; }
    }
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="middle" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + INK + fit + '">' + esc(t) + '</text>';
  }

  // begin CoffeeMachine
  // CoffeeMachine: a large coffee machine on a stand. In this course: something that takes long to set up, such as an HTTP client, or a process that is warm.
  // o: on (true: a green lamp and steam), cups (0 to 2 cups under it), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre of the machine; floor at y + 50. Outline G.coffeeMachine(x, y).
  function CoffeeMachine(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 50, hu = 26, hv = 13, s = '', g, i, m = o.cups || 0;
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += prism(x, F - 16, hu, hv, 16, WOOD, { sdy: 4, sw: 1.5 });
    s += prism(x, y, hu - 2, hv - 2, 34, { top: '#f0796d', side: '#b84a40' }, { shadow: false, sw: 1.5 });
    g = '<rect x="-20" y="12" width="40" height="20" rx="2" fill="#3a2f3b" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><circle cx="-14" cy="6" r="3" fill="' + (o.on ? '#5fae72' : '#cdd5df') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/><circle cx="0" cy="6" r="3.6" fill="#fff" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M0,6 l1.6,-2" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M9,6 h9" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>';
    [-9, 9].forEach(function (q) { g += '<path d="M' + (q - 4) + ',12 h8 v3 h-2 v3 h-4 v-3 h-2 z" fill="#c9ced6" stroke="' + INK + '" stroke-width="1"' + NS + '/>'; });
    for (i = 0; i < m; i++) { var q = i ? 9 : -9; g += '<path d="M' + (q - 5) + ',23 h10 l-1.6,8 h-6.8 z" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>'; }
    s += '<g transform="' + onLeft(x, y, hv - 2) + '">' + g + '</g>';
    [-12, 0, 12].forEach(function (u) { var c = Q(x, y, u, 0); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 2) + '" rx="5.4" ry="3" fill="#fff" stroke="' + INK + '" stroke-width="1.1"/>'; });
    if (o.on) [-5, 5].forEach(function (d) { s += '<path d="M' + P([x + d, y - 6]) + ' q-4,-4 0,-7 q3,-3 0,-5" fill="none" stroke="#b9b2aa" stroke-width="2" stroke-linecap="round"/>'; });
    return wrapG('ido-coffeemachine', s, o);
  }
  G.coffeeMachine = function (x, y) { return { x: x, y: y, a: 40, t: 50, hu: 26, hv: 13 }; };
  // end CoffeeMachine

  // begin TeaSet
  // TeaSet: a teapot and cups on a small table. In this course: the answer that one customer gets.
  // o: cups (0 to 2), steam (default true), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 26. Outline G.teaSet(x, y).
  function TeaSet(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', m = o.cups == null ? 1 : o.cups, c;
    if (o.highlight) s += ring(x, y + 26, 28, 24);
    [[-17, 11], [-17, -11], [17, 11], [17, -11]].forEach(function (q) { var k = Q(x, y + 4, q[0], q[1]); s += prism(k[0], k[1], 2.2, 2.2, 22, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, 21, 15, 4, WOOD, { sdy: 4, sw: 1.5 });
    c = Q(x, y, -7, 3);
    s += '<path d="M' + P([c[0] + 10, c[1] - 6]) + ' l9,-9 l3,2 l-8,13 z" fill="#8fc3e6" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M' + P([c[0] - 10, c[1] - 15]) + ' q-11,2 -2,12" fill="none" stroke="' + INK + '" stroke-width="4.4"/><path d="M' + P([c[0] - 10, c[1] - 15]) + ' q-11,2 -2,12" fill="none" stroke="#8fc3e6" stroke-width="2"/>';
    s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 9) + '" rx="12.4" ry="10.6" fill="#a9d3ee" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 18) + '" rx="6.4" ry="2.8" fill="#d9ecf8" stroke="' + INK + '" stroke-width="1.2"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 22) + '" r="2.2" fill="#f0796d" stroke="' + INK + '" stroke-width="1"/>';
    [[10, -8], [15, 7]].slice(0, m).forEach(function (q) { var k = Q(x, y, q[0], q[1]); s += cyl(k[0], k[1] - 7, 5.4, 7, { top: '#b06a34', side: '#fff', round: '#f4f1ec' }, { sw: 1.2 }); if (o.steam !== false) s += '<path d="M' + P([k[0], k[1] - 12]) + ' q-3,-4 0,-7 q3,-4 0,-7" fill="none" stroke="#b9b2aa" stroke-width="1.7" stroke-linecap="round"/>'; });
    return wrapG('ido-teaset', s, o);
  }
  G.teaSet = function (x, y) { return { x: x, y: y, a: 34, t: 26, hu: 21, hv: 15 }; };
  // end TeaSet

  // begin FireEngine
  // FireEngine: a fire engine with a ladder on its roof. In this course: a program at each start, and what it has ready.
  // o: ladder (default true), lamp (true: the blue lamp shines), water (true: the tank is full, with a drop on the side), highlight, enter, dim.
  // It drives along U. (x, y) is the roof centre; floor at y + 40. Outline G.fireEngine(x, y).
  function FireEngine(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', c, R = { top: '#f0796d', side: '#c4443b' }, hv = 14;
    if (o.highlight) s += ring(x, F, 46, hv + 8);
    function wheel(u) { var k = Q(x, F - 6, u, -hv - 1); return '<ellipse cx="' + n(k[0]) + '" cy="' + n(k[1]) + '" rx="6.4" ry="7.4" fill="#2b2833" stroke="' + INK + '" stroke-width="1.3"/><ellipse cx="' + n(k[0]) + '" cy="' + n(k[1]) + '" rx="2.6" ry="3" fill="#c9ced6" stroke="' + INK + '" stroke-width="1"/>'; }
    c = Q(x, F - 6, -11, 0); s += prism(c[0], c[1] - 28, 28, hv, 28, R, { sdy: 10, sw: 1.5 });
    s += '<g transform="' + onLeft(c[0], c[1] - 28, hv) + '"><path d="M-28,18 h56" stroke="#fff" stroke-width="3"/><rect x="-23" y="4" width="13" height="10" fill="#c9ced6" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><rect x="-6" y="4" width="13" height="10" fill="#c9ced6" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><circle cx="17" cy="9" r="5" fill="' + (o.water ? '#7fb2d9' : '#fff') + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>' + (o.water ? '<path d="M17,5.6 q4,4.4 0,6.4 q-4,-2 0,-6.4 z" fill="#fff"/>' : '') + '</g>';
    var b = Q(x, F - 6, 30, 0); s += prism(b[0], b[1] - 25, 13, hv, 25, R, { shadow: false, sw: 1.5 });
    s += '<g transform="' + onLeft(b[0], b[1] - 25, hv) + '"><rect x="-9" y="4" width="17" height="10" rx="1.4" fill="#cfe6f5" stroke="' + INK + '" stroke-width="1.2"' + NS + '/></g><g transform="matrix(1 -.5 0 1 ' + n(b[0] + 13) + ' ' + n(b[1] - 25 + 6.5) + ')"><rect x="-11" y="4" width="22" height="10" rx="1.4" fill="#cfe6f5" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><circle cx="-9" cy="20" r="2.4" fill="#ffd45e" stroke="' + INK + '" stroke-width="1"' + NS + '/><circle cx="9" cy="20" r="2.4" fill="#ffd45e" stroke="' + INK + '" stroke-width="1"' + NS + '/></g>';
    s += wheel(-26) + wheel(2) + wheel(30);
    var l = Q(b[0], b[1] - 25, 0, 0); if (o.lamp) s += '<circle cx="' + n(l[0]) + '" cy="' + n(l[1] - 5) + '" r="13" fill="#7fb2ff" opacity=".35"/>'; s += cyl(l[0], l[1] - 6, 4.4, 6, { top: o.lamp ? '#7fb2ff' : '#b9c4d6', side: o.lamp ? '#3f7fe0' : '#8e94a1', round: o.lamp ? '#5d97f0' : '#a3abba' }, { sw: 1.2 });
    if (o.ladder !== false) {
      var A = Q(c[0], c[1] - 33, -32, -5), B = Q(c[0], c[1] - 33, 30, -5), C = Q(c[0], c[1] - 33, -32, 5), E = Q(c[0], c[1] - 33, 30, 5), i, d = 'M' + P(A) + ' L' + P(B) + ' M' + P(C) + ' L' + P(E);
      for (i = 0; i < 8; i++) { var q1 = Q(c[0], c[1] - 33, -28 + i * 8, -5), q2 = Q(c[0], c[1] - 33, -28 + i * 8, 5); d += ' M' + P(q1) + ' L' + P(q2); }
      s += '<path d="' + d + '" stroke="' + INK + '" stroke-width="4" stroke-linecap="round" fill="none"/><path d="' + d + '" stroke="#e6e9ef" stroke-width="2" stroke-linecap="round" fill="none"/>';
    }
    return wrapG('ido-fireengine', '<g transform="translate(' + P([x, F]) + ') scale(.84) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.fireEngine = function (x, y) { return { x: x, y: y + 6, a: 44, t: 34, hu: 35, hv: 13 }; };
  // end FireEngine

  // begin CoatHooks
  // CoatHooks: a wall with three hooks for the coats and helmets of a crew, and a box in front. In this course: classes that are ready to use (on the hooks), or not (in the box).
  // o: coats (0 to 3 coats that hang ready; the others are in the box), highlight, enter, dim.
  // Its face is along U. (x, y) is the top edge; floor at y + 52. Outline G.coatHooks(x, y).
  function CoatHooks(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 52, hu = 32, s = '', g = '', i, m = o.coats == null ? 3 : o.coats, c;
    if (o.highlight) s += ring(x, F, hu + 8, 18);
    s += prism(x, F - 4, hu, 8, 4, 'slab', { sdy: 3, sw: 1.2 }) + prism(x, y, hu, 2.5, 48, WOOD, { shadow: false, sw: 1.5 });
    for (i = 0; i < 3; i++) {
      var a = -20 + i * 20;
      g += '<path d="M' + a + ',6 v4" stroke="' + INK + '" stroke-width="2.4"' + NS + '/>';
      if (i < m) g += '<path d="M' + (a - 7) + ',17 q7,-5 14,0 l1.6,21 h-17.2 z" fill="#3f4f78" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"' + NS + '/><path d="M' + (a - 7.8) + ',28 h15.6" stroke="#ffd45e" stroke-width="3"/><path d="M' + a + ',15 v23" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M' + (a - 7) + ',13 q0,-9 7,-9 q7,0 7,9 z" fill="#ffd45e" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    }
    s += '<g transform="' + onLeft(x, y, 2.5) + '">' + g + '</g>';
    if (m < 3) { c = Q(x, F, 4, -16); s += prism(c[0], c[1] - 12, 15, 9, 12, { top: '#8a5a34', side: '#c79a57' }, { shadow: false, sw: 1.3 }); for (i = 0; i < 3 - m; i++) { var q = Q(c[0], c[1] - 13, -8 + i * 8, 0); s += '<path d="M' + P([q[0] - 6, q[1] + 2]) + ' q0,-9 6,-9 q6,0 6,9 z" fill="#ffd45e" stroke="' + INK + '" stroke-width="1.2"/>'; } }
    return wrapG('ido-coathooks', s, o);
  }
  G.coatHooks = function (x, y) { return { x: x, y: y, a: 42, t: 52, hu: 32, hv: 10 }; };
  // end CoatHooks

  // begin FireHouse
  // FireHouse: the small house of House, with a fire in it. In this course: the user who waits for the first answer.
  // o: fire (default true), highlight, enter, dim. (x, y) is as in House; floor at y + 34. Outline G.fireHouse(x, y).
  function FireHouse(o) {
    o = o || {}; var x = o.x, y = o.y, s = D.House({ x: x, y: y, highlight: o.highlight }), F = y + 34, f = function (a, b, k) { return '<g transform="translate(' + P([a, b]) + ') scale(' + k + ')"><path d="M0,0 q-11,-5 -7,-14 q2,3 4,3 q-2,-9 5,-14 q0,7 4,9 q2,-2 2,-4 q7,11 -2,20 z" fill="#f28c38" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M0,-1 q-5,-3 -2,-8 q2,1 3,-4 q5,6 2,11 z" fill="#ffd45e"/></g>'; };
    if (o.fire !== false) s += f(x + 4, y - 10, 1.15) + f(x + 22, y + 2, .9) + f(x - 14, y + 22, .8);
    return wrapG('ido-firehouse', '<g transform="translate(' + P([x, F]) + ') scale(.82) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.fireHouse = function (x, y) { return { x: x, y: y + 6, a: 40, t: 28, hu: 22, hv: 17 }; };
  // end FireHouse

  // begin StreetMap
  // StreetMap: a street plan on a stand, with a river and one bridge. In this course: the code in a JAR file.
  // o: closed (true: a red cross on the bridge), highlight, enter, dim. Its face is along U. (x, y) is the top edge; floor at y + 46. Outline G.streetMap(x, y).
  function StreetMap(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, s = '', g;
    if (o.highlight) s += ring(x, y + 46, hu + 7, 16);
    s += prism(x, y + 42, hu - 5, 8, 4, 'slab', { sdy: 3, sw: 1.2 }) + prism(x, y, hu, 2.5, 42, WOOD, { shadow: false, sw: 1.5 });
    g = '<rect x="-24" y="3" width="48" height="35" fill="#eef4e4" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M-24,24 q12,-7 24,-2 t24,-4 v7 q-12,6 -24,3 t-24,4 z" fill="#a9d3ee"/><path d="M-12,3 v35 M10,3 v35 M-24,12 h48 M-24,34 h48" stroke="#fff" stroke-width="4.4"/><path d="M-12,3 v35 M10,3 v35 M-24,12 h48 M-24,34 h48" stroke="#c9b48c" stroke-width="1.3"/>';
    [[-21, 5], [-7, 5], [0, 5], [15, 5], [-7, 14], [1, 14], [15, 13]].forEach(function (q, i) { g += '<rect x="' + q[0] + '" y="' + q[1] + '" width="5" height="4.4" fill="' + ['#f0796d', '#ffd45e', '#9db4c9'][i % 3] + '"/>'; });
    if (o.closed) g += '<path d="M4.6,19 l10.8,10.8 M15.4,19 l-10.8,10.8" stroke="' + INK + '" stroke-width="5.4" stroke-linecap="round"/><path d="M4.6,19 l10.8,10.8 M15.4,19 l-10.8,10.8" stroke="#e5534b" stroke-width="3.2" stroke-linecap="round"/>';
    s += '<g transform="' + onLeft(x, y, 2.5) + '">' + g + '</g>';
    return wrapG('ido-streetmap', s, o);
  }
  G.streetMap = function (x, y) { return { x: x, y: y, a: 30, t: 46, hu: 27, hv: 8 }; };
  // end StreetMap

  // begin ShopVan
  // ShopVan: a van with an open side: a counter, a seller and goods. In this course: a native image, which has only what the build put into it.
  // o: goods (0 to 4), open (default true: the side is open), seller (default true), shirt, skin, hair, highlight, enter, dim.
  // It stands along U. (x, y) is the roof centre; floor at y + 44. Outline G.shopVan(x, y).
  function ShopVan(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 44, s = '', c, b, hv = 15, B = { top: '#bfe3cd', side: '#5fae86' }, m = o.goods == null ? 4 : o.goods, g, i;
    if (o.highlight) s += ring(x, F, 43, hv + 10);
    c = Q(x, F - 6, -8, 0); s += prism(c[0], c[1] - 38, 28, hv, 38, B, { sdy: 9, sw: 1.5 });
    g = '<path d="M-28,30 h56" stroke="#fff" stroke-width="2.6"/>';
    if (o.open !== false) {
      g += '<rect x="-23" y="5" width="44" height="20" fill="#3a2f3b" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
      if (o.seller !== false) g += '<path d="M9,25 v-6 q0,-3.4 5,-3.4 q5,0 5,3.4 v6 z" fill="' + (o.shirt || '#f2a65a') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/><circle cx="14" cy="11.4" r="4.2" fill="' + (o.skin || '#f1c9a5') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M9.6,10.8 q0,-5 4.4,-5 q4.4,0 4.4,5 q-4,-2.6 -8.8,0 z" fill="' + (o.hair || '#7a4a24') + '"/>';
      for (i = 0; i < m; i++) g += ['<rect x="-21" y="15" width="6" height="10" fill="#f0796d"/>', '<circle cx="-10" cy="21" r="4" fill="#ffd45e"/>', '<rect x="-4.6" y="17" width="5" height="8" fill="#8fc3e6"/>', '<path d="M2,25 l2.6,-9 l2.6,9 z" fill="#bfe3b4"/>'][i].replace('/>', ' stroke="' + INK + '" stroke-width=".9"' + NS + '/>');
    } else g += '<rect x="-23" y="5" width="44" height="20" fill="#cfe9da" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M-23,10 h44 M-23,15 h44 M-23,20 h44" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1"' + NS + '/>';
    s += '<g transform="' + onLeft(c[0], c[1] - 38, hv) + '">' + g + '</g>';
    b = Q(x, F - 6, 30, 0); s += prism(b[0], b[1] - 24, 10, hv, 24, B, { shadow: false, sw: 1.5 });
    s += '<g transform="' + onLeft(b[0], b[1] - 24, hv) + '"><rect x="-7" y="3.6" width="13" height="9" rx="1.2" fill="#cfe6f5" stroke="' + INK + '" stroke-width="1.1"' + NS + '/></g><g transform="matrix(1 -.5 0 1 ' + n(b[0] + 10) + ' ' + n(b[1] - 24 + 5) + ')"><rect x="-12" y="3.6" width="24" height="10" rx="1.4" fill="#cfe6f5" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><circle cx="-10" cy="19" r="2.3" fill="#ffd45e" stroke="' + INK + '" stroke-width="1"' + NS + '/><circle cx="10" cy="19" r="2.3" fill="#ffd45e" stroke="' + INK + '" stroke-width="1"' + NS + '/></g>';
    [-24, 24].forEach(function (u) { var k = Q(x, F - 6, u, -hv - 1); s += '<ellipse cx="' + n(k[0]) + '" cy="' + n(k[1]) + '" rx="6" ry="7" fill="#2b2833" stroke="' + INK + '" stroke-width="1.3"/><ellipse cx="' + n(k[0]) + '" cy="' + n(k[1]) + '" rx="2.4" ry="2.8" fill="#c9ced6" stroke="' + INK + '" stroke-width="1"/>'; });
    if (o.open !== false) { var a1 = Q(c[0], c[1] - 35, -24, -hv), a2 = Q(c[0], c[1] - 35, 22, -hv), a3 = Q(c[0], c[1] - 41, 22, -hv - 12), a4 = Q(c[0], c[1] - 41, -24, -hv - 12), C = ['#f0796d', '#fffaf0']; for (i = 0; i < 6; i++) { var f = function (p, q, t) { return [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]; }; s += '<path d="' + poly([f(a1, a2, i / 6), f(a1, a2, (i + 1) / 6), f(a4, a3, (i + 1) / 6), f(a4, a3, i / 6)]) + '" fill="' + C[i % 2] + '" stroke="' + INK + '" stroke-width="1" stroke-linejoin="round"/>'; } }
    return wrapG('ido-shopvan', '<g transform="translate(' + P([x, F]) + ') scale(0.84) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.shopVan = function (x, y) { return { x: x, y: y + 7, a: 42, t: 37, hu: 31, hv: 14 }; };
  // end ShopVan

  // begin Factory
  // Factory: a small factory with a saw roof and a chimney. In this course: the build, which makes a finished program.
  // o: run (default true: smoke), highlight, enter, dim. Its front is along U. (x, y) is the top of the walls; floor at y + 34. Outline G.factory(x, y).
  function Factory(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, hu = 31, hv = 18, s = '', i, c, W = { top: '#d9a58b', side: '#b5674f' };
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    c = Q(x, y, -20, 11); s += cyl(c[0], c[1] - 26, 5.4, 30, { top: '#3a2f3b', side: '#b5674f', round: '#c98a6b' }, { sw: 1.3 });
    if (o.run !== false) s += '<path d="M' + P([c[0], c[1] - 31]) + ' q-6,-5 1,-9 q7,-4 1,-9" fill="none" stroke="#a7a1a8" stroke-width="4" stroke-linecap="round"/>';
    s += prism(x, y, hu, hv, 34, W, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 3; i++) { var u0 = -hu + i * 2 * hu / 3, u1 = u0 + 2 * hu / 3, A = Q(x, y, u0, -hv), B = Q(x, y, u1, -hv), T = Q(x, y, u1, -hv, 13), A2 = Q(x, y, u0, hv), T2 = Q(x, y, u1, hv, 13), B2 = Q(x, y, u1, hv); s += '<path d="' + poly([A, T, T2, A2]) + '" fill="#e6e9ef" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="' + poly([A, B, T]) + '" fill="#c98a6b" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>' + '<path d="' + poly([B, T, T2, B2]) + '" fill="#8fb8d9" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>'; }
    s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="-26" y="12" width="24" height="22" fill="#5b4a55" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-26,17 h24 M-26,22 h24 M-26,27 h24" stroke="#fff" stroke-opacity=".3" stroke-width="1"/><rect x="5" y="12" width="8" height="8" fill="#ffe08a" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><rect x="17" y="12" width="8" height="8" fill="#ffe08a" stroke="' + INK + '" stroke-width="1.1"' + NS + '/></g>';
    return wrapG('ido-factory', '<g transform="translate(' + P([x, F]) + ') scale(0.82) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.factory = function (x, y) { return { x: x, y: y + 4, a: 62, t: 30, hu: 26, hv: 15 }; };
  // end Factory

  // begin Barn
  // Barn: a small red barn with a cow in its door. In this course: the user, who needs one thing from the program.
  // o: lit (true: the lamp in the barn is on), calf (true: a calf stands in front), highlight, enter, dim.
  // Its front is along U. (x, y) is the top of the walls; floor at y + 30. Outline G.barn(x, y).
  function Barn(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 30, hu = 25, hv = 18, s = '', g;
    if (o.highlight) s += ring(x, F, hu + 8, hv + 10);
    s += prism(x, y, hu, hv, 30, { top: '#e07a68', side: '#b84a40' }, { sdy: 4, sw: 1.5 });
    var A = Q(x, y, -hu - 3, -hv - 3), B = Q(x, y, hu + 3, -hv - 3), C = Q(x, y, hu + 3, 0, 19), D1 = Q(x, y, -hu - 3, 0, 19), E = Q(x, y, hu + 3, hv + 3);
    s += '<path d="' + poly([Q(x, y, hu, -hv), Q(x, y, hu, 0, 18), Q(x, y, hu, hv)]) + '" fill="#a5433a" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="' + poly([C, D1, Q(x, y, -hu - 3, hv + 3), E]) + '" fill="#5f6b80" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="' + poly([A, B, C, D1]) + '" fill="#8b98ad" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    g = '<path d="M-13,30 v-19 h26 v19 z" fill="' + (o.lit ? '#ffe08a' : '#2f2836') + '" stroke="#fff" stroke-width="2.4"/><path d="M-13,30 v-19 h26 v19" fill="none" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    g += '<path d="M-7,30 v-8 q7,-4 14,0 v8 z" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><ellipse cx="0" cy="19" rx="5" ry="5.6" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M-5,16 l-4,-1.4 M5,16 l4,-1.4" stroke="' + INK + '" stroke-width="2.2" stroke-linecap="round"/><path d="M-5,17 q0,-4 4,-4 v5 z" fill="#4a4048"/><ellipse cx="0" cy="22" rx="3.8" ry="2.6" fill="#f3b6ae" stroke="' + INK + '" stroke-width=".9"' + NS + '/><circle cx="-2" cy="18" r=".9" fill="' + INK + '"/><circle cx="2" cy="18" r=".9" fill="' + INK + '"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.calf) { var k = Q(x, F, 6, -30); s += '<g transform="translate(' + P(k) + ')"><path d="M-8,0 v-8 M-4,1 v-8 M4,2 v-8 M8,1 v-8" stroke="' + INK + '" stroke-width="3.4" stroke-linecap="round"/><path d="M-8,0 v-8 M-4,1 v-8 M4,2 v-8 M8,1 v-8" stroke="#e9c9a4" stroke-width="1.6" stroke-linecap="round"/><rect x="-11" y="-16" width="21" height="10" rx="5" fill="#e9c9a4" stroke="' + INK + '" stroke-width="1.3"/><circle cx="-13" cy="-17" r="5" fill="#e9c9a4" stroke="' + INK + '" stroke-width="1.3"/><path d="M-9,-21 l4,-2" stroke="' + INK + '" stroke-width="2.4" stroke-linecap="round"/><ellipse cx="-16" cy="-15.4" rx="2.6" ry="2" fill="#f3b6ae" stroke="' + INK + '" stroke-width=".9"/><circle cx="-13" cy="-18.4" r=".9" fill="' + INK + '"/></g>'; }
    return wrapG('ido-barn', '<g transform="translate(' + P([x, F]) + ') scale(0.84) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.barn = function (x, y) { return { x: x, y: y + 5, a: 40, t: 25, hu: 22, hv: 16 }; };
  // end Barn

  // begin OldCamera
  // OldCamera: an old camera on three legs. In this course: the tool that saves a full process, a checkpoint.
  // o: flash (true: the light of the click), highlight, enter, dim. It looks along U. (x, y) is the top of the box; floor at y + 54. Outline G.oldCamera(x, y).
  function OldCamera(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 54, s = '', c;
    if (o.highlight) s += ring(x, F, 24, 24);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="20" ry="9" fill="' + SHADOW + '" opacity=".18"/>';
    [[0, -8], [-19, 4], [19, 6]].forEach(function (q) { var d = 'M' + P([x, y + 22]) + ' L' + P([x + q[0], F + q[1] - 2]); s += '<path d="' + d + '" stroke="' + INK + '" stroke-width="5" stroke-linecap="round"/><path d="' + d + '" stroke="#c79a57" stroke-width="2.6" stroke-linecap="round"/>'; });
    s += prism(x, y + 20, 10, 9, 3, WOOD, { shadow: false, sw: 1.2 });
    c = Q(x, y, -7, 0); s += prism(c[0], c[1], 8, 13, 22, WOOD, { shadow: false, sw: 1.4 });
    [0, 1, 2].forEach(function (i) { var k = Q(x, y + 3, 3 + i * 4, 0); s += prism(k[0], k[1], 2, 11 - i, 16 - i, { top: '#6b4a5a', side: '#3a2f3b' }, { shadow: false, sw: 1 }); });
    c = Q(x, y + 4, 15, 0); s += prism(c[0], c[1], 2.4, 9, 14, WOOD, { shadow: false, sw: 1.2 });
    c = Q(x, y + 4, 18, 0); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] + 7) + '" rx="5.6" ry="6.6" fill="#3a2f3b" stroke="' + INK + '" stroke-width="1.3"/><ellipse cx="' + n(c[0] + .8) + '" cy="' + n(c[1] + 7.4) + '" rx="3.2" ry="4" fill="#8fc3e6" stroke="' + INK + '" stroke-width="1"/>';
    if (o.flash) { c = Q(x, y + 4, 30, 0); for (var i = 0; i < 8; i++) { var t = Math.PI * i / 4 + .2; s += '<path d="M' + P([c[0] + Math.cos(t) * 7, c[1] + Math.sin(t) * 6]) + ' L' + P([c[0] + Math.cos(t) * 13, c[1] + Math.sin(t) * 11]) + '" stroke="#e0a526" stroke-width="2.6" stroke-linecap="round"/>'; } s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="5" fill="#ffe08a" stroke="' + INK + '" stroke-width="1.1"/>'; }
    return wrapG('ido-oldcamera', s, o);
  }
  G.oldCamera = function (x, y) { return { x: x, y: y, a: 34, t: 54, hu: 14, hv: 12 }; };
  // end OldCamera

  // begin BigPhoto
  // BigPhoto: a large photo of a coffee bar on a stand. In this course: the saved memory of a process; each restore steps into it.
  // o: black (true: the photo failed), n (1 to 3: that many photos behind each other), highlight, enter, dim. Its face is along U. (x, y) is the top edge; floor at y + 48. Outline G.bigPhoto(x, y).
  function BigPhoto(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 25, s = '', m = o.n || 1, i;
    if (o.highlight) s += ring(x, y + 48, hu + 7, 12 + m * 5);
    for (i = m - 1; i >= 0; i--) {
      var c = Q(x, y, 0, (i - (m - 1) / 2) * 13), g;
      s += prism(c[0], c[1] + 44, hu - 4, 6, 4, 'slab', { sdy: 3, sw: 1.1 }) + prism(c[0], c[1], hu, 2, 44, { top: '#fff', side: '#d8dde6' }, { shadow: false, sw: 1.4 });
      g = '<rect x="-21" y="4" width="42" height="32" fill="' + (o.black ? '#2b2833' : '#cfe6f5') + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
      if (!o.black) g += '<rect x="-21" y="27" width="42" height="9" fill="#d6ab72"/><rect x="-16" y="13" width="17" height="14" fill="#f0796d" stroke="' + INK + '" stroke-width="1"' + NS + '/><rect x="-13" y="18" width="11" height="7" fill="#3a2f3b"/><circle cx="10" cy="14" r="4" fill="#f1c9a5" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M4,27 v-5 q0,-4 6,-4 q6,0 6,4 v5 z" fill="#b79ce6" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
      s += '<g transform="' + onLeft(c[0], c[1], 2) + '">' + g + '</g>';
    }
    return wrapG('ido-bigphoto', s, o);
  }
  G.bigPhoto = function (x, y) { return { x: x, y: y, a: 32, t: 48, hu: 25, hv: 9 }; };
  // end BigPhoto

  // begin CrownStand
  // CrownStand: a crown on a red cushion on a stand. In this course: a class of the program, which some step makes ready.
  // o: stones (default true: it has its stones, so it is ready), broken (true: it is in two parts, with a red tag), paper (true: a false crown), small (true: it is too small), n (2: two equal crowns), empty (true: only the cushion), highlight, enter, dim.
  // (x, y) is the top-face centre of the stand; floor at y + 34. Outline G.crownStand(x, y).
  function CrownStand(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, s = '', hu = o.n === 2 ? 27 : 17, hv = 15;
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 34, { top: '#f4f1ec', side: '#cfc5d8' }, { sdy: 4, sw: 1.5 }) + prism(x, y - 5, hu - 4, hv - 4, 5, { top: '#e5534b', side: '#a5352f' }, { shadow: false, sw: 1.3 });
    function crown(a, b, k) {
      var gold = o.paper ? '#f1ead8' : '#f5c542', d = o.paper ? '#d8cdb2' : '#d79a1e', g = '';
      g += '<path d="M-12,0 L-14,-15 L-7,-8 L0,-19 L7,-8 L14,-15 L12,0 A12,4.4 0 0 1 -12,0 Z" fill="' + gold + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M-12,-1 A12,4.4 0 0 0 12,-1 L12,3 A12,4.4 0 0 1 -12,3 Z" fill="' + d + '" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
      if (o.stones !== false && !o.paper) g += '<circle cx="-14" cy="-16" r="2.6" fill="#e5534b" stroke="' + INK + '" stroke-width="1"/><circle cx="0" cy="-20" r="3" fill="#5d8fc7" stroke="' + INK + '" stroke-width="1"/><circle cx="14" cy="-16" r="2.6" fill="#5fae72" stroke="' + INK + '" stroke-width="1"/>';
      if (o.broken) g = '<g transform="rotate(-24) translate(-5,2)"><path d="M-9,0 L-11,-14 L-4,-7 L1,-15 L-1,-8 L2,-4 L-1,2 Z" fill="' + gold + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/></g><g transform="rotate(30) translate(6,-4)"><path d="M9,0 L11,-14 L4,-7 L0,-12 L2,-6 L-1,-2 L2,3 Z" fill="' + gold + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/></g><path d="M12,2 l14,4 l-2,9 l-14,-4 z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
      return '<g transform="translate(' + P([a, b]) + ') scale(' + (o.small ? .6 : k) + ')">' + g + '</g>';
    }
    if (!o.empty) { if (o.n === 2) { var a = Q(x, y - 8, -12, 0), b = Q(x, y - 8, 13, 0); s += crown(a[0], a[1], .78) + crown(b[0], b[1], .78); } else s += crown(x, y - 8, 1.1); }
    return wrapG('ido-crownstand', s, o);
  }
  G.crownStand = function (x, y) { return { x: x, y: y - 4, a: 56, t: 38, hu: 18, hv: 15 }; };
  // end CrownStand

  // begin KingActor
  // KingActor: a person in the red robe of a king. In this course: the code that needs a class to go on.
  // o: crown ('ok' | 'small' | none), sad, skin, hair, face, highlight, enter, dim. (x, y) is as in Person; floor at y + 40. Outline G.kingActor(x, y).
  function KingActor(o) {
    o = o || {}; var x = o.x, y = o.y, f = o.face === 'right' ? 1 : -1, s, hy = y - 15;
    s = D.Person({ x: x, y: y, shirt: 'purple', skin: o.skin || 'mid', hair: o.hair || '#8d8790', face: o.face || 'left', sad: o.sad, hold: 'none', highlight: o.highlight });
    s += '<path d="M' + P([x - 10, y - 2]) + ' q10,8 20,0 l6,36 q-16,8 -32,0 z" fill="#c4443b" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M' + P([x - 2.4, y + 2]) + ' l-2,34 h8.8 l-2,-34 z" fill="#fff" stroke="' + INK + '" stroke-width="1"/><path d="M' + P([x - 12, y - 1]) + ' q12,10 24,0 q0,6 -12,8 q-12,-2 -12,-8 z" fill="#fff" stroke="' + INK + '" stroke-width="1.2"/>';
    if (o.crown) { var k = o.crown === 'small' ? .42 : .74; s += '<g transform="translate(' + P([x + f * .6, hy - 3]) + ') scale(' + k + ')"><path d="M-12,0 L-14,-14 L-7,-7 L0,-18 L7,-7 L14,-14 L12,0 A12,4 0 0 1 -12,0 Z" fill="#f5c542" stroke="' + INK + '" stroke-width="1.8" stroke-linejoin="round"/><circle cx="0" cy="-19" r="3" fill="#5d8fc7" stroke="' + INK + '" stroke-width="1.3"/></g>'; }
    return wrapG('ido-kingactor', s, o);
  }
  G.kingActor = function (x, y) { return { x: x, y: y, a: 24, t: 41 }; };
  // end KingActor

  // begin PuppetStage
  // PuppetStage: a small puppet theatre with a red roof. In this course: the result of a method that the user sees.
  // o: moon (0: none, 1: it is half up, 2: high), sun (true), dragon (true: a green dragon on two strings), open (default true), highlight, enter, dim.
  // (x, y) is the top-face centre of the roof; its face is along U; floor at y + 58. Outline G.puppetStage(x, y).
  function PuppetStage(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 58, hu = 32, hv = 11, s = '', c, g, night = o.moon && !o.sun;
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += prism(x, y + 2, hu, hv, 56, { top: '#e5534b', side: '#b5403a' }, { sdy: 4, sw: 1.5 });
    g = '<rect x="' + (-hu + 6) + '" y="9" width="' + (2 * hu - 12) + '" height="32" fill="' + (night ? '#3c4f86' : '#bfe0f5') + '" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><path d="M' + (-hu + 6) + ',41 v-5 q8,-6 16,-1 q10,-7 18,-1 q8,-5 18,1 v6 z" fill="#7fb98a"/>';
    if (o.sun) g += '<circle cx="-12" cy="19" r="6" fill="#ffd24a" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    if (o.moon) { var my = o.moon === 1 ? 24 : 18; g += '<path d="M13,' + (my - 8) + ' a8,8 0 1 0 5,13 a7,7 0 0 1 -5,-13 z" fill="#fff6c9" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>'; }
    if (o.dragon) g += '<g transform="translate(-5,1)"><path d="M-8,9 V27 M4,9 V29" stroke="' + INK + '" stroke-width=".8"' + NS + '/><path d="M-17,30 l3,-5 h8 l2,4 l8,0 l8,-5 l-3,9 l-6,4 h-12 l-3,-4 z" fill="#5fae72" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"' + NS + '/><circle cx="-11" cy="28" r="1.1" fill="' + INK + '"/></g>';
    if (o.open === false) g += '<rect x="' + (-hu + 6) + '" y="9" width="' + (2 * hu - 12) + '" height="32" fill="#c4443b" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-16,9 v32 M-6,9 v32 M6,9 v32 M16,9 v32" stroke="#7d211c" stroke-width="1.2"/>';
    else g += '<path d="M' + (-hu + 6) + ',9 h9 q-1,16 -9,22 z M' + (hu - 6) + ',9 h-9 q1,16 9,22 z" fill="#f0796d" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"' + NS + '/>';
    g += '<path d="M' + (-hu + 3) + ',5 h' + (2 * hu - 6) + ' v5 q-4.2,5 -8.3,0 q-4.2,5 -8.3,0 q-4.2,5 -8.3,0 q-4.2,5 -8.3,0 q-4.2,5 -8.3,0 q-4.2,5 -8.3,0 q-4,5 -8.2,0 z" fill="#f5c542" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y + 2, hv) + '">' + g + '</g>';
    return wrapG('ido-puppetstage', s, o);
  }
  G.puppetStage = function (x, y) { return { x: x, y: y, a: 46, t: 58, hu: 32, hv: 11 }; };
  // end PuppetStage

  // begin CueDesk
  // CueDesk: a person behind a small desk, with a pile of cards on it. In this course: an instruction, the operand stack and its slots.
  // o: cards (0 to 4), shirt, skin, hair, bun, glasses, face, highlight, enter, dim. (x, y) is the top-face centre of the desk; floor at y + 26. Outline G.cueDesk(x, y).
  function CueDesk(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, m = o.cards == null ? 2 : o.cards;
    if (o.highlight) s += ring(x, F, 38, 23);
    c = Q(x, y, 3, 27); s += D.Person({ x: c[0], y: c[1] - 13, shirt: o.shirt || 'yellow', skin: o.skin || 'light', hair: o.hair, bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    s += prism(x, y, 31, 16, 26, { top: '#fff', side: '#c79a57' }, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, 16) + '">'; [-19, 0, 19].forEach(function (u) { s += '<rect x="' + (u - 7) + '" y="6" width="14" height="13" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M' + (u - 4) + ',10 h8 M' + (u - 4) + ',14 h5" stroke="#8d8790" stroke-width="1.3"/>'; }); s += '</g>';
    for (i = 0; i < m; i++) { c = Q(x, y - 4 - i * 5, 2, -1); s += prism(c[0], c[1], 10, 8, 4, i % 2 ? { top: '#fff', side: '#d8dde6' } : { top: '#f5c542', side: '#c99a24' }, { shadow: false, sw: 1.2 }); }
    return wrapG('ido-cuedesk', s, o);
  }
  G.cueDesk = function (x, y) { return { x: x, y: y, a: 46, t: 26, hu: 32, hv: 17 }; };
  // end CueDesk

  // begin PuppetMan
  // PuppetMan: a person with a puppet on strings in front. In this course: the method that a call reaches.
  // o: puppet ('dragon' | 'moon' | none), shirt, skin, hair, glasses, face, sad, highlight, enter, dim. (x, y) is as in Person; floor at y + 40. Outline G.puppetMan(x, y).
  function PuppetMan(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', a = x - 20;
    s = D.Person({ x: x, y: y, shirt: o.shirt || 'green', skin: o.skin || 'deep', hair: o.hair, glasses: o.glasses, face: o.face || 'left', sad: o.sad, hold: 'none', highlight: o.highlight });
    s += '<path d="M' + P([x - 7, y + 7]) + ' L' + P([a + 3, y + 5]) + '" stroke="' + INK + '" stroke-width="6" stroke-linecap="round"/><path d="M' + P([x - 7, y + 7]) + ' L' + P([a + 3, y + 5]) + '" stroke="#f1c9a5" stroke-width="3.4" stroke-linecap="round"/>';
    s += '<path d="M' + P([a - 8, y + 5]) + ' L' + P([a + 8, y + 1]) + ' M' + P([a - 5, y + 0]) + ' L' + P([a + 5, y + 6]) + '" stroke="' + INK + '" stroke-width="3.4" stroke-linecap="round"/>';
    if (o.puppet) s += '<path d="M' + P([a - 7, y + 5]) + ' V' + n(y + 24) + ' M' + P([a + 7, y + 2]) + ' V' + n(y + 24) + '" stroke="' + INK + '" stroke-width="1"/>';
    if (o.puppet === 'moon') s += '<path transform="translate(' + P([a, y + 28]) + ')" d="M3,-9 a9,9 0 1 0 6,14 a8,8 0 0 1 -6,-14 z" fill="#fff6c9" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    if (o.puppet === 'dragon') s += '<path transform="translate(' + P([a + 2, y + 2]) + ')" d="M-16,28 l4,-6 h8 l2,4 l8,0 l7,-6 l-2,10 l-6,5 h-13 l-2,-4 z" fill="#5fae72" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    return wrapG('ido-puppetman', s, o);
  }
  G.puppetMan = function (x, y) { return { x: x, y: y, a: 24, t: 41 }; };
  // end PuppetMan

  // begin SoloStage
  // SoloStage: a small round stage with a child in a star dress. In this course: the user who waits for the first run of a line.
  // o: light (true: a lamp on a post lights the child; false: the lamp is off), sad, highlight, enter, dim. (x, y) is the outline top of a Person; floor at y + 46. Outline G.soloStage(x, y).
  function SoloStage(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', lx = x - 27;
    if (o.highlight) s += ring(x, F + 4, 28, 28);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F + 5) + '" rx="32" ry="15" fill="' + INK + '"/><path d="M' + P([x - 31, F - 2]) + ' v6 a31,14 0 0 0 62,0 v-6 z" fill="#c79a57" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(x) + '" cy="' + n(F - 2) + '" rx="31" ry="14" fill="' + (o.light ? '#fff0b8' : '#ecd2a6') + '" stroke="' + INK + '" stroke-width="1.4"/>';
    s += '<path d="M' + P([lx, F - 1]) + ' V' + n(y - 16) + '" stroke="' + INK + '" stroke-width="4.4" stroke-linecap="round"/><path d="M' + P([lx, F - 1]) + ' V' + n(y - 16) + '" stroke="#8d93a5" stroke-width="2" stroke-linecap="round"/>';
    if (o.light) s += '<path d="M' + P([lx + 8, y - 20]) + ' L' + P([x + 26, F - 10]) + ' L' + P([x - 12, F + 6]) + ' z" fill="#ffe08a" opacity=".55"/>';
    s += '<g transform="translate(' + P([lx, y - 18]) + ') rotate(38)"><rect x="-6" y="-6" width="15" height="12" rx="2" fill="#3a3f55" stroke="' + INK + '" stroke-width="1.5"/><rect x="8" y="-7" width="4" height="14" rx="1.5" fill="' + (o.light ? '#ffd24a' : '#8d93a5') + '" stroke="' + INK + '" stroke-width="1.2"/></g>';
    var k = .84, p = D.Person({ x: 0, y: 0, shirt: 'yellow', skin: 'mid', hair: '#3b2a20', bun: true, face: 'left', hold: 'none', sad: o.sad });
    s += '<g transform="translate(' + P([x + 2, y + 5]) + ') scale(' + k + ')">' + p + '<path d="M-8,10 h16 l8,20 q-16,7 -32,0 z" fill="#b79ce6" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M0,15 l1.7,3.6 3.9,.4 -2.9,2.6 .8,3.9 -3.5,-2 -3.5,2 .8,-3.9 -2.9,-2.6 3.9,-.4 z" fill="#ffd24a" stroke="' + INK + '" stroke-width=".8"/></g>';
    return wrapG('ido-solostage', s, o);
  }
  G.soloStage = function (x, y) { return { x: x, y: y, a: 50, t: 46, hu: 22, hv: 22 }; };
  // end SoloStage

  // begin LightDesk
  // LightDesk: a person behind a desk with sliders for the stage light. In this course: the thread that runs a line with invokedynamic.
  // o: slips (0 to 5 paper slips on the desk, one object each), on (0 to 5 lamps are lit), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre of the desk; floor at y + 26. Outline G.lightDesk(x, y).
  function LightDesk(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, g = '';
    if (o.highlight) s += ring(x, F, 40, 24);
    c = Q(x, y, 4, 28); s += D.Person({ x: c[0], y: c[1] - 13, shirt: o.shirt || 'blue', skin: o.skin || 'light', hair: o.hair, bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    s += prism(x, y, 33, 17, 26, { top: '#4a5070', side: '#2f3450' }, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 5; i++) { c = Q(x, y, -22 + i * 11, 0); var a = Q(x, y, -22 + i * 11, -9), b = Q(x, y, -22 + i * 11, 10), t = [.3, .7, .45, .8, .55][i], k = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; s += '<path d="M' + P(a) + ' L' + P(b) + '" stroke="#12162a" stroke-width="2.4" stroke-linecap="round"/>' + prism(k[0], k[1] - 2, 2.6, 1.8, 2.6, { top: '#f5c542', side: '#c99a24' }, { shadow: false, sw: .9 }); }
    g = ''; for (i = 0; i < 5; i++) g += '<circle cx="' + (-22 + i * 11) + '" cy="12" r="3.4" fill="' + (i < (o.on || 0) ? '#ffd24a' : '#6b7192') + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, 17) + '">' + g + '</g>';
    for (i = 0; i < (o.slips || 0); i++) { c = Q(x, y - 1 - i * 1.5, [-20, 10, -6, 20, 2][i], [4, -8, -6, 8, 6][i]); s += prism(c[0], c[1], 6, 5, 1, { top: '#fff', side: '#d8dde6' }, { shadow: false, sw: 1 }); }
    return wrapG('ido-lightdesk', s, o);
  }
  G.lightDesk = function (x, y) { return { x: x, y: y, a: 47, t: 26, hu: 34, hv: 18 }; };
  // end LightDesk

  // begin FilmCamera
  // FilmCamera: a film camera with two reels on three legs. In this course: the code that calls an interface.
  // o: on (true: a red lamp, it records), highlight, enter, dim. (x, y) is the top of the box; floor at y + 46. Outline G.filmCamera(x, y).
  function FilmCamera(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', c;
    if (o.highlight) s += ring(x, F, 24, 24);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="20" ry="9" fill="' + SHADOW + '" opacity=".18"/>';
    [[0, -8], [-18, 4], [18, 6]].forEach(function (q) { var d = 'M' + P([x, y + 16]) + ' L' + P([x + q[0], F + q[1] - 2]); s += '<path d="' + d + '" stroke="' + INK + '" stroke-width="4.6" stroke-linecap="round"/><path d="' + d + '" stroke="#8d93a5" stroke-width="2.2" stroke-linecap="round"/>'; });
    s += prism(x, y, 16, 8, 18, { top: '#6b7192', side: '#3a3f55' }, { shadow: false, sw: 1.5 });
    c = Q(x, y + 4, 19, 0); s += prism(c[0], c[1], 5, 5, 8, { top: '#4a5070', side: '#23273d' }, { shadow: false, sw: 1.2 });
    [[-8, 9], [8, 7.6]].forEach(function (q) { c = Q(x, y, q[0], 0); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - q[1]) + '" rx="' + (q[1] * .9) + '" ry="' + q[1] + '" fill="#4a5070" stroke="' + INK + '" stroke-width="1.5"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - q[1]) + '" rx="' + (q[1] * .42) + '" ry="' + (q[1] * .48) + '" fill="#cfd5e6" stroke="' + INK + '" stroke-width="1"/>'; });
    if (o.on) { c = Q(x, y + 7, 4, 8); s += '<circle cx="' + n(c[0] - 12) + '" cy="' + n(c[1] + 8) + '" r="2.8" fill="#e5534b" stroke="' + INK + '" stroke-width="1"/>'; }
    return wrapG('ido-filmcamera', s, o);
  }
  G.filmCamera = function (x, y) { return { x: x, y: y, a: 52, t: 46, hu: 15, hv: 14 }; };
  // end FilmCamera

  // begin MovieStar
  // MovieStar: an actor with a gold scarf and dark glasses. In this course: the target, or with a notebook the proxy in front of it.
  // o: note (true: holds a notebook), sad, skin, hair, face, highlight, enter, dim. (x, y) is as in Person; floor at y + 40. Outline G.movieStar(x, y).
  function MovieStar(o) {
    o = o || {}; var x = o.x, y = o.y, f = o.face === 'right' ? 1 : -1, hy = y - 13;
    var s = D.Person({ x: x, y: y, shirt: 'purple', skin: o.skin || 'mid', hair: o.hair || '#c98d3a', face: o.face || 'left', sad: o.sad, hold: 'none', highlight: o.highlight });
    s += '<path d="M' + P([x - 8, y - 2]) + ' q8,7 16,0 l1,5 q-9,6 -18,0 z" fill="#f5c542" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M' + P([x + f * 4 - 2.5, y + 4]) + ' h5 l1.5,14 h-7 z" fill="#f5c542" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    s += '<path d="M' + P([x + f * 3 - 8, hy - .5]) + ' h6 v2 q-3,4 -6,0 z M' + P([x + f * 3 + 1, hy - .5]) + ' h6 v2 q-3,4 -6,0 z M' + P([x + f * 3 - 3, hy]) + ' h5" fill="' + INK + '" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    if (o.note) s += '<g transform="translate(' + P([x + f * 12, y + 14]) + ') rotate(-8)"><rect x="-6.5" y="-8" width="13" height="16" rx="1.5" fill="#fff" stroke="' + INK + '" stroke-width="1.4"/><path d="M-3.5,-3 h7 M-3.5,1 h7 M-3.5,5 h4" stroke="#5d8fc7" stroke-width="1.3"/></g>';
    return wrapG('ido-moviestar', s, o);
  }
  G.movieStar = function (x, y) { return { x: x, y: y, a: 24, t: 41, hu: 13, hv: 13 }; };
  // end MovieStar

  // begin StarDesk
  // StarDesk: a counter with the sign "gate", and behind it an actor with a gold scarf and dark glasses. In this course: the proxy in front of its target.
  // o: sad, highlight, enter, dim. (x, y) is the top-face centre of the counter; floor at y + 26. Outline G.starDesk(x, y).
  function StarDesk(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c = Q(x, y, 4, 27);
    if (o.highlight) s += ring(x, F, 38, 22);
    s += MovieStar({ x: c[0], y: c[1] - 14, note: true, sad: o.sad });
    s += prism(x, y, 31, 14, 26, { top: '#fff', side: '#e5534b' }, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, 14) + '"><rect x="-23" y="6" width="46" height="15" rx="2" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><text x="0" y="17.4" text-anchor="middle" font-size="12" font-weight="700" fill="' + INK + '">gate</text></g>';
    return wrapG('ido-stardesk', s, o);
  }
  G.starDesk = function (x, y) { return { x: x, y: y, a: 46, t: 26, hu: 32, hv: 15 }; };
  // end StarDesk

  var JVM_CATALOG = [
    { name: 'CoffeeMachine', geo: 'coffeeMachine', what: 'a large coffee machine of a shop: a slow thing that a program sets up, such as an HTTP client, or a warm process (on, cups: 0 to 2)' },
    { name: 'TeaSet', geo: 'teaSet', what: 'a teapot and cups on a small table: one answer for one customer (cups: 0 to 2, steam)' },
    { name: 'FireEngine', geo: 'fireEngine', what: 'a fire engine with a ladder: the program at each start (ladder, lamp, water)' },
    { name: 'CoatHooks', geo: 'coatHooks', what: 'hooks with the coats and helmets of a crew, or the same things in a box: classes that are ready, or not (coats: 0 to 3)' },
    { name: 'FireHouse', geo: 'fireHouse', what: 'a house with a fire in its kitchen: the user who waits for the first answer (fire, water)' },
    { name: 'StreetMap', geo: 'streetMap', what: 'a street plan of a town on a small stand: the code in a JAR (closed: a red cross on the bridge, year: a date on the cover)' },
    { name: 'ShopVan', geo: 'shopVan', what: 'a shop in a van with an open side, its seller and its goods: a native image, which has only what the build put in (goods: 0 to 4, seller, open)' },
    { name: 'Factory', geo: 'factory', what: 'a factory with two chimneys: a build, which makes a finished thing (run)' },
    { name: 'Barn', geo: 'barn', what: 'a red barn with a cow at its door: the user of a program, who needs one thing (lit, calf)' },
    { name: 'OldCamera', geo: 'oldCamera', what: 'an old camera on three legs: it saves a full scene, such as a checkpoint (flash)' },
    { name: 'BigPhoto', geo: 'bigPhoto', what: 'a large photo of a shop that stands on the floor: a saved process that you can step into (black, n: 1 to 3 copies)' },
    { name: 'CrownStand', geo: 'crownStand', what: 'a crown on a red cushion: a class, from its first step to its use (stones: false, broken, paper, n: 2, empty, small)' },
    { name: 'KingActor', geo: 'kingActor', what: 'a singer in the robe of a king, with or without a crown: the code that needs a class (crown: ok, small or none)' },
    { name: 'PuppetStage', geo: 'puppetStage', what: 'a puppet theatre with a moon or a sun and a dragon on strings: a program on its screen (moon: 0 to 2, sun, dragon, open)' },
    { name: 'CueDesk', geo: 'cueDesk', what: 'a person at a small desk with a pile of cards and three hooks: the operand stack (cards: 0 to 4)' },
    { name: 'PuppetMan', geo: 'puppetMan', what: 'a person who holds the wooden cross of a puppet on strings (puppet: dragon, moon or none)' },
    { name: 'SoloStage', geo: 'soloStage', what: 'a small round stage with a child who sings, in the light of a lamp or in the dark: a program that waits for its link (light, dress)' },
    { name: 'LightDesk', geo: 'lightDesk', what: 'a person behind a light desk with sliders, lamps and paper slips: a thread that runs a line of the code (slips, on)' },
    { name: 'FilmCamera', geo: 'filmCamera', what: 'a film camera on three legs: the caller of an interface (on: it records)' },
    { name: 'MovieStar', geo: 'movieStar', what: 'a film actor with a gold scarf and dark glasses: the target behind a proxy, or the proxy with a notebook (note, plain)' },
    { name: 'StarDesk', geo: 'starDesk', what: 'the gate of a film studio: a counter with a barrier and the stand-in of a star behind it: a dynamic proxy' }
  ];
  Object.assign(D, { CoffeeMachine: CoffeeMachine, TeaSet: TeaSet, FireEngine: FireEngine, CoatHooks: CoatHooks, FireHouse: FireHouse, StreetMap: StreetMap, ShopVan: ShopVan, Factory: Factory, Barn: Barn, OldCamera: OldCamera, BigPhoto: BigPhoto, CrownStand: CrownStand, KingActor: KingActor, PuppetStage: PuppetStage, CueDesk: CueDesk, PuppetMan: PuppetMan, SoloStage: SoloStage, LightDesk: LightDesk, FilmCamera: FilmCamera, MovieStar: MovieStar, StarDesk: StarDesk });
  JVM_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
