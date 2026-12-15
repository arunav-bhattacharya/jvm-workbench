/* ---- JVM Workbench · things for the lesson stage ----
   Real things that the object library (site/stage/library.js) does not have. They are drawn in the same way and with the
   same look: house materials, ink outlines, parts from IsoDiagram.prism and IsoDiagram.cyl, {x, y} = the top-face centre
   of the outline on a grid node, an outline geo.<name>(x, y) for Connect and geo.under, and a catalog entry.
   Load after library.js. Look in the catalog of library.js before you draw a new thing. Add a thing here, not in a lesson:
   the function, its outline, and its entry in JVM_CATALOG (what it stands for in this course). Then draw it next to its
   neighbours and look at it, light and dark.

   A text on a thing is 12.6 units or more (the page shows a unit as 1 px or more), so keep it short. */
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

  // Tally: a paper tally on a board that stands upright, with its face along U: strokes in groups of five, a rule, and
  // the total in large digits. In this course: one shared variable (a counter, a balance, a list of records) that
  // more than one thread reads and writes.
  // o: total (a short text, 5 characters or fewer: "41", "42", "2 × p7"; none: the place of the total stays empty),
  //    marks (the number of strokes, 0 to 10, default 7), mat (the board), highlight, enter, dim.
  // (x, y) is the top-face centre of the board; it stands on a foot, floor at y + 54. Outline G.tally(x, y).
  function Tally(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 2.5, h = 50, s = '';
    var marks = Math.max(0, Math.min(10, o.marks == null ? 7 : o.marks));
    if (o.highlight) s += ring(x, y + h + 4, hu + 7, 16);
    s += prism(x, y + h, hu - 7, 9, 4, 'slab', { sdy: 3 });                         // the foot
    s += prism(x, y, hu, hv, h, o.mat || WOOD, { shadow: false, sw: 1.4 });           // the board
    var g = '<rect x="' + n(-hu + 3) + '" y="5" width="' + n(2 * hu - 6) + '" height="' + n(h - 9) + '" rx="1.2" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    // the strokes: four upright and one across, in two groups
    for (var i = 0; i < marks; i++) {
      var grp = Math.floor(i / 5), k = i % 5, gx = -hu + 9 + grp * 21;
      g += k < 4 ? '<path d="M' + n(gx + k * 3.4) + ',10 V19"' + ' stroke="' + INK + '" stroke-width="1.3" stroke-linecap="round"' + NS + '/>'
        : '<path d="M' + n(gx - 2) + ',17.6 L' + n(gx + 12.2) + ',11.4" stroke="' + INK + '" stroke-width="1.3" stroke-linecap="round"' + NS + '/>';
    }
    g += '<path d="M' + n(-hu + 7) + ',23.5 H' + n(hu - 7) + '" stroke="' + INK + '" stroke-opacity=".45" stroke-width="1" stroke-dasharray="2 1.6"' + NS + '/>';
    g += o.total != null && o.total !== '' ? txt(0, 37.6, o.total, 13, { weight: 800, max: 2 * hu - 12 })
      : '<rect x="-9" y="30.5" width="18" height="2.4" rx="1.2" fill="#cfc5b8"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    s += prism(x, y - 2, 7, hv + 1.2, 4, DARK, { shadow: false, sw: 1.1 });         // the clip on the top edge
    return wrapG('ido-tally', s, o);
  }
  // the board (a sheet along U) and its foot; a and t are the whole thing, for geo.under
  G.tally = function (x, y) { return { x: x, y: y, a: 30, t: 54, parts: [{ hu: 27, hv: 2.5, t: 50 }, { z: 50, hu: 20, hv: 9, t: 4 }] }; };

  // Pen: one pen in a holder. In this course: a lock. A thread reads and writes the shared thing only while it has the
  // pen, and there is only one pen. The packet kind "mine" has the colour of the pen: move it from the holder to a
  // person to show that the person takes the lock.
  // o: state 'in' (default: the pen is in the holder) | 'out' (the holder is empty: a thread has the pen), mat (the
  //    holder), highlight, enter, dim. (x, y) is the outline top; the rim of the holder is at y + 14, the floor at y + 30.
  function Pen(o) {
    o = o || {}; var x = o.x, y = o.y, ry = y + 14, s = '';
    if (o.highlight) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 31) + '" rx="24" ry="12" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 31.5) + '" rx="15" ry="7" fill="' + SHADOW + '" opacity=".22" filter="url(#ido-blur-md)"/>';
    s += cyl(x, ry, 10, 16, o.mat || 'slab', { sw: 1.4 });
    s += '<ellipse cx="' + n(x) + '" cy="' + n(ry) + '" rx="7.4" ry="3.7" fill="#3d3947" stroke="' + INK + '" stroke-width="1"/>';   // the dark inside
    if (o.state !== 'out') {
      var a = [x - 1.5, ry + 1], b = [x + 9, ry - 27], d = 'M' + P(a) + ' L' + P(b);
      s += '<path d="' + d + '" stroke="' + INK + '" stroke-width="6.6" stroke-linecap="round"/><path d="' + d + '" stroke="' + PEN + '" stroke-width="4" stroke-linecap="round"/>';
      s += '<path d="M' + P([x + 6.2, ry - 19.6]) + ' L' + P(b) + '" stroke="' + INK + '" stroke-width="6.6" stroke-linecap="round"/><path d="M' + P([x + 6.2, ry - 19.6]) + ' L' + P(b) + '" stroke="#3d3947" stroke-width="4" stroke-linecap="round"/>';   // the cap
      s += '<path d="M' + P([x + 10.6, ry - 24.4]) + ' L' + P([x + 8.6, ry - 17]) + '" stroke="' + INK + '" stroke-width="1.6" stroke-linecap="round"/>';   // the clip of the cap
      // the front of the rim, over the pen
      s += '<path d="M' + P([x - 7.4, ry]) + ' A7.4,3.7 0 0 0 ' + P([x + 7.4, ry]) + ' L' + P([x + 10, ry]) + ' A10,5 0 0 1 ' + P([x - 10, ry]) + ' Z" fill="#f0e7dc" stroke="' + INK + '" stroke-width="1"/>';
    }
    return wrapG('ido-pen' + (o.state === 'out' ? ' ido-pen--out' : ''), s, o);
  }
  // the holder as drawn: a drum of radius 10 from the rim (14 px under y) to the floor
  G.pen = function (x, y) { var e = 10 * (Math.SQRT1_2 - .5); return { x: x, y: y, a: 12, t: 30, parts: [{ z: 14 - e, hu: 5, hv: 5, t: 16 + 2 * e }] }; };

  // Till: a cash register: a body with a drawer, keys on its top and a small display. In this course: the work of one
  // thread (a sale, a request, a task) before it touches the shared thing. It stands next to its cashier, with no link.
  // o: mat (the body, default orange: input), highlight, enter, dim. (x, y) is the top-face centre of the body; the
  // display stands 9 px over it; floor at y + 16. Outline G.till(x, y).
  function Till(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 13, hv = 11, h = 16, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    s += prism(x, y, hu, hv, h, o.mat || 'orange', { sdy: 4 });
    // the drawer on the front face, with its handle
    s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="' + n(-hu + 2.5) + '" y="8.4" width="' + n(2 * hu - 5) + '" height="5.4" rx="1" fill="' + PAPER.side + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/>' +
      '<path d="M-3.4,11.1 H3.4" stroke="' + INK + '" stroke-width="1.4" stroke-linecap="round"' + NS + '/></g>';
    // the keys on the top face: three rows of three, at the front
    var keys = '';
    for (var r = 0; r < 3; r++) for (var c = 0; c < 3; c++) keys += '<rect x="' + n(-1.5 + r * 4.4) + '" y="' + n(-6.4 + c * 4.4) + '" width="3.2" height="3.2" rx=".7"/>';
    s += '<g transform="' + onTop(x, y) + '" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width=".8">' + keys + '</g>';
    // the display at the back, with one lit line
    var dc = Q(x, y, -7.5, 0);
    s += prism(dc[0], dc[1] - 9, 3, 9, 9, DARK, { shadow: false, sw: 1.1 });
    s += '<g transform="' + 'matrix(1 -.5 0 1 ' + n(dc[0] + 3) + ' ' + n(dc[1] - 9 + 1.5) + ')' + '"><rect x="-6.6" y="2" width="13.2" height="4.6" rx=".8" fill="#9fd28f" stroke="' + INK + '" stroke-width=".8"' + NS + '/></g>';
    return wrapG('ido-till', s, o);
  }
  G.till = function (x, y) { return { x: x, y: y, a: 24, t: 16, hu: 13, hv: 11 }; };

  // The catalog of this course: the things above, and what each thing of library.js stands for in the JVM lessons.
  var JVM_CATALOG = [
    { name: 'Tally', geo: 'tally', what: 'a paper tally with its total: one shared variable (a counter, a balance, a list of records)' },
    { name: 'Pen', geo: 'pen', what: 'one pen in a holder: a lock (state in | out); the packet "mine" is the pen on its way to a thread' },
    { name: 'Till', geo: 'till', what: 'a cash register: the own work of one thread, next to its cashier' }
  ];
  Object.assign(D, { Tally: Tally, Pen: Pen, Till: Till });
  JVM_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
