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

  // Cabinet: a filing cabinet with three drawers on its front face (along U), each with a card and a handle. In this
  // course: the heap, the store that all threads of a process share.
  // o: open (the number of the drawer that is pulled out, 1 to 3 from the top; none: all are closed), mat (the body),
  //    highlight, enter, dim. (x, y) is the top-face centre, floor at y + 56. Outline G.cabinet(x, y).
  function Cabinet(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 16, hv = 14, h = 56, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, o.mat || 'blue', { sdy: 4 });
    var face = function (k, full) {
      return '<rect x="' + n(-hu + 2.5) + '" y="' + n(3.5 + k * 17) + '" width="' + n(2 * hu - 5) + '" height="14.5" rx="1.2" fill="' + (full ? PAPER.top : PAPER.side) + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>' +
        '<rect x="-5" y="' + n(6 + k * 17) + '" width="10" height="4" rx=".6" fill="#fff" stroke="' + INK + '" stroke-width=".7"' + NS + '/>' +
        '<path d="M-5,' + n(14 + k * 17) + ' H5" stroke="' + INK + '" stroke-width="1.9" stroke-linecap="round"' + NS + '/>';
    };
    s += '<g transform="' + onLeft(x, y, hv) + '">' + face(0) + face(1) + face(2) + '</g>';
    var k = o.open ? Math.max(1, Math.min(3, o.open)) - 1 : -1;
    if (k >= 0) {
      // the open drawer: a low box in front of the face, with the tops of the papers in it
      var c = Q(x, y, 0, -hv - 7, 0), dy = c[1] + 4 + k * 17;
      s += prism(c[0], dy, hu - 2.5, 7, 14, { top: '#3d3947', side: PAPER.side }, { shadow: false, sw: 1.2 });
      for (var i = 0; i < 4; i++) { var q = Q(c[0], dy, -hu + 6.5 + i * 6.4, 0); s += '<path d="' + poly([Q(q[0], q[1], 0, -5), Q(q[0], q[1], 0, 5), Q(q[0], q[1], 0, 5, 5), Q(q[0], q[1], 0, -5, 5)]) + '" fill="#fff" stroke="' + INK + '" stroke-width=".9" stroke-linejoin="round"/>'; }
      s += '<g transform="' + onLeft(c[0], dy, 7) + '"><rect x="-5" y="3" width="10" height="4" rx=".6" fill="#fff" stroke="' + INK + '" stroke-width=".7"' + NS + '/><path d="M-5,10.5 H5" stroke="' + INK + '" stroke-width="1.9" stroke-linecap="round"' + NS + '/></g>';
    }
    return wrapG('ido-cabinet', s, o);
  }
  G.cabinet = function (x, y) { return { x: x, y: y, a: 30, t: 56, hu: 16, hv: 14 }; };

  // Adder: an adding machine: keys on a slope, a paper strip at the back and a crank on the side. In this course: a
  // core of the processor. A thread that works needs one, and a thread that waits needs none.
  // o: mat (the body, default green), highlight, enter, dim. (x, y) is the top-face centre, floor at y + 14.
  // Outline G.adder(x, y).
  function Adder(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 15, hv = 12, h = 14, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    // the paper strip, behind the keys
    var b = Q(x, y, -9, 0);
    s += prism(x, y, hu, hv, h, o.mat || 'green', { sdy: 4 });
    s += '<path d="' + poly([Q(b[0], b[1], 0, -6), Q(b[0], b[1], 0, 6), Q(b[0], b[1], -2, 6, 25), Q(b[0], b[1], -2, -6, 25)]) + '" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    for (var i = 0; i < 3; i++) s += '<path d="M' + P(Q(b[0], b[1], -1, -3.4, 19 - i * 5)) + ' L' + P(Q(b[0], b[1], -1, i === 2 ? 1 : 3.4, 19 - i * 5)) + '" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1.1"/>';
    s += prism(b[0], b[1] - 4, 3, 9, 4, DARK, { shadow: false, sw: 1.1 });
    var keys = '';
    for (var r = 0; r < 3; r++) for (var c = 0; c < 4; c++) keys += '<rect x="' + n(-1.6 + r * 5) + '" y="' + n(-9 + c * 4.8) + '" width="3.6" height="3.4" rx=".8"' + (r === 2 && c === 3 ? ' fill="#f3b47f"' : '') + '/>';
    s += '<g transform="' + onTop(x, y) + '" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width=".8">' + keys + '</g>';
    // the crank on the right side
    var a = Q(x, y, 2, hv, -5), e = [a[0] + 8, a[1] - 13];
    s += '<path d="M' + P(a) + ' L' + P([a[0] + 8, a[1] + 1]) + ' L' + P(e) + '" fill="none" stroke="' + INK + '" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/><circle cx="' + n(e[0]) + '" cy="' + n(e[1] - 1) + '" r="3.2" fill="#f3b47f" stroke="' + INK + '" stroke-width="1.2"/>';
    return wrapG('ido-adder', s, o);
  }
  G.adder = function (x, y) { return { x: x, y: y, a: 27, t: 14, hu: 15, hv: 12 }; };


  // ---- The kitchen of the track on executors (exec-01 and the lessons after it) ----
  // Cook: a cook with a white hat behind a station. In this course: a worker thread of a pool.
  // o: station 'stove' (default: a pan on a hob) | 'board' (a chopping board) | 'none' (no station: a cook who only
  //    waits or who arrives), state 'idle' (default) | 'work' (flames and steam, or chopped pieces on the board),
  //    order (the number of the order that the cook makes now, on a ticket at the front of the station, 2 characters at
  //    most), note (true: a red note on the station: an interrupt), scarf (true: an orange scarf: a temporary cook),
  //    person (false: only the station, for a person who stands behind it), skin, hair, glasses, face, shirt (default
  //    green), highlight, enter, dim.
  // (x, y) is the top-face centre of the station (32 x 32, 22 high); floor at y + 22. The cook stands behind it, so the
  // hat is at y - 72. Links reach the station. Outline G.cook(x, y).
  function Cook(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 16, hv = 16, h = 22, st = o.station || 'stove', work = o.state === 'work', s = '';
    if (o.highlight) s += st === 'none' ? ring(x, y + 2, 22, 22) : ring(x, y + h - 4, hu + 11, hv + 11);
    // the cook: the Person of the library, one step behind the station, and the hat
    var py = y - 38, hx = x + (o.face === 'left' ? -.6 : .6), hy = py - 14.5;
    if (o.person !== false) {
    s += D.Person({ x: x, y: py, role: 'person', shirt: o.shirt || 'green', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', glasses: o.glasses, face: o.face, hold: 'none' });
    var band = hy - 5.4, puff = band - 6.6;
    s += '<path d="M' + P([hx - 7.4, band]) + ' V' + n(puff + 1) + ' C' + P([hx - 14, puff - 1]) + ' ' + P([hx - 10.5, puff - 9.6]) + ' ' + P([hx - 4.6, puff - 7.4]) + ' C' + P([hx - 2.6, puff - 11.4]) + ' ' + P([hx + 2.6, puff - 11.4]) + ' ' + P([hx + 4.6, puff - 7.4]) +
      ' C' + P([hx + 10.5, puff - 9.6]) + ' ' + P([hx + 14, puff - 1]) + ' ' + P([hx + 7.4, puff + 1]) + ' V' + n(band) + ' A7.4,2.6 0 0 1 ' + P([hx - 7.4, band]) + ' Z" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    s += '<path d="M' + P([hx - 3, band - 2]) + ' V' + n(puff + 1) + ' M' + P([hx + 3, band - 2]) + ' V' + n(puff + 1) + '" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1" stroke-linecap="round"/>';
    if (o.scarf) s += '<path d="M' + P([x - 6.5, py - 5]) + ' Q' + P([x, py - .6]) + ' ' + P([x + 6.5, py - 5]) + ' L' + P([x + 5.4, py - 1.4]) + ' Q' + P([x + 3, py + .8]) + ' ' + P([x + 1.6, py + 1]) + ' L' + P([x, py + 7]) + ' L' + P([x - 1.6, py + 1]) + ' Q' + P([x - 3, py + .8]) + ' ' + P([x - 5.4, py - 1.4]) + ' Z" fill="#f08a3c" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"/>';
    }
    if (st === 'none') return wrapG('ido-cook', s, o);
    s += prism(x, y, hu, hv, h, st === 'board' ? WOOD : 'slab', { sdy: 3, sw: 1.5 });
    if (st === 'board') {
      // a pale board with a knife; chopped pieces when the cook works
      s += prism(x, y - 2, 11, 12, 2.4, { top: '#f7e8c8', side: '#d9bd8c' }, { shadow: false, sw: 1.1 });
      var k0 = Q(x, y - 2, 7, -8), k1 = Q(x, y - 2, 7, 1.5), k2 = Q(x, y - 2, 7, 8);
      s += '<path d="M' + P(k0) + ' L' + P(k1) + '" stroke="' + INK + '" stroke-width="3.6" stroke-linecap="round"/><path d="M' + P(k1) + ' L' + P(k2) + '" stroke="' + INK + '" stroke-width="4.4" stroke-linecap="round"/><path d="M' + P(k1) + ' L' + P(k2) + '" stroke="#dfe6ee" stroke-width="2.4" stroke-linecap="round"/>';
      (work ? [[-6, -8], [-6, -3.4], [-6, 1.2], [-1, -6], [-1, -1]] : []).forEach(function (q) { var c = Q(x, y - 2, q[0], q[1]); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - .8) + '" rx="2.5" ry="1.5" fill="#f08a3c" stroke="' + INK + '" stroke-width=".8"/>'; });
      if (!work) { var c0 = Q(x, y - 2, -4, -8), c1 = Q(x, y - 2, -4, 4); s += '<path d="M' + P(c0) + ' L' + P(c1) + '" stroke="' + INK + '" stroke-width="5.4" stroke-linecap="round"/><path d="M' + P(c0) + ' L' + P(c1) + '" stroke="#f08a3c" stroke-width="3.2" stroke-linecap="round"/>'; }
    } else {
      // the hob, the flames, the pan with its handle, and the steam
      s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="13" ry="6.5" fill="#3d3947" stroke="' + INK + '" stroke-width="1"/>';
      if (work) s += '<path d="' + [-9, -4.5, 0, 4.5, 9].map(function (d) { var b = y + 4.6 - Math.abs(d) * .22; return 'M' + P([x + d - 2.2, b]) + ' Q' + P([x + d - 1.6, b - 4]) + ' ' + P([x + d, b - 6]) + ' Q' + P([x + d + 1.6, b - 4]) + ' ' + P([x + d + 2.2, b]) + ' Z'; }).join(' ') + '" fill="#f39a3d" stroke="#b5521b" stroke-width=".9" stroke-linejoin="round"/>';
      s += '<path d="M' + P([x + 8, y - 6]) + ' L' + P([x + 20, y - 11]) + '" stroke="' + INK + '" stroke-width="4" stroke-linecap="round"/>';
      s += cyl(x, y - 8, 9.5, 6, DARK, { shadow: false, sw: 1.2 });
      s += '<ellipse cx="' + n(x) + '" cy="' + n(y - 8) + '" rx="7.2" ry="3.5" fill="' + (work ? '#f3b47f' : '#57525f') + '" stroke="' + INK + '" stroke-width=".9"/>';
      if (work) s += '<path d="M' + P([x - 3, y - 14]) + ' q-2.6,-3 0,-6 M' + P([x + 3, y - 14]) + ' q-2.6,-3 0,-6" fill="none" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.5" stroke-linecap="round"/>';
    }
    // the front of the station (along U): the ticket of the order, or two knobs
    var g = '';
    if (o.order != null && o.order !== '') g += '<rect x="-12" y="3" width="' + (String(o.order).length > 1 ? 20 : 14) + '" height="16" rx="1.2" fill="#fcd4ad" stroke="' + INK + '" stroke-width="1"' + NS + '/>' + txt(String(o.order).length > 1 ? -2 : -5, 15.6, o.order, 12.6, { weight: 800 });
    else if (st === 'stove') g += [-9, -2, 5].map(function (q) { return '<circle cx="' + q + '" cy="7" r="2.2" fill="' + PAPER.side + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/>'; }).join('');
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    // the note of the manager, on the other face (along V)
    if (o.note) s += '<g transform="matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')"><rect x="-9" y="3" width="18" height="15" rx="1" fill="#e5534b" stroke="#5e1b16" stroke-width="1.2"' + NS + '/><path d="M-5,7.6 H5 M-5,11 H5 M-5,14.4 H1" stroke="#fff" stroke-width="1.5" stroke-linecap="round"' + NS + '/></g>';
    return wrapG('ido-cook', s, o);
  }
  G.cook = function (x, y) { return { x: x, y: y, a: 32, t: 22, hu: 16, hv: 16 }; };

  // Rail: the rail of a kitchen, with the tickets of the orders. In this course: the work queue of a pool.
  // o: orders [text | {n, kind: 'stop' | 'late'}] (the tickets from the left, the first one leaves the
  //    rail first; 'stop' is a red ticket with a cross, 'late' has a red edge), slots (the places of the rail, 0 to 6, default
  //    6; 0 is a rail with no room: a direct handoff), closed (true: a red no-entry sign on the rail), highlight, enter, dim.
  // (x, y) is the top-face centre of the rail; its face is along U; floor at y + 50. Outline G.rail(x, y).
  function Rail(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 36, hv = 2.5, h = 34, s = '', list = o.orders || [];
    var k = Math.max(0, Math.min(6, o.slots == null ? 6 : o.slots)), step = (2 * hu - 6) / Math.max(1, k), w = Math.min(19, step - 1);
    if (o.highlight) s += ring(x, y + 50, hu + 7, 17);
    [-1, 1].forEach(function (e) { var c = Q(x, y + h, e * (hu - 6), 0); s += prism(c[0], c[1] + 12, 4, 8, 4, 'slab', { sdy: 2, sw: 1.2 }) + prism(c[0], c[1], 2, 2, 13, DARK, { shadow: false, sw: 1.1 }); });
    s += prism(x, y, hu, hv, h, 'slab', { shadow: false, sw: 1.4 });
    var g = '';
    for (var i = 0; i < k; i++) {
      var cx = -hu + 3 + step * (i + .5), it = list[i], has = it != null && it !== '';
      if (has) {
        var kind = it.kind, t = it.n != null ? it.n : typeof it === 'object' ? '' : it, stop = kind === 'stop';
        g += '<rect x="' + n(cx - w / 2) + '" y="8" width="' + n(w) + '" height="20" rx="1.1" fill="' + (stop ? '#e5534b' : '#fcd4ad') + '" stroke="' + (stop ? '#5e1b16' : kind === 'late' ? '#c0392b' : INK) + '" stroke-width="' + (kind === 'late' ? 2 : 1) + '"' + NS + '/>';
        if (stop) g += '<path d="M' + n(cx - 2.8) + ',15.4 l5.6,5.6 M' + n(cx + 2.8) + ',15.4 l-5.6,5.6" stroke="#fff" stroke-width="2.2" stroke-linecap="round"' + NS + '/>';
        else if (t !== '') g += txt(cx, 23, t, 12.6, { weight: 800 });
      } else g += '<rect x="' + n(cx - w / 2) + '" y="9" width="' + n(w) + '" height="18" rx="1.1" fill="none" stroke="' + INK + '" stroke-opacity=".28" stroke-width="1" stroke-dasharray="2 2"' + NS + '/>';
      }
    g += '<rect x="' + n(-hu + 1) + '" y="3" width="' + n(2 * hu - 2) + '" height="7" rx="1.5" fill="' + DARK.top + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>';   // the bar that holds the tickets
    if (o.closed) g += '<path d="M0,-6 V3" stroke="' + INK + '" stroke-width="2"' + NS + '/><circle cx="0" cy="-12" r="9" fill="#d8443b" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><rect x="-5.6" y="-14" width="11.2" height="4" rx="1" fill="#fff"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-rail', s, o);
  }
  G.rail = function (x, y) { return { x: x, y: y, a: 38.5, t: 50, parts: [{ hu: 36, hv: 2.5, t: 34 }] }; };

  // Waiter: a person of the kitchen who gives work: a waiter with an apron, or the manager with a tie. In this course:
  // the code that sends tasks to a pool, or that opens and closes the pool.
  // o: manager (true: a tie and a book, no apron), customer (true: an orange shirt and a phone, no apron), shirt (default
  //    blue: your code), skin, hair, glasses, bun, face, hold,
  //    highlight, enter, dim. (x, y) is the outline top of a Person: feet at y + 40. The outline is higher than that of a
  //    Person, so a name "over" it is clear of the head. Outline G.waiter(x, y).
  function Waiter(o) {
    o = o || {}; var x = o.x, y = o.y, tt = y - 5, s = '';
    if (o.highlight) s += ring(x, y + 40, 22, 22);
    s += D.Person({ x: x, y: y, role: 'person', shirt: o.shirt || (o.customer ? 'orange' : 'blue'), skin: o.skin || 'mid', hair: o.hair || '#3b2a20', glasses: o.glasses, bun: o.bun, face: o.face, hold: o.hold || (o.manager ? 'book' : o.customer ? 'phone' : 'none') });
    if (o.manager) s += '<path d="M' + P([x - 2, tt + 3]) + ' h4 l-.8,2.6 l1.6,7 l-2.8,2.4 l-2.8,-2.4 l1.6,-7 Z" fill="#b5304a" stroke="' + INK + '" stroke-width="1" stroke-linejoin="round"/>';
    else if (!o.customer) s += '<path d="M' + P([x - 5.4, tt + 8]) + ' H' + n(x + 5.4) + ' L' + P([x + 8.2, tt + 14]) + ' V' + n(tt + 30) + ' Q' + P([x, tt + 34]) + ' ' + P([x - 8.2, tt + 30]) + ' V' + n(tt + 14) + ' Z" fill="' + DARK.top + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>' +
      '<path d="M' + P([x - 5.4, tt + 8]) + ' L' + P([x - 4.4, tt + 1]) + ' M' + P([x + 5.4, tt + 8]) + ' L' + P([x + 4.4, tt + 1]) + '" stroke="' + INK + '" stroke-width="1.5" stroke-linecap="round"/><path d="M' + P([x - 4, tt + 19]) + ' H' + n(x + 4) + ' V' + n(tt + 24) + ' H' + n(x - 4) + ' Z" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1"/>';
    return wrapG('ido-waiter', s, o);
  }
  G.waiter = function (x, y) { return { x: x, y: y, a: 38, t: 31, parts: [{ hu: 10, hv: 10, t: 40 }] }; };

  // an envelope on a face: w wide and h high, with its top left corner at (a, b) in the local coordinates of the face
  function letter(a, b, w, h) {
    return '<rect x="' + n(a) + '" y="' + n(b) + '" width="' + n(w) + '" height="' + n(h) + '" rx=".8" fill="#fff" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M' + n(a) + ',' + n(b) + ' L' + n(a + w / 2) + ',' + n(b + h * .58) + ' L' + n(a + w) + ',' + n(b) + '" fill="none" stroke="' + INK + '" stroke-width=".9" stroke-linejoin="round"' + NS + '/>';
  }

  // MailDesk: the desk of one clerk, long along U, with a place for a note. In this course: the state that a thread
  // looks at, for example the interrupt flag (a note on the desk: the flag is set).
  // o: note (a short text on a card, 5 characters or fewer, such as "STOP"; none: the desk has no note), mat (the top),
  //    highlight, enter, dim. (x, y) is the top-face centre, floor at y + 30. Outline G.mailDesk(x, y).
  function MailDesk(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 34, hv = 16, s = '';
    if (o.highlight) s += ring(x, y + 30, hu + 7, hv + 7);
    s += prism(x, y + 4, hu - 3, hv - 3, 26, WOOD, { sdy: 4 });
    s += '<g transform="' + onLeft(x, y + 4, hv - 3) + '"><rect x="-27" y="5" width="24" height="9" rx="1" fill="' + PAPER.side + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/><rect x="3" y="5" width="24" height="9" rx="1" fill="' + PAPER.side + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/><path d="M-18,9.5 H-12 M12,9.5 H18" stroke="' + INK + '" stroke-width="1.6" stroke-linecap="round"' + NS + '/></g>';
    s += prism(x, y, hu, hv, 4, o.mat || { top: '#f6e3c0', side: '#d6ab72' }, { shadow: false });
    if (o.note) {
      var c = Q(x, y, 0, -6);
      s += prism(c[0], c[1] - 19, 21, 1.2, 19, { top: '#ffe08a', side: '#ffd45e' }, { shadow: false, sw: 1.3 });
      s += '<g transform="' + onLeft(c[0], c[1] - 19, 1.2) + '">' + txt(0, 14, o.note, 13, { weight: 800, max: 37 }) + '</g>';
    }
    return wrapG('ido-maildesk', s, o);
  }
  G.mailDesk = function (x, y) { return { x: x, y: y, a: 50, t: 30, hu: 34, hv: 16 }; };

  // LetterTray: a tray with letters on a small stand. In this course: the work that waits for a thread (an outbox).
  // o: letters (0 to 3, default 3), mat (the tray), highlight, enter, dim. (x, y) is the top of the tray, floor at
  // y + 30. Outline G.letterTray(x, y).
  function LetterTray(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 17, hv = 13, s = '', k = Math.max(0, Math.min(3, o.letters == null ? 3 : o.letters));
    if (o.highlight) s += ring(x, y + 30, hu + 7, hv + 7);
    s += prism(x, y + 12, hu - 5, hv - 4, 18, WOOD, { sdy: 4 });
    s += prism(x, y + 4, hu, hv, 8, o.mat || 'purple', { shadow: false });
    s += '<g transform="' + onTop(x, y + 4) + '"><rect x="' + (-hu + 2.5) + '" y="' + (-hv + 2.5) + '" width="' + (2 * hu - 5) + '" height="' + (2 * hv - 5) + '" rx="1" fill="#3d3947" fill-opacity=".8"/></g>';
    for (var i = 0; i < k; i++) s += prism(x, y + 2 - i * 3.6, hu - 4, hv - 4, 2.4, PAPER, { shadow: false, sw: 1 }) + (i === k - 1 ? '<g transform="' + onTop(x, y + 2 - i * 3.6) + '">' + letter(-hu + 4, -hv + 4, 2 * hu - 8, 2 * hv - 8) + '</g>' : '');
    return wrapG('ido-lettertray', s, o);
  }
  G.letterTray = function (x, y) { return { x: x, y: y, a: 30, t: 30, hu: 17, hv: 13 }; };

  // PostBox: a post box with a slot. In this course: the place where finished work goes (a broker, a remote service).
  // o: mat (the box, default orange), highlight, enter, dim. (x, y) is the top-face centre, floor at y + 46.
  // Outline G.postBox(x, y).
  function PostBox(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 13, hv = 12, h = 46, s = '', m = o.mat || 'orange';
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    s += prism(x, y + h - 4, hu + 1, hv + 1, 4, DARK, { sdy: 4, sw: 1.2 });
    s += prism(x, y + 2, hu, hv, h - 6, m, { shadow: false });
    s += prism(x, y, hu + 2, hv + 2, 4, m, { shadow: false, sw: 1.3 });
    s += '<g transform="' + onLeft(x, y + 2, hv) + '"><rect x="-8" y="8" width="16" height="3.6" rx="1.6" fill="#3d3947" stroke="' + INK + '" stroke-width=".8"' + NS + '/>' + letter(-7.5, 17, 15, 10) + '</g>';
    return wrapG('ido-postbox', s, o);
  }
  G.postBox = function (x, y) { return { x: x, y: y, a: 28, t: 46, hu: 14, hv: 13 }; };

  // AlarmClock: a clock with two bells on two feet, its face along U. In this course: the end of a timed wait (a sleep,
  // a timeout). o: ringing (true: the clock makes sound), mat (the case, default green), highlight, enter, dim.
  // (x, y) is the outline top; the centre of the face is at y + 17, the floor at y + 36. Outline G.alarmClock(x, y).
  function AlarmClock(o) {
    o = o || {}; var x = o.x, y = o.y, cy = y + 17, R = 15, s = '', m = o.mat || { top: '#cfe9c9', side: '#9fd28f' };
    if (o.highlight) s += ring(x, y + 36, 22, 14);
    s += '<ellipse cx="' + n(x + 1) + '" cy="' + n(y + 36) + '" rx="17" ry="8" fill="' + SHADOW + '" opacity=".22" filter="url(#ido-blur-md)"/>';
    var face = function (cx, c) { return 'matrix(1 .5 0 1 ' + n(cx) + ' ' + n(c) + ')'; };
    s += '<g transform="' + face(x, cy) + '"><path d="M-8,11 L-12,19 M8,11 L12,19" stroke="' + INK + '" stroke-width="3.6" stroke-linecap="round"' + NS + '/></g>';
    s += '<g transform="' + face(x + 4, cy - 2) + '"><circle r="' + R + '" fill="' + m.side + '" stroke="' + INK + '" stroke-width="1.4"' + NS + '/></g>';
    var g = '<path d="M-4,-17 A5.4,5.4 0 0 0 -13.6,-12 Z M4,-17 A5.4,5.4 0 0 1 13.6,-12 Z" fill="#efb041" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"' + NS + '/><path d="M0,-15 V-21" stroke="' + INK + '" stroke-width="2.4" stroke-linecap="round"' + NS + '/>';
    g += '<circle r="' + R + '" fill="' + m.top + '" stroke="' + INK + '" stroke-width="1.5"' + NS + '/><circle r="' + (R - 3) + '" fill="#fffdf8" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    for (var i = 0; i < 12; i++) { var a = i * Math.PI / 6; g += '<path d="M' + n(Math.sin(a) * 10.8) + ',' + n(-Math.cos(a) * 10.8) + ' L' + n(Math.sin(a) * 9) + ',' + n(-Math.cos(a) * 9) + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/>'; }
    g += '<path d="M0,0 V-7.6 M0,0 L5,2.6" stroke="' + INK + '" stroke-width="1.7" stroke-linecap="round"' + NS + '/><circle r="1.6" fill="' + INK + '"/>';
    if (o.ringing) g += '<path d="M-16.5,-20 Q-21,-16 -20,-10 M-20,-24 Q-26.5,-18 -25,-10 M16.5,-20 Q21,-16 20,-10 M20,-24 Q26.5,-18 25,-10" fill="none" stroke="#d98a1f" stroke-width="1.6" stroke-linecap="round"' + NS + '/>';
    s += '<g transform="' + face(x, cy) + '">' + g + '</g>';
    return wrapG('ido-alarmclock', s, o);
  }
  G.alarmClock = function (x, y) { return { x: x, y: y, a: 30, t: 36, hu: 15, hv: 6 }; };

  // GlassVault: a vault with glass walls, a door with a handle, one key on a hook, and a balance book on a stand in it.
  // In this course: shared data behind a monitor. Who takes the key comes in alone; who does not take it can still look
  // through the glass.
  // o: key 'in' (default: the key is on its hook) | 'out' (a thread has it), book (a short text on the open page, 5
  //    characters or fewer; none: lines), highlight, enter, dim. (x, y) is the top-face centre, floor at y + 64.
  // Outline G.glassVault(x, y).
  function GlassVault(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 33, hv = 29, h = 64, s = '';
    var GLASS = { top: '#dff0f6', side: '#c5e2ee' }, STEEL = { top: '#e9edf2', side: '#bcc6d2' };
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y + h - 5, hu + 2, hv + 2, 5, STEEL, { sdy: 5 });                                  // the floor
    var at = function (u, v, z) { return Q(x, y + h - 5, u, v, z); }, H = h - 10;
    var wall = function (a, b, op) { return '<path d="' + poly([at(a[0], a[1], 0), at(b[0], b[1], 0), at(b[0], b[1], H), at(a[0], a[1], H)]) + '" fill="' + GLASS.side + '" fill-opacity="' + op + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>'; };
    s += wall([-hu, -hv], [-hu, hv], .5) + wall([-hu, hv], [hu, hv], .5);                            // the two walls at the back
    // the stand and the open book
    var c = at(0, 0, 18);
    s += prism(c[0], c[1], 8, 8, 18, WOOD, { shadow: false, sw: 1.3 });
    s += prism(c[0], c[1] - 3, 20, 14, 3, 'purple', { shadow: false, sw: 1.3 }) + prism(c[0], c[1] - 5, 18.5, 12.5, 2, PAPER, { shadow: false, sw: 1 });
    var pg = '<path d="M0,-12.5 V12.5" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1"' + NS + '/>';
    if (o.book != null && o.book !== '') pg += txt(0, 4.6, o.book, 13, { weight: 800, max: 33 });
    else [-6.5, -2, 2.5, 7].forEach(function (v) { pg += '<path d="M-15,' + v + ' H-4 M4,' + v + ' H15" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.1" stroke-linecap="round"' + NS + '/>'; });
    s += '<g transform="' + onTop(c[0], c[1] - 5) + '">' + pg + '</g>';
    s += wall([-hu, -hv], [hu, -hv], .28) + wall([hu, -hv], [hu, hv], .28);                          // the two walls in front
    // light on the glass
    s += '<path d="M' + P(at(hu, -14, 12)) + ' L' + P(at(hu, 4, 44)) + ' M' + P(at(hu, -4, 12)) + ' L' + P(at(hu, 10, 37)) + '" stroke="#fff" stroke-opacity=".9" stroke-width="2.4" stroke-linecap="round"/>';
    // the door in the front wall (along U), with its handle
    s += '<path d="' + poly([at(-24, -hv, 0), at(-2, -hv, 0), at(-2, -hv, 43), at(-24, -hv, 43)]) + '" fill="' + GLASS.top + '" fill-opacity=".45" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/>';
    s += '<path d="M' + P(at(-6, -hv, 17)) + ' L' + P(at(-6, -hv, 26)) + '" stroke="' + INK + '" stroke-width="2.6" stroke-linecap="round"/>';
    // the roof: a steel frame
    s += prism(x, y, hu + 1.5, hv + 1.5, 5, STEEL, { shadow: false, sw: 1.4 });
    s += '<g transform="' + onTop(x, y) + '"><rect x="' + n(-hu + 5) + '" y="' + n(-hv + 5) + '" width="' + n(2 * hu - 10) + '" height="' + n(2 * hv - 10) + '" rx="1" fill="' + GLASS.top + '" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1"' + NS + '/></g>';
    // the hook board next to the door, with the key
    var k = at(15, -hv - 1, 37);
    s += '<g transform="matrix(1 .5 0 1 ' + n(k[0]) + ' ' + n(k[1]) + ')"><rect x="-9" y="-8" width="18" height="31" rx="1.6" fill="#ecd2a6" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><path d="M0,-4.5 V-1.4" stroke="' + INK + '" stroke-width="2" stroke-linecap="round"' + NS + '/>';
    if (o.key !== 'out') s += '<circle cy="3" r="4.6" fill="#efb041" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><circle cy="3" r="1.6" fill="#ecd2a6" stroke="' + INK + '" stroke-width=".9"' + NS + '/><path d="M-1.5,7.4 H1.5 V19.5 H-1.5 Z M1.5,13 H4.6 V15.2 H1.5 Z M1.5,17 H4.6 V19.5 H1.5 Z" fill="#efb041" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"' + NS + '/>';
    s += '</g>';
    return wrapG('ido-glassvault' + (o.key === 'out' ? ' ido-glassvault--out' : ''), s, o);
  }
  G.glassVault = function (x, y) { return { x: x, y: y, a: 64, t: 64, hu: 35, hv: 31 }; };

  // Bin: an open waste bin with a foot pedal. In this course: work that a pool drops, with no error (a discard policy).
  // o: ticket (the number of the order that lies in it, 2 characters at most), highlight, enter, dim.
  // (x, y) is the centre of the rim; floor at y + 26. Outline G.bin(x, y).
  function Bin(o) {
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 27) + '" rx="28" ry="14" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 27.5) + '" rx="18" ry="8" fill="' + SHADOW + '" opacity=".22" filter="url(#ido-blur-md)"/>';
    s += cyl(x, y, 14, 26, { top: '#c9d0da', side: '#9aa3b2', round: '#b4bcc9' }, { shadow: false, sw: 1.5 });
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="11.4" ry="5.5" fill="#3d3947" stroke="' + INK + '" stroke-width="1"/>';
    if (o.ticket != null && o.ticket !== '') s += '<g transform="translate(' + n(x) + ' ' + n(y - 9) + ') rotate(-9)"><rect x="-8" y="-10" width="16" height="20" rx="1.2" fill="#fcd4ad" stroke="#c0392b" stroke-width="1.8"/>' + txt(0, 4.4, o.ticket, 12.6, { weight: 800, max: 14 }) + '</g>' +
      '<path d="M' + P([x - 11.4, y]) + ' A11.4,5.5 0 0 0 ' + P([x + 11.4, y]) + ' L' + P([x + 14, y]) + ' A14,7 0 0 1 ' + P([x - 14, y]) + ' Z" fill="#c9d0da" stroke="' + INK + '" stroke-width="1"/>';
    return wrapG('ido-bin', s, o);
  }
  G.bin = function (x, y) { return { x: x, y: y, a: 18, t: 26 }; };

  // Bell: a brass bell on a post. In this course: a signal to threads that wait (notify, notifyAll, signal).
  // o: ringing (true: the bell makes sound), highlight, enter, dim. (x, y) is the outline top; the dome is at y + 8, the
  // floor at y + 40. Outline G.bell(x, y).
  function Bell(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', b = y + 15;
    if (o.highlight) s += ring(x, y + 40, 18, 18);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 41) + '" rx="14" ry="7" fill="' + SHADOW + '" opacity=".22" filter="url(#ido-blur-md)"/>';
    s += cyl(x, y + 36, 12, 4, 'slab', { sw: 1.3 }) + cyl(x, b + 2, 4.5, 20, WOOD, { sw: 1.3 }) + cyl(x, b, 17, 3, DARK, { sw: 1.3 });
    s += '<path d="M' + P([x - 14, b - 1]) + ' C' + P([x - 14, b - 21]) + ' ' + P([x + 14, b - 21]) + ' ' + P([x + 14, b - 1]) + ' A14,7 0 0 1 ' + P([x - 14, b - 1]) + ' Z" fill="#efb041" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    s += '<path d="M' + P([x - 8.5, b - 4]) + ' C' + P([x - 8, b - 12]) + ' ' + P([x - 4, b - 14]) + ' ' + P([x - 1, b - 14.5]) + '" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="2.2" stroke-linecap="round"/>';
    s += '<circle cx="' + n(x) + '" cy="' + n(b - 18) + '" r="3" fill="#f7d58c" stroke="' + INK + '" stroke-width="1.3"/>';
    if (o.ringing) s += '<path d="M' + P([x - 19, b - 14]) + ' Q' + P([x - 23, b - 8]) + ' ' + P([x - 20, b - 1]) + ' M' + P([x - 24, b - 18]) + ' Q' + P([x - 30, b - 9]) + ' ' + P([x - 26, b + 2]) + ' M' + P([x + 19, b - 14]) + ' Q' + P([x + 23, b - 8]) + ' ' + P([x + 20, b - 1]) + ' M' + P([x + 24, b - 18]) + ' Q' + P([x + 30, b - 9]) + ' ' + P([x + 26, b + 2]) + '" fill="none" stroke="#d98a1f" stroke-width="1.8" stroke-linecap="round"/>';
    return wrapG('ido-bell', s, o);
  }
  G.bell = function (x, y) { return { x: x, y: y, a: 30, t: 40, parts: [{ hu: 8, hv: 8, t: 40 }] }; };

  // Bench: a bench, long along U, with the people who sit on it. In this course: the wait set of a monitor, the threads
  // that are in wait().
  // o: sit (a list of 'cook' | 'waiter' from the left, 4 at most, default none), highlight, enter, dim. (x, y) is the
  // top-face centre of the seat, floor at y + 18. Outline G.bench(x, y).
  function Bench(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 54, hv = 10, s = '', list = (o.sit || []).slice(0, 4);
    if (o.highlight) s += ring(x, y + 18, hu + 7, hv + 12);
    [-1, 1].forEach(function (e) { var c = Q(x, y + 4, e * (hu - 10), 0); s += prism(c[0], c[1], 3, hv - 2, 14, 'slab', { sdy: 3, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 4, WOOD, { shadow: false });
    list.forEach(function (who, i) {
      var p = Q(x, y, (i - (list.length - 1) / 2) * 26, 1), px = p[0], py = p[1], cook = who === 'cook', shirt = cook ? '#9fd28f' : '#a9cdf2';
      // the legs: over the front edge of the seat, and down
      [5, -3].forEach(function (d) {
        var a = [px + d * .9, py - 2 + d * .45], k = [a[0] - 9, a[1] + 4.5], f = [k[0], k[1] + 11], pth = 'M' + P(a) + ' L' + P(k) + ' L' + P(f);
        s += '<path d="' + pth + '" fill="none" stroke="' + INK + '" stroke-width="7.4" stroke-linecap="round" stroke-linejoin="round"/><path d="' + pth + '" fill="none" stroke="#585e72" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><ellipse cx="' + n(f[0] - 1.6) + '" cy="' + n(f[1] + 2) + '" rx="4.2" ry="2.3" fill="' + INK + '"/>';
      });
      s += '<path d="M' + P([px - 9, py]) + ' L' + P([px - 9, py - 15]) + ' C' + P([px - 9, py - 23]) + ' ' + P([px + 9, py - 23]) + ' ' + P([px + 9, py - 15]) + ' L' + P([px + 9, py]) + ' A9,4 0 0 1 ' + P([px - 9, py]) + ' Z" fill="' + shirt + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
      if (!cook) s += '<path d="M' + P([px - 6.5, py - 12]) + ' H' + n(px + 4) + ' V' + n(py + 2) + ' H' + n(px - 6.5) + ' Z" fill="' + DARK.top + '" stroke="' + INK + '" stroke-width="1" stroke-linejoin="round"/>';
      var hx = px - 1, hy = py - 28, skin = i % 2 ? 'url(#ido-skin-light)' : 'url(#ido-skin-deep)';
      s += '<circle cx="' + n(hx) + '" cy="' + n(hy) + '" r="8" fill="' + skin + '" stroke="' + INK + '" stroke-width="1.4"/><circle cx="' + n(hx - 4.4) + '" cy="' + n(hy + 1.6) + '" r="1" fill="' + INK + '"/><circle cx="' + n(hx + .8) + '" cy="' + n(hy + 1.6) + '" r="1" fill="' + INK + '"/>';
      if (cook) s += '<path d="M' + P([hx - 6.6, hy - 3.6]) + ' V' + n(hy - 9) + ' C' + P([hx - 13, hy - 12]) + ' ' + P([hx - 8, hy - 19]) + ' ' + P([hx - 3.4, hy - 16.6]) + ' C' + P([hx - 1, hy - 21]) + ' ' + P([hx + 4, hy - 20]) + ' ' + P([hx + 4.6, hy - 16.4]) + ' C' + P([hx + 10, hy - 17.6]) + ' ' + P([hx + 12, hy - 11]) + ' ' + P([hx + 6.6, hy - 9]) + ' V' + n(hy - 3.6) + ' Q' + P([hx, hy - 1.4]) + ' ' + P([hx - 6.6, hy - 3.6]) + ' Z" fill="#fff" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
      else s += '<path d="M' + P([hx - 8, hy - .4]) + ' A8,8 0 0 1 ' + P([hx + 8, hy - .4]) + ' Q' + P([hx + 1, hy - 5]) + ' ' + P([hx - 8, hy - .4]) + ' Z" fill="#3b2a20" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    });
    return wrapG('ido-bench', s, o);
  }
  G.bench = function (x, y) { return { x: x, y: y, a: 64, t: 20, hu: 54, hv: 12 }; };

  // Oven: a large oven with a window, a display and two racks. In this course: something that a thread waits for: a slow
  // service, a database, its connection pool. A cook who waits for the oven needs no chopping board.
  // o: dishes (the number of the dishes inside, 0 to 10: two racks of five places), count (a short text on the display,
  //    3 characters at most), limit (a number on a round sign at the side: the largest number of users at one time),
  //    highlight, enter, dim.
  // (x, y) is the top-face centre (54 x 34, 54 high); floor at y + 54. Outline G.oven(x, y).
  function Oven(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 17, h = 54, s = '', k = Math.max(0, Math.min(10, o.dishes || 0));
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, { top: '#dfe4ea', side: '#b4bcc9' }, { sdy: 4, sw: 1.5 });
    var g = '<rect x="' + (-hu + 4) + '" y="3.4" width="' + (o.count != null && o.count !== '' ? 26 : 15) + '" height="13" rx="1.6" fill="#2b2833" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    if (o.count != null && o.count !== '') g += '<text x="-10" y="14.4" class="ido-t-obj" text-anchor="middle" font-size="12.6" font-weight="800" fill="#ffd27a">' + esc(o.count) + '</text>';
    else g += '<path d="M' + (-hu + 8) + ',10 h7" stroke="#ffd27a" stroke-width="2" stroke-linecap="round"' + NS + '/>';
    g += [9.5, 15.5, 21.5].map(function (q) { return '<circle cx="' + q + '" cy="10" r="2.3" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>'; }).join('');
    g += '<rect x="' + (-hu + 4) + '" y="20" width="' + (2 * hu - 8) + '" height="30" rx="2" fill="#8d96a5" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M-15,23 H15" stroke="' + INK + '" stroke-width="2.4" stroke-linecap="round"' + NS + '/>';
    g += '<rect x="' + (-hu + 8) + '" y="26.4" width="' + (2 * hu - 16) + '" height="21" rx="1.6" fill="' + (k ? '#f5a34a' : '#4a4552') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    g += '<path d="M' + (-hu + 9) + ',36.4 H' + (hu - 9) + ' M' + (-hu + 9) + ',46 H' + (hu - 9) + '" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1"' + NS + '/>';
    for (var i = 0; i < k; i++) g += '<path d="M' + n(-18.4 + (i % 5) * 7.5) + ',' + (i < 5 ? 36 : 45.6) + ' a3.3,5 0 0 1 6.6,0 Z" fill="#fbe3c0" stroke="' + INK + '" stroke-width=".9" stroke-linejoin="round"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.limit != null && o.limit !== '') s += '<g transform="matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')"><circle cx="0" cy="23" r="11.5" fill="#fff" stroke="#d8443b" stroke-width="4"/><circle cx="0" cy="23" r="13.5" fill="none" stroke="' + INK + '" stroke-width="1"' + NS + '/>' + txt(0, 27.8, o.limit, 13.5, { weight: 800, max: 17 }) + '</g>';
    return wrapG('ido-oven', s, o);
  }
  G.oven = function (x, y) { return { x: x, y: y, a: 44, t: 54, hu: 27, hv: 17 }; };

  // Chef: the cook of the object Cook with no station, on the floor level of Person and Waiter. In this course: a consumer
  // thread next to a Waiter, its producer.
  // o: shirt, skin, hair, glasses, face, highlight, enter, dim. (x, y) is the centre of the body, floor at y + 40.
  // Outline G.chef(x, y).
  function Chef(o) {
    o = o || {};
    return wrapG('ido-chef', Cook({ x: o.x, y: o.y + 38, station: 'none', shirt: o.shirt, skin: o.skin, hair: o.hair, glasses: o.glasses, face: o.face, highlight: o.highlight }), o);
  }
  G.chef = function (x, y) { return { x: x, y: y, a: 52, t: 31, parts: [{ hu: 10, hv: 10, t: 40 }] }; };

  // OrderScreen: the screen over the counter of a takeaway, with the number of a ticket and one word of state. In this
  // course: a Future and its state.
  // o: ticket (2 characters at most), word (the state, 9 characters at most, e.g. 'CANCELLED'), tone ('amber' default |
  //    'green' | 'red' | 'grey': the colour of the word), highlight, enter, dim.
  // (x, y) is the top-face centre of the screen; its face is along U; floor at y + 74. Outline G.orderScreen(x, y).
  function OrderScreen(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 42, hv = 3, h = 54, s = '';
    var C = { amber: '#ffd27a', green: '#8be09a', red: '#ff9a8f', grey: '#cfd3dc' };
    if (o.highlight) s += ring(x, y + 74, hu + 5, 17);
    [-1, 1].forEach(function (e) { var c = Q(x, y + h, e * (hu - 8), 0); s += prism(c[0], c[1] + 16, 5, 9, 4, 'slab', { sdy: 2, sw: 1.2 }) + prism(c[0], c[1], 2, 2, 17, DARK, { shadow: false, sw: 1.1 }); });
    s += prism(x, y, hu, hv, h, DARK, { shadow: false, sw: 1.4 });
    var g = '<rect x="' + (-hu + 3) + '" y="3" width="' + (2 * hu - 6) + '" height="48" rx="2" fill="#1c1a24" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    if (o.ticket != null && o.ticket !== '') g += '<text x="0" y="25" class="ido-t-obj" text-anchor="middle" font-size="21" font-weight="800" fill="#fff">' + esc(o.ticket) + '</text>';
    g += '<path d="M' + (-hu + 8) + ',30.6 H' + (hu - 8) + '" stroke="#fff" stroke-opacity=".3" stroke-width="1"' + NS + '/>';
    if (o.word) g += '<text x="0" y="43.6" class="ido-t-obj" text-anchor="middle" font-size="12.2" font-weight="800" fill="' + (C[o.tone] || C.amber) + '">' + esc(o.word) + '</text>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-orderscreen', s, o);
  }
  G.orderScreen = function (x, y) { return { x: x, y: y, a: 45, t: 74, parts: [{ hu: 42, hv: 3, t: 54 }] }; };

  // Hob: a wide hob with six places for pots, and a kitchen timer that can stand in the last place. In this course: the
  // coroutines of one cook, and the timer that resumes them.
  // o: pots (a list for the places, 6 at most, the back row from the left first: 'boil' steam | 'still' a lid | 'burnt'
  //    dark smoke | '' an empty place), timer ('set' | 'ring': a timer in the last place), highlight, enter, dim.
  // (x, y) is the top-face centre (64 x 44, 26 high); floor at y + 26. Outline G.hob(x, y).
  function Hob(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 22, h = 26, s = '', list = (o.pots || []).slice(0, 6);
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, 'slab', { sdy: 4, sw: 1.5 });
    var g = '';
    [-20, 0, 20].forEach(function (u) { g += '<circle cx="' + u + '" cy="13" r="4" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M' + u + ',13 V9.8" stroke="' + INK + '" stroke-width="1.4"' + NS + '/>'; });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    s += prism(x, y - 1.5, hu - 3, hv - 3, 1.5, DARK, { shadow: false, sw: 1 });
    for (var i = 0; i < 6; i++) {
      var u = (i % 3 - 1) * 19, v = i < 3 ? 10 : -10, c = Q(x, y - 1.5, u, v), kind = list[i];
      if (i === 5 && o.timer) {
        var r = o.timer === 'ring', b = Q(x, y - 1.5, u, v, 3);
        s += cyl(b[0], b[1], 7.4, 3, DARK, { shadow: false, sw: 1.1 }) + '<path d="M' + P([b[0] - 7, b[1]]) + ' C' + P([b[0] - 7, b[1] - 15]) + ' ' + P([b[0] + 7, b[1] - 15]) + ' ' + P([b[0] + 7, b[1]]) + ' A7,3.5 0 0 1 ' + P([b[0] - 7, b[1]]) + ' Z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M' + P([b[0], b[1] - 11.4]) + ' v-4 M' + P([b[0] - 3.4, b[1] - 15]) + ' h6.8" stroke="' + INK + '" stroke-width="2.6" stroke-linecap="round"/><path d="M' + P([b[0] - 3.6, b[1] - 4]) + ' q1,-4 3.4,-4.8" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="1.8" stroke-linecap="round"/>';
        if (r) s += '<path d="M' + P([b[0] - 9, b[1] - 15]) + ' q-4,4 -2.4,9 M' + P([b[0] + 9, b[1] - 15]) + ' q4,4 2.4,9 M' + P([b[0] - 14, b[1] - 18]) + ' q-5.6,6 -3,13 M' + P([b[0] + 14, b[1] - 18]) + ' q5.6,6 3,13" fill="none" stroke="#d98a1f" stroke-width="1.8" stroke-linecap="round"/>';
        continue;
      }
      if (!kind) { s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="8" ry="4" fill="none" stroke="#8d86a0" stroke-width="1.3"/>'; continue; }
      var t = [c[0], c[1] - 11], burnt = kind === 'burnt';
      s += '<path d="M' + P([t[0] - 13, t[1] + 2.4]) + ' h26" stroke="' + INK + '" stroke-width="4" stroke-linecap="round"/>';
      s += cyl(t[0], t[1], 9.4, 11, burnt ? DARK : { top: '#e8edf3', side: '#b9c6d6' }, { shadow: false, sw: 1.3 });
      s += '<ellipse cx="' + n(t[0]) + '" cy="' + n(t[1]) + '" rx="7.4" ry="3.6" fill="' + (burnt ? '#1d1a22' : kind === 'still' ? '#cfd9e4' : '#f0a04b') + '" stroke="' + INK + '" stroke-width="1"/>';
      if (kind === 'still') s += '<circle cx="' + n(t[0]) + '" cy="' + n(t[1] - 1.6) + '" r="2" fill="' + DARK.top + '" stroke="' + INK + '" stroke-width="1"/>';
      else s += '<path d="M' + P([t[0] - 3, t[1] - 5]) + ' q-3,-4 0,-7 t0,-7 M' + P([t[0] + 3.4, t[1] - 5]) + ' q-3,-4 0,-7 t0,-7" fill="none" stroke="' + (burnt ? '#c0392b' : '#a39aa8') + '" stroke-width="' + (burnt ? 2.4 : 1.7) + '" stroke-linecap="round"/>';
    }
    return wrapG('ido-hob', s, o);
  }
  G.hob = function (x, y) { return { x: x, y: y, a: 34, t: 26, hu: 32, hv: 22 }; };

  // RecipeBook: an open recipe book that stands on a wooden rest, with its pages along U. In this course: the steps of a
  // suspend function; the red bookmark is its continuation.
  // o: mark (the text on the bookmark: the number of the next step, 2 characters at most; none: no bookmark), highlight,
  //    enter, dim. (x, y) is the top edge of the book; floor at y + 46. Outline G.recipeBook(x, y).
  function RecipeBook(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 3, h = 40, s = '', m = o.mark != null && o.mark !== '';
    if (o.highlight) s += ring(x, y + h + 6, hu + 7, 17);
    s += prism(x, y + h, hu - 6, 10, 6, WOOD, { sdy: 3, sw: 1.3 });
    s += prism(x, y, hu, hv, h, { top: '#e08a7d', side: '#c9584a' }, { shadow: false, sw: 1.4 });
    var g = '<path d="M-29,4 Q-15,0.6 0,4.6 Q15,0.6 29,4 V36 Q15,32.6 0,36.6 Q-15,32.6 -29,36 Z" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"' + NS + '/><path d="M0,4.6 V36.6" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
    g += '<circle cx="-15" cy="12.4" r="5.4" fill="#f0a04b" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M-22.6,12.4 h2 M-9.4,12.4 h2" stroke="' + INK + '" stroke-width="1.6" stroke-linecap="round"' + NS + '/>';
    g += '<path d="M-25,22 H-5 M-25,26.4 H-5 M-25,30.8 H-11 M' + (m ? '19' : '5') + ',10 H25 M' + (m ? '19' : '5') + ',15 H25 M' + (m ? '19' : '5') + ',20 H25 M' + (m ? '19' : '5') + ',25 H25 M5,30.4 H19" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.2" stroke-linecap="round"' + NS + '/>';
    if (m) g += '<path d="M3,-7 H17 V26 L10,21 L3,26 Z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"' + NS + '/><circle cx="10" cy="10.6" r="6.4" fill="#fff" stroke="' + INK + '" stroke-width="1"' + NS + '/>' + txt(10, 15, o.mark, 12.6, { weight: 800, max: 11 });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-recipebook', s, o);
  }
  G.recipeBook = function (x, y) { return { x: x, y: y, a: 36, t: 46, parts: [{ hu: 32, hv: 3, t: 40 }, { z: 40, hu: 26, hv: 10, t: 6 }] }; };

  // Telephone: a telephone on a small table. In this course: a call to a library or a service, and its callback.
  // o: state 'down' (default) | 'ring' (the callback comes) | 'up' (no receiver: somebody is on the line), highlight,
  //    enter, dim. (x, y) is the top-face centre of the telephone; floor at y + 38. Outline G.telephone(x, y).
  function Telephone(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', RED = { top: '#8fbbe8', side: '#5d8fc7' };
    if (o.highlight) s += ring(x, y + 38, 28, 24);
    [[-15, 11], [-15, -11], [15, 11], [15, -11]].forEach(function (q) { var c = Q(x, y + 14, q[0], q[1]); s += prism(c[0], c[1], 1.8, 1.8, 24, WOOD, { shadow: false, sw: 1.1 }); });
    s += prism(x, y + 11, 20, 16, 4, WOOD, { sw: 1.3 });
    s += prism(x, y, 13, 10, 11, RED, { shadow: false, sw: 1.4 });
    var g = '<circle cx="0" cy="2" r="5.6" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><circle cx="0" cy="2" r="1.7" fill="' + INK + '"/>';
    s += '<g transform="' + onTop(x, y) + '">' + g + '</g>';
    if (o.state !== 'up') {
      var a = Q(x, y, -14, 5, 6), b = Q(x, y, 14, 5, 6), lift = o.state === 'ring' ? 4 : 0;
      s += '<path d="M' + P([a[0], a[1] - lift]) + ' L' + P([b[0], b[1] - lift]) + '" stroke="' + INK + '" stroke-width="9" stroke-linecap="round"/><path d="M' + P([a[0], a[1] - lift]) + ' L' + P([b[0], b[1] - lift]) + '" stroke="#5d8fc7" stroke-width="6.2" stroke-linecap="round"/>';
      [a, b].forEach(function (p) { s += '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1] + 2.4 - lift) + '" rx="6.6" ry="4.4" fill="#5d8fc7" stroke="' + INK + '" stroke-width="1.3"/>'; });
    }
    if (o.state === 'ring') s += '<path d="M' + P([x - 22, y - 22]) + ' q-5,7 -2.4,15 M' + P([x - 28, y - 25]) + ' q-7,10 -3.4,21 M' + P([x + 22, y - 18]) + ' q5,7 2.4,15 M' + P([x + 28, y - 21]) + ' q7,10 3.4,21" fill="none" stroke="#d98a1f" stroke-width="1.9" stroke-linecap="round"/>';
    return wrapG('ido-telephone', s, o);
  }
  G.telephone = function (x, y) { return { x: x, y: y, a: 18, t: 38, hu: 20, hv: 16 }; };

  // Stall: a market stall with a striped awning and a crate of tomatoes. In this course: a slow service that does its own
  // work while a coroutine waits for it.
  // o: mat (the colour of the stripes, default red), answer (true: a green price tag hangs at the front), closed (true: the
  //    shutter is down, a red sign: the call fails), highlight, enter, dim.
  // (x, y) is the centre of the awning; floor at y + 56. Outline G.stall(x, y).
  function Stall(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 28, hv = 18, s = '', col = o.mat || '#e5534b';
    if (o.highlight) s += ring(x, y + 56, hu + 7, hv + 8);
    [[-hu + 4, hv - 3], [hu - 4, hv - 3]].forEach(function (q) { var c = Q(x, y + 6, q[0], q[1]); s += prism(c[0], c[1], 1.8, 1.8, 50, WOOD, { shadow: false, sw: 1.1 }); });
    s += prism(x, y + 36, hu - 2, hv - 4, 20, WOOD, { sdy: 4, sw: 1.4 });
    if (!o.closed) {
      var c0 = Q(x, y + 36, 0, 0); s += prism(c0[0], c0[1] - 5, hu - 7, hv - 8, 5, { top: '#b98a52', side: '#9a6f3f' }, { shadow: false, sw: 1.2 });
      for (var r = 0; r < 2; r++) for (var i = 0; i < 5; i++) { var t = Q(x, y + 30, -15 + i * 7.5, 4 - r * 8); s += '<circle cx="' + n(t[0]) + '" cy="' + n(t[1] - 2) + '" r="4.5" fill="#e8604c" stroke="' + INK + '" stroke-width="1.1"/><path d="M' + P([t[0] - 1.6, t[1] - 5.4]) + ' h3.2" stroke="#3f7d3a" stroke-width="2" stroke-linecap="round"/>'; }
    }
    [[-hu + 4, -hv + 3], [hu - 4, -hv + 3]].forEach(function (q) { var c = Q(x, y + 6, q[0], q[1]); s += prism(c[0], c[1], 1.8, 1.8, 50, WOOD, { shadow: false, sw: 1.1 }); });
    if (o.closed) s += '<g transform="' + onLeft(x, y + 8, hv - 3) + '"><rect x="' + (-hu + 4) + '" y="0" width="' + (2 * hu - 8) + '" height="30" fill="#c9c4bc" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-22,6 H22 M-22,12 H22 M-22,18 H22 M-22,24 H22" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1"' + NS + '/><circle cx="0" cy="15" r="10.5" fill="#d8443b" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><rect x="-6.4" y="12.8" width="12.8" height="4.4" rx="1" fill="#fff"/></g>';
    // the awning: a flat roof with stripes and a scalloped front edge
    s += prism(x, y, hu + 3, hv + 3, 6, { top: '#fffaf2', side: '#e9dfd2' }, { shadow: false, sw: 1.4 });
    var g = ''; for (var k = 0; k < 4; k++) g += '<rect x="' + n(-hu - 3 + k * 2 * 7.75) + '" y="' + (-hv - 3) + '" width="7.75" height="' + (2 * hv + 6) + '" fill="' + col + '"/>';
    s += '<g transform="' + onTop(x, y) + '">' + g + '<rect x="' + (-hu - 3) + '" y="' + (-hv - 3) + '" width="' + (2 * hu + 6) + '" height="' + (2 * hv + 6) + '" fill="none" stroke="' + INK + '" stroke-width="1.4"' + NS + '/></g>';
    var e = ''; for (var j = 0; j < 8; j++) e += '<path d="M' + n(-hu - 3 + j * 7.75) + ',0 h7.75 v8 a3.875,4 0 0 1 -7.75,0 Z" fill="' + (j % 2 ? '#fffaf2' : col) + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv + 3) + '">' + e + '</g>';
    if (o.answer) s += '<g transform="' + onLeft(x, y + 6, hv + 3) + '"><path d="M-9,13 H15 V30 H-9 L-15,21.5 Z" fill="#5fae52" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"' + NS + '/><path d="M-4,21.6 L1,26 L10,16.6" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"' + NS + '/></g>';
    return wrapG('ido-stall', s, o);
  }
  G.stall = function (x, y) { return { x: x, y: y, a: 20, t: 56, hu: 31, hv: 21 }; };

  // DinnerTable: a table with a cloth, for the plates of one course, or for a note that all persons in the kitchen can
  // read. In this course: a scope that ends when each child is done, or the place of a cancel.
  // o: plates (a list, 4 at most: 'empty' | 'full' | 'cover' a silver lid), note (a short word on a red card, 5 characters
  //    at most), highlight, enter, dim. (x, y) is the top-face centre (56 x 44, 24 high); floor at y + 24.
  // Outline G.dinnerTable(x, y).
  function DinnerTable(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 28, hv = 22, s = '', list = (o.plates || []).slice(0, 4);
    if (o.highlight) s += ring(x, y + 24, hu + 8, hv + 8);
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var c = Q(x, y + 6, q[0], q[1]); s += prism(c[0], c[1], 2.4, 2.4, 18, WOOD, { shadow: false, sw: 1.1 }); });
    s += prism(x, y, hu, hv, 9, { top: '#fffaf2', side: '#dfe7f1' }, { sdy: 16, sw: 1.4 });
    list.forEach(function (k, i) {
      var c = Q(x, y, i % 2 ? 13 : -13, i < 2 ? 10 : -10), e = function (dy, rx, ry, f, w) { return '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - dy) + '" rx="' + rx + '" ry="' + ry + '" fill="' + f + '" stroke="' + INK + '" stroke-width="' + w + '"/>'; };
      if (!k) return;
      s += e(0, 11, 5.4, '#c9d6e6', 1.2) + e(1.4, 11, 5.4, '#f7fafd', 1.2) + e(1.4, 7, 3.3, '#e3eaf3', .9);
      if (k === 'full') s += '<path d="M' + P([c[0] - 6, c[1] - 1.6]) + ' q1,-7 6,-7 t6,7 q-6,3 -12,0 Z" fill="#f0a04b" stroke="' + INK + '" stroke-width="1.1"/><circle cx="' + n(c[0] + 2.4) + '" cy="' + n(c[1] - 6.4) + '" r="2.2" fill="#6aa84f" stroke="' + INK + '" stroke-width=".9"/>';
      if (k === 'cover') s += '<path d="M' + P([c[0] - 8.6, c[1] - 1.4]) + ' C' + P([c[0] - 8.6, c[1] - 15]) + ' ' + P([c[0] + 8.6, c[1] - 15]) + ' ' + P([c[0] + 8.6, c[1] - 1.4]) + ' A8.6,4 0 0 1 ' + P([c[0] - 8.6, c[1] - 1.4]) + ' Z" fill="#cfd9e4" stroke="' + INK + '" stroke-width="1.3"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 12.8) + '" r="2" fill="#efb041" stroke="' + INK + '" stroke-width="1"/>';
    });
    if (o.note) {
      var b = Q(x, y, 0, 0); s += prism(b[0], b[1] - 2, 6, 5, 2, DARK, { shadow: false, sw: 1 });
      s += '<g transform="' + onLeft(b[0], b[1] - 26, 0) + '"><rect x="-21" y="0" width="42" height="24" rx="2" fill="#e5534b" stroke="' + INK + '" stroke-width="1.4"' + NS + '/><rect x="-18.4" y="2.6" width="36.8" height="18.8" rx="1.2" fill="#fff" stroke="' + INK + '" stroke-width=".8"' + NS + '/>' + txt(0, 16.8, o.note, 13, { weight: 800, max: 33 }) + '</g>';
    }
    return wrapG('ido-dinnertable', s, o);
  }
  G.dinnerTable = function (x, y) { return { x: x, y: y, a: 26, t: 24, hu: 28, hv: 22 }; };

  // Trolley: a serving trolley with three places for dishes. In this course: a node of the job tree that waits for its
  // children.
  // o: dishes (a list of 3: 'cover' a dish under a silver lid, '' an empty place), off (true: a red no-entry sign: the
  //    course is cancelled), highlight, enter, dim.
  // (x, y) is the top-face centre (64 x 30, 34 high); floor at y + 38. Outline G.trolley(x, y).
  function Trolley(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 15, s = '', list = o.dishes || [];
    if (o.highlight) s += ring(x, y + 38, hu + 8, hv + 8);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 39) + '" rx="40" ry="17" fill="' + SHADOW + '" opacity=".18" filter="url(#ido-blur-md)"/>';
    var legs = [[-hu + 3, hv - 3], [hu - 3, hv - 3], [-hu + 3, -hv + 3], [hu - 3, -hv + 3]];
    var leg = function (q) { var c = Q(x, y + 4, q[0], q[1]); s += prism(c[0], c[1], 1.8, 1.8, 28, 'slab', { shadow: false, sw: 1.1 }) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] + 31) + '" rx="3.4" ry="4" fill="' + DARK.top + '" stroke="' + INK + '" stroke-width="1.2"/>'; };
    leg(legs[0]); leg(legs[1]);
    s += prism(x, y + 22, hu - 2, hv - 2, 3, WOOD, { shadow: false, sw: 1.2 });
    leg(legs[2]); leg(legs[3]);
    s += prism(x, y, hu, hv, 5, WOOD, { shadow: false, sw: 1.4 });
    [-20, 0, 20].forEach(function (u, i) {
      var c = Q(x, y, u, 0);
      s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="11" ry="5.4" fill="' + (list[i] ? '#f7fafd' : 'none') + '" stroke="' + INK + '" stroke-opacity="' + (list[i] ? 1 : .35) + '" stroke-width="1.2"' + (list[i] ? '' : ' stroke-dasharray="2.4 2.4"') + '/>';
      if (list[i]) s += '<path d="M' + P([c[0] - 9, c[1] - .6]) + ' C' + P([c[0] - 9, c[1] - 16]) + ' ' + P([c[0] + 9, c[1] - 16]) + ' ' + P([c[0] + 9, c[1] - .6]) + ' A9,4.2 0 0 1 ' + P([c[0] - 9, c[1] - .6]) + ' Z" fill="#cfd9e4" stroke="' + INK + '" stroke-width="1.4"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 13.6) + '" r="2.2" fill="#efb041" stroke="' + INK + '" stroke-width="1.1"/><path d="M' + P([c[0] - 5.4, c[1] - 4]) + ' q.6,-5 4,-6.6" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>';
    });
    if (o.off) { var b = Q(x, y, 0, 0); s += '<path d="M' + P([b[0], b[1]]) + ' v-12" stroke="' + INK + '" stroke-width="2.4"/><circle cx="' + n(b[0]) + '" cy="' + n(b[1] - 22) + '" r="11" fill="#d8443b" stroke="' + INK + '" stroke-width="1.4"/><rect x="' + n(b[0] - 6.6) + '" y="' + n(b[1] - 24.2) + '" width="13.2" height="4.4" rx="1" fill="#fff"/>'; }
    return wrapG('ido-trolley', s, o);
  }
  G.trolley = function (x, y) { return { x: x, y: y, a: 42, t: 38, hu: 32, hv: 15 }; };

  // Burner: a small stove with one large pot. In this course: one coroutine, a child in the job tree.
  // o: state 'on' (default: flames and steam) | 'off' (no flame, a lid) | 'burnt' (red smoke) | 'done' (a green tick: the
  //    child is complete), mat (the pot: a colour pair), highlight, enter, dim.
  // (x, y) is the top-face centre (40 x 40, 24 high); floor at y + 24. Outline G.burner(x, y).
  function Burner(o) {
    o = o || {}; var x = o.x, y = o.y, h = 24, s = '', st = o.state || 'on', burnt = st === 'burnt', on = st === 'on' || burnt;
    if (o.highlight) s += ring(x, y + h, 27, 27);
    s += prism(x, y, 20, 20, h, 'slab', { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, 20) + '"><circle cx="-9" cy="11" r="4" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-9,11 ' + (on ? 'L-6.4,8.6' : 'V7.8') + '" stroke="' + INK + '" stroke-width="1.5"' + NS + '/><path d="M2,11 H12" stroke="' + (on ? '#e5534b' : '#a49daa') + '" stroke-width="3" stroke-linecap="round"' + NS + '/></g>';
    s += prism(x, y - 1.5, 17.5, 17.5, 1.5, DARK, { shadow: false, sw: 1 });
    if (on) [-9, -3, 3, 9].forEach(function (d) { s += '<path d="M' + P([x + d - 2.6, y + 3 - Math.abs(d) * .25]) + ' q2.6,-8 2.6,-8 q0,0 2.6,8 Z" fill="' + (burnt ? '#e5534b' : '#efb041') + '" stroke="' + INK + '" stroke-width=".9" stroke-linejoin="round"/>'; });
    var ty = y - 20, pot = burnt ? DARK : o.mat || { top: '#e8edf3', side: '#9fb6d0' };
    s += '<path d="M' + P([x - 19, ty + 4]) + ' h38" stroke="' + INK + '" stroke-width="4.6" stroke-linecap="round"/>';
    s += cyl(x, ty, 14, 17, pot, { shadow: false, sw: 1.5 });
    if (on) {
      s += '<ellipse cx="' + n(x) + '" cy="' + n(ty) + '" rx="11.4" ry="5.6" fill="' + (burnt ? '#1d1a22' : '#f0a04b') + '" stroke="' + INK + '" stroke-width="1.1"/>';
      s += '<path d="M' + P([x - 6, ty - 6]) + ' q-4,-5 0,-9 t0,-9 M' + P([x, ty - 8]) + ' q-4,-5 0,-9 t0,-9 M' + P([x + 6, ty - 6]) + ' q-4,-5 0,-9 t0,-9" fill="none" stroke="' + (burnt ? '#c0392b' : '#a39aa8') + '" stroke-width="' + (burnt ? 3 : 1.9) + '" stroke-linecap="round"/>';
    } else {
      s += '<ellipse cx="' + n(x) + '" cy="' + n(ty - .6) + '" rx="14" ry="6.8" fill="#dbe3ec" stroke="' + INK + '" stroke-width="1.3"/><circle cx="' + n(x) + '" cy="' + n(ty - 3.4) + '" r="3" fill="' + DARK.top + '" stroke="' + INK + '" stroke-width="1.1"/>';
      if (st === 'done') s += '<circle cx="' + n(x) + '" cy="' + n(ty - 17) + '" r="9.4" fill="#5fae52" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([x - 4.4, ty - 17]) + ' l3.2,3.4 l5.8,-6.6" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>';
    }
    return wrapG('ido-burner', s, o);
  }
  G.burner = function (x, y) { return { x: x, y: y, a: 48, t: 24, hu: 20, hv: 20 }; };

  // House: the small house of a neighbour, with a chimney. In this course: work outside the job tree, which nobody here
  // can see or stop (GlobalScope).
  // o: smoke (true: a pot still cooks in the house), highlight, enter, dim.
  // (x, y) is the centre of the walls at their top; floor at y + 34, the ridge at y - 26. Outline G.house(x, y).
  function House(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 21, h = 34, s = '', WALL = { top: '#f3e3c8', side: '#e0c79d' };
    if (o.highlight) s += ring(x, y + h, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, h, WALL, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, hv) + '"><path d="M-20,34 V13 H-7 V34 Z" fill="#8a5a3c" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><circle cx="-10" cy="24" r="1.4" fill="#efb041"/><rect x="2" y="10" width="17" height="13" rx="1" fill="' + (o.smoke ? '#ffd27a' : '#9fb3c4') + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M10.5,10 V23 M2,16.5 H19" stroke="' + INK + '" stroke-width="1"' + NS + '/></g>';
    // the roof: the ridge is along U
    var ov = 5, r0 = Q(x, y, -hu - ov, 0, 26), r1 = Q(x, y, hu + ov, 0, 26), f0 = Q(x, y, -hu - ov, -hv - ov, -3), f1 = Q(x, y, hu + ov, -hv - ov, -3), b1 = Q(x, y, hu + ov, hv + ov, -3), b0 = Q(x, y, -hu - ov, hv + ov, -3);
    s += '<path d="' + poly([r0, r1, b1, b0]) + '" fill="#b94a3e" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    s += '<path d="' + poly([Q(x, y, hu, -hv, 0), Q(x, y, hu, hv, 0), Q(x, y, hu, 0, 23)]) + '" fill="#d3b482" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    s += '<path d="' + poly([r0, r1, f1, f0]) + '" fill="#e07060" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    [1, 2].forEach(function (k) { var a = [r0[0] + (f0[0] - r0[0]) * k / 3, r0[1] + (f0[1] - r0[1]) * k / 3], b = [r1[0] + (f1[0] - r1[0]) * k / 3, r1[1] + (f1[1] - r1[1]) * k / 3]; s += '<path d="M' + P(a) + ' L' + P(b) + '" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1.1"/>'; });
    var c = Q(x, y, -14, -6, 36); s += prism(c[0], c[1], 5, 5, 16, { top: '#c98a6a', side: '#a8674a' }, { shadow: false, sw: 1.3 });
    if (o.smoke) s += '<path d="M' + P([c[0], c[1] - 4]) + ' q-6,-5 0,-10 t0,-10 t4,-8" fill="none" stroke="#a39aa8" stroke-width="3.4" stroke-linecap="round"/>';
    return wrapG('ido-house', s, o);
  }
  G.house = function (x, y) { return { x: x, y: y, a: 48, t: 34, hu: 27, hv: 21 }; };

  // HelperRow: three helpers in a row, behind a counter with cutting boards or on a bench. In this course: the threads of
  // a dispatcher: the boards are Dispatchers.Default, the bench is Dispatchers.IO.
  // o: place 'boards' (default) | 'bench', people (a list of 3: 'chop' | 'wait' with a red clock over the head | 'idle' | ''
  //    an empty place), limit (a number on a round sign at the side, 3 characters at most), highlight, enter, dim.
  // (x, y) is the top-face centre of the counter or of the seat (76 x 26); floor at y + 24. Outline G.helperRow(x, y).
  function HelperRow(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 38, hv = 13, h = 24, s = '', bench = o.place === 'bench', list = o.people || ['idle', 'idle', 'idle'];
    var SKIN = ['deep', 'light', 'mid'], HAIR = ['#1f1a17', '#a5632f', '#3b2a20'], SHIRT = ['#9fd28f', '#f3c48f', '#a9cdf2'];
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 9);
    var body = function (i, px, py) {
      var who = list[i], t = '', hx = px - 1, hy = py - 27;
      t += '<path d="M' + P([px - 9, py]) + ' L' + P([px - 9, py - 14]) + ' C' + P([px - 9, py - 22]) + ' ' + P([px + 9, py - 22]) + ' ' + P([px + 9, py - 14]) + ' L' + P([px + 9, py]) + ' A9,4 0 0 1 ' + P([px - 9, py]) + ' Z" fill="' + SHIRT[i] + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
      t += '<circle cx="' + n(hx) + '" cy="' + n(hy) + '" r="8" fill="url(#ido-skin-' + SKIN[i] + ')" stroke="' + INK + '" stroke-width="1.4"/>';
      var e = who === 'wait' ? 2.4 : -2;
      t += '<circle cx="' + n(hx + e - 2.6) + '" cy="' + n(hy + (who === 'wait' ? .4 : 2)) + '" r="1" fill="' + INK + '"/><circle cx="' + n(hx + e + 2.6) + '" cy="' + n(hy + (who === 'wait' ? .4 : 2)) + '" r="1" fill="' + INK + '"/>';
      t += '<path d="M' + P([hx - 8, hy - .4]) + ' A8,8 0 0 1 ' + P([hx + 8, hy - .4]) + ' Q' + P([hx + 1, hy - 5]) + ' ' + P([hx - 8, hy - .4]) + ' Z" fill="' + HAIR[i] + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
      if (who === 'wait') t += '<circle cx="' + n(hx) + '" cy="' + n(hy - 17) + '" r="6.6" fill="#fff" stroke="#d8443b" stroke-width="2.2"/><path d="M' + P([hx, hy - 20.6]) + ' v3.8 h2.8" fill="none" stroke="#d8443b" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>';
      return t;
    };
    var spot = function (i, v) { return Q(x, y, (i - 1) * 25, v); };
    if (bench) {
      [-1, 1].forEach(function (e) { var c = Q(x, y + 4, e * (hu - 8), 0); s += prism(c[0], c[1], 3, hv - 3, 20, 'slab', { sdy: 3, sw: 1.2 }); });
      s += prism(x, y, hu, hv, 4, WOOD, { shadow: false, sw: 1.4 });
      for (var i = 0; i < 3; i++) if (list[i]) {
        var p = spot(i, 2), L = '';
        [5, -3].forEach(function (d) {
          var a = [p[0] + d * .9, p[1] - 2 + d * .45], k = [a[0] - 10, a[1] + 5], f = [k[0], k[1] + 14], pth = 'M' + P(a) + ' L' + P(k) + ' L' + P(f);
          L += '<path d="' + pth + '" fill="none" stroke="' + INK + '" stroke-width="7.4" stroke-linecap="round" stroke-linejoin="round"/><path d="' + pth + '" fill="none" stroke="#585e72" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><ellipse cx="' + n(f[0] - 1.6) + '" cy="' + n(f[1] + 2) + '" rx="4.2" ry="2.3" fill="' + INK + '"/>';
        });
        s += L + body(i, p[0], p[1]);
      }
    } else {
      for (var j = 0; j < 3; j++) if (list[j]) { var q = spot(j, 19); s += body(j, q[0], q[1] + 2); }
      s += prism(x, y, hu, hv, h, WOOD, { sdy: 4, sw: 1.5 });
      for (var b = 0; b < 3; b++) {
        var c = spot(b, 0); s += prism(c[0], c[1] - 2, 10, 9, 2, { top: '#f7e8c8', side: '#d9bd8c' }, { shadow: false, sw: 1.1 });
        if (list[b] === 'chop') [[-4, 3], [0, 3], [4, 3], [-4, -2], [0, -2]].forEach(function (z) { var r = Q(c[0], c[1] - 2, z[0], z[1]); s += '<ellipse cx="' + n(r[0]) + '" cy="' + n(r[1] - .8) + '" rx="2.2" ry="1.3" fill="#f08a3c" stroke="' + INK + '" stroke-width=".8"/>'; });
        var k0 = Q(c[0], c[1] - 2, 7, -6), k1 = Q(c[0], c[1] - 2, 7, 2), k2 = Q(c[0], c[1] - 2, 7, 6.6);
        s += '<path d="M' + P(k0) + ' L' + P(k1) + '" stroke="' + INK + '" stroke-width="3.4" stroke-linecap="round"/><path d="M' + P(k0) + ' L' + P(k1) + '" stroke="#dfe5ec" stroke-width="1.7" stroke-linecap="round"/><path d="M' + P(k1) + ' L' + P(k2) + '" stroke="' + INK + '" stroke-width="4" stroke-linecap="round"/>';
      }
    }
    if (o.limit != null && o.limit !== '') s += '<g transform="matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')"><circle cx="2" cy="11" r="' + (String(o.limit).length > 2 ? 15.6 : 12.6) + '" fill="#fff" stroke="#d8443b" stroke-width="3.6"/><circle cx="2" cy="11" r="' + (String(o.limit).length > 2 ? 17.4 : 14.4) + '" fill="none" stroke="' + INK + '" stroke-width="1"/>' + txt(2, 15.6, o.limit, 12.8, { weight: 800, max: String(o.limit).length > 2 ? 27 : 20 }) + '</g>';
    return wrapG('ido-helperrow', s, o);
  }
  G.helperRow = function (x, y) { return { x: x, y: y, a: 50, t: 24, hu: 38, hv: 13 }; };

  // FrontDoor: a front door in its frame, with a mat. In this course: the place where the answer of a slow system comes
  // in. A helper who waits for it blocks a thread.
  // o: open (true: the door is open), parcel (true: a parcel on the mat), highlight, enter, dim.
  // (x, y) is the top edge of the frame; its face is along U; floor at y + 66. Outline G.frontDoor(x, y).
  function FrontDoor(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 22, hv = 3, h = 66, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 9, 20);
    s += prism(x, y, hu, hv, h, { top: '#e8d4b4', side: '#d0b083' }, { sdy: 4, sw: 1.5 });
    var g = '<rect x="-16" y="7" width="32" height="' + (h - 7) + '" fill="' + (o.open ? '#ffe9b8' : '#4f8f6b') + '" stroke="' + INK + '" stroke-width="1.3"' + NS + '/>';
    if (!o.open) g += '<rect x="-11" y="12" width="22" height="16" rx="1" fill="#cfe6f1" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M0,12 V28" stroke="' + INK + '" stroke-width="1"' + NS + '/><rect x="-11" y="35" width="22" height="18" rx="1" fill="none" stroke="' + INK + '" stroke-opacity=".55" stroke-width="1.1"' + NS + '/><circle cx="12" cy="36" r="2.2" fill="#efb041" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.open) { var a = Q(x, y + 7, -16, -hv), b = Q(x, y + 7, -16, -hv - 24); s += '<path d="' + poly([a, b, [b[0], b[1] + h - 7], [a[0], a[1] + h - 7]]) + '" fill="#4f8f6b" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><circle cx="' + n(b[0] + 5) + '" cy="' + n(b[1] + 26) + '" r="2.2" fill="#efb041" stroke="' + INK + '" stroke-width="1"/>'; }
    var m = Q(x, y + h, 0, -14); s += '<path d="' + poly([Q(m[0], m[1], -15, -7), Q(m[0], m[1], -15, 7), Q(m[0], m[1], 15, 7), Q(m[0], m[1], 15, -7)]) + '" fill="#b98a6a" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    if (o.parcel) { var q = Q(x, y + h, 2, -14, 13); s += prism(q[0], q[1], 9, 8, 13, { top: '#f3d3a4', side: '#dcae72' }, { shadow: false, sw: 1.3 }) + '<path d="M' + P(Q(q[0], q[1], 0, -8)) + ' L' + P(Q(q[0], q[1], 0, 8)) + '" stroke="#e5534b" stroke-width="2.4"/>'; }
    return wrapG('ido-frontdoor', s, o);
  }
  G.frontDoor = function (x, y) { return { x: x, y: y, a: 14, t: 66, parts: [{ hu: 22, hv: 3, t: 66 }] }; };

  // NotedDish: a dish under a lid on a small table, with a paper note at its front. In this course: a coroutine and its
  // context, which travels with it.
  // o: note (a short word on the note, 5 characters at most; none: lines), mat (the table), highlight, enter, dim.
  // (x, y) is the top-face centre of the table (40 x 36, 26 high); floor at y + 26. Outline G.notedDish(x, y).
  function NotedDish(o) {
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += ring(x, y + 26, 28, 26);
    s += prism(x, y, 20, 18, 26, o.mat || 'slab', { sdy: 4, sw: 1.5 });
    var cy = y - 2;
    s += '<ellipse cx="' + n(x) + '" cy="' + n(cy + 1.6) + '" rx="20" ry="9.4" fill="#c9d6e6" stroke="' + INK + '" stroke-width="1.3"/><ellipse cx="' + n(x) + '" cy="' + n(cy) + '" rx="20" ry="9.4" fill="#f7fafd" stroke="' + INK + '" stroke-width="1.3"/>';
    s += '<path d="M' + P([x - 15.6, cy - .6]) + ' C' + P([x - 15.6, cy - 25]) + ' ' + P([x + 15.6, cy - 25]) + ' ' + P([x + 15.6, cy - .6]) + ' A15.6,7.2 0 0 1 ' + P([x - 15.6, cy - .6]) + ' Z" fill="#cfd9e4" stroke="' + INK + '" stroke-width="1.6"/><circle cx="' + n(x) + '" cy="' + n(cy - 21.6) + '" r="3" fill="#efb041" stroke="' + INK + '" stroke-width="1.2"/><path d="M' + P([x - 9.6, cy - 6]) + ' q1,-8.4 7,-10.6" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>';
    var g = '<rect x="-17.4" y="3" width="36" height="20" rx="1.4" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><circle cx="0.6" cy="3.6" r="2" fill="#e5534b" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    g += o.note != null && o.note !== '' ? txt(.6, 18, o.note, 13, { weight: 800, max: 31 }) : '<path d="M-12,10.6 H13 M-12,15 H13 M-12,19 H4" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.2" stroke-linecap="round"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, 18) + '">' + g + '</g>';
    return wrapG('ido-noteddish', s, o);
  }
  G.notedDish = function (x, y) { return { x: x, y: y, a: 28, t: 26, hu: 20, hv: 18 }; };

  // LentilTable: a helper at a table with a sack of lentils and a bowl of stones. In this course: a calculation with no
  // pause in it, a loop that reads its job only when you put a check in it.
  // o: sack 'full' (default) | 'half' | 'empty', stones (0 to 5 in the bowl, default 2), skin, hair, glasses, face, shirt
  //    (default blue), highlight, enter, dim.
  // (x, y) is the top-face centre of the table (40 x 32, 22 high); floor at y + 22. Outline G.lentilTable(x, y).
  function LentilTable(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 20, hv = 16, h = 22, s = '', k = o.sack || 'full', py = y - 38;
    if (o.highlight) s += ring(x, y + h - 2, hu + 10, hv + 10);
    s += D.Person({ x: x, y: py, role: 'person', shirt: o.shirt || 'blue', skin: o.skin || 'deep', hair: o.hair || '#1f1a17', glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    s += prism(x, y, hu, hv, h, WOOD, { sdy: 3, sw: 1.5 });
    var a = Q(x, y, -9, 3), top = k === 'full' ? 19 : k === 'half' ? 14 : 8, ax = a[0], ay = a[1];
    s += '<path d="M' + P([ax - 10, ay - 1]) + ' C' + P([ax - 15, ay - top * .5]) + ' ' + P([ax - 10, ay - top + 2]) + ' ' + P([ax - 9, ay - top]) + ' L' + P([ax + 9, ay - top]) + ' C' + P([ax + 10, ay - top + 2]) + ' ' + P([ax + 15, ay - top * .5]) + ' ' + P([ax + 10, ay - 1]) + ' A10.5,5 0 0 1 ' + P([ax - 10, ay - 1]) + ' Z" fill="#d9bd8c" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    s += '<ellipse cx="' + n(ax) + '" cy="' + n(ay - top) + '" rx="10" ry="4.6" fill="#f3e3c2" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(ax) + '" cy="' + n(ay - top + .6) + '" rx="7.4" ry="3.1" fill="' + (k === 'empty' ? '#8a7350' : '#b5582a') + '" stroke="' + INK + '" stroke-width=".9"/>';
    if (k !== 'empty') [[-3.6, 0], [0, -1.2], [3.6, .2], [.4, 1.5]].forEach(function (q) { s += '<circle cx="' + n(ax + q[0]) + '" cy="' + n(ay - top + .5 + q[1]) + '" r="1" fill="#f0a04b"/>'; });
    var b = Q(x, y, 9, -2), m = Math.max(0, Math.min(5, o.stones == null ? 2 : o.stones));
    s += '<path d="M' + P([b[0] - 8.6, b[1] - 6]) + ' C' + P([b[0] - 7, b[1] + 3.4]) + ' ' + P([b[0] + 7, b[1] + 3.4]) + ' ' + P([b[0] + 8.6, b[1] - 6]) + ' Z" fill="#8fb6e0" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><ellipse cx="' + n(b[0]) + '" cy="' + n(b[1] - 6) + '" rx="8.6" ry="3.8" fill="#e9f1fa" stroke="' + INK + '" stroke-width="1.3"/>';
    [[-3, .2], [2.6, .6], [0, -1], [4.6, -.6], [-5, -.6]].slice(0, m).forEach(function (q) { s += '<circle cx="' + n(b[0] + q[0]) + '" cy="' + n(b[1] - 6.4 + q[1]) + '" r="1.7" fill="#8d8894" stroke="' + INK + '" stroke-width=".7"/>'; });
    return wrapG('ido-lentiltable', s, o);
  }
  G.lentilTable = function (x, y) { return { x: x, y: y, a: 34, t: 22, hu: 20, hv: 16 }; };

  // BakeTray: a baking tray on a wire stand. In this course: one child of a scope, with a result of its own.
  // o: what 'cookies' (default) | 'scones' | 'muffins' | 'cake', state 'baking' (default: steam) | 'baked' (a green check)
  //    | 'burnt' (black, red smoke) | 'stopped' (pale, a red no-entry sign: cancelled), highlight, enter, dim.
  // (x, y) is the top-face centre of the tray (44 x 36, 22 high); floor at y + 22. Outline G.bakeTray(x, y).
  function BakeTray(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 22, hv = 18, s = '', what = o.what || 'cookies', st = o.state || 'baking', burnt = st === 'burnt', raw = st === 'stopped';
    if (o.highlight) s += ring(x, y + 22, hu + 9, hv + 9);
    [[-hu + 3, -hv + 3], [-hu + 3, hv - 3], [hu - 3, -hv + 3], [hu - 3, hv - 3]].forEach(function (q) { var c = Q(x, y + 6, q[0], q[1]); s += prism(c[0], c[1], 2, 2, 16, 'slab', { shadow: false, sw: 1.1 }); });
    s += prism(x, y + 2, hu, hv, 4, DARK, { sdy: 17, sw: 1.4 });
    s += prism(x, y + .5, hu - 2.4, hv - 2.4, .5, { top: '#6a6576', side: '#3d3947' }, { shadow: false, sw: .8 });
    var fill = burnt ? '#2b2833' : raw ? '#f3e6cd' : { cookies: '#dc9b4c', scones: '#f2cc82', muffins: '#e9a95b', cake: '#f6d9e2' }[what];
    var e = function (cx, cy, rx, ry, f, w) { return '<ellipse cx="' + n(cx) + '" cy="' + n(cy) + '" rx="' + rx + '" ry="' + ry + '" fill="' + f + '" stroke="' + INK + '" stroke-width="' + (w || 1.1) + '"/>'; };
    if (what === 'cake') {
      s += cyl(x, y - 12, 14, 12, burnt ? DARK : raw ? { top: '#f7ecd8', side: '#e6d5b4' } : { top: '#fdf3f6', side: '#eaa9bd' }, { shadow: false, sw: 1.4 });
      if (!burnt) [[-7, 0], [0, -3], [7, 0], [0, 3]].forEach(function (q) { s += '<circle cx="' + n(x + q[0]) + '" cy="' + n(y - 14 + q[1]) + '" r="2.2" fill="' + (raw ? '#e6d5b4' : '#e5534b') + '" stroke="' + INK + '" stroke-width=".9"/>'; });
    } else [[-12, 8], [0, 8], [12, 8], [-12, -7], [0, -7], [12, -7]].forEach(function (q) {
      var c = Q(x, y, q[0], q[1]), cx = c[0], cy = c[1];
      if (what === 'cookies') { s += e(cx, cy - .8, 6.6, 3.4, fill, 1.2); if (!burnt) [[-2.4, -.6], [1.4, -1.6], [2, .8]].forEach(function (d) { s += '<circle cx="' + n(cx + d[0]) + '" cy="' + n(cy - 1 + d[1]) + '" r=".95" fill="#5a3a24"/>'; }); }
      else if (what === 'scones') s += '<path d="M' + P([cx - 6, cy]) + ' V' + n(cy - 5) + ' A6,3 0 0 1 ' + P([cx + 6, cy - 5]) + ' V' + n(cy) + ' A6,3 0 0 1 ' + P([cx - 6, cy]) + ' Z" fill="' + fill + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><path d="M' + P([cx - 6, cy - 5]) + ' A6,3 0 0 0 ' + P([cx + 6, cy - 5]) + '" fill="none" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1"/>';
      else s += '<path d="M' + P([cx - 5.4, cy - 5]) + ' L' + P([cx - 3.8, cy + 1]) + ' A4,2 0 0 0 ' + P([cx + 3.8, cy + 1]) + ' L' + P([cx + 5.4, cy - 5]) + ' Z" fill="' + (burnt ? '#1d1a22' : '#b79ce6') + '" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"/><path d="M' + P([cx - 6.4, cy - 4.6]) + ' C' + P([cx - 7, cy - 12]) + ' ' + P([cx + 7, cy - 12]) + ' ' + P([cx + 6.4, cy - 4.6]) + ' Q' + P([cx, cy - 2.4]) + ' ' + P([cx - 6.4, cy - 4.6]) + ' Z" fill="' + fill + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    });
    var ty = y - (what === 'cake' ? 24 : 18);
    if (st === 'baking' || burnt) s += '<path d="M' + P([x - 9, ty + 3]) + ' q-4,-5 0,-9 t0,-9 M' + P([x, ty]) + ' q-4,-5 0,-9 t0,-9 M' + P([x + 9, ty + 3]) + ' q-4,-5 0,-9 t0,-9" fill="none" stroke="' + (burnt ? '#c0392b' : '#a39aa8') + '" stroke-width="' + (burnt ? 3 : 1.9) + '" stroke-linecap="round"/>';
    if (st === 'baked') s += '<circle cx="' + n(x) + '" cy="' + n(ty - 8) + '" r="9.4" fill="#5fae52" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([x - 4.4, ty - 8]) + ' l3.2,3.4 l5.8,-6.6" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>';
    if (raw) s += '<circle cx="' + n(x) + '" cy="' + n(ty - 8) + '" r="9.4" fill="#e5534b" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([x - 5, ty - 8]) + ' h10" stroke="#fff" stroke-width="3.4" stroke-linecap="round"/>';
    return wrapG('ido-baketray', s, o);
  }
  G.bakeTray = function (x, y) { return { x: x, y: y, a: 34, t: 22, hu: 22, hv: 18 }; };

  // ---- The objects of the lessons conc-06 to conc-13 ----
  // a text in a colour of its own (txt is always ink)
  var ctxt = function (x, y, t, size, fill, max) { return txt(x, y, t, size, { weight: 800, max: max }).replace('fill="' + INK + '"', 'fill="' + fill + '"').replace('fill="' + INK, 'fill="' + fill); };
  // the right face (front, along V) of a prism at (x, y): local (a along V, z down from the top edge)
  var onRight = function (x, y, hu) { return 'matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')'; };
  // a small person with the feet at (x, fy), k times the size of Person
  var mini = function (x, fy, k, p) { return '<g transform="translate(' + n(x) + ' ' + n(fy) + ') scale(' + k + ') translate(0 -40)">' + D.Person(Object.assign({ x: 0, y: 0, hold: 'none' }, p)) + '</g>'; };
  var FOLK = [{ shirt: 'blue', skin: 'mid', hair: '#3b2a20' }, { shirt: 'orange', skin: 'light', hair: '#a5632f', bun: true }, { shirt: 'green', skin: 'deep', hair: '#1f1a17' }, { shirt: 'purple', skin: 'light', hair: '#5a3a24' },
    { shirt: 'yellow', skin: 'deep', hair: '#1f1a17', bun: true }, { shirt: 'blue', skin: 'light', hair: '#c99a3f' }, { shirt: 'orange', skin: 'mid', hair: '#2a211b' }, { shirt: 'green', skin: 'light', hair: '#8a8f99', glasses: true }];
  var folk = function (i, face) { return Object.assign({}, FOLK[i % 8], { face: face || 'right' }); };
  // a red sign on a pole: no entry. (x, y) is the foot of the pole
  var stopSign = function (x, y, h) { return '<path d="M' + P([x, y]) + ' V' + n(y - h) + '" stroke="' + INK + '" stroke-width="3.4" stroke-linecap="round"/><circle cx="' + n(x) + '" cy="' + n(y - h - 7) + '" r="9" fill="#e5534b" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([x - 5, y - h - 7]) + ' h10" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/>'; };

  // a car with its floor centre at (x, fy), long along U. dir: 1 goes down-right, -1 goes up-left
  function carAt(x, fy, mat, dir, load) {
    var s = '<ellipse cx="' + n(x) + '" cy="' + n(fy + 1) + '" rx="20" ry="9" fill="' + SHADOW + '" opacity=".22" filter="url(#ido-blur-md)"/>', y = fy - 12;
    var wheel = function (u, v) { var c = Q(x, fy - 3.4, u, v); return '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="3.4" ry="4.2" fill="#2b2833" stroke="' + INK + '" stroke-width="1.1"/><circle cx="' + n(c[0] - .4) + '" cy="' + n(c[1]) + '" r="1.3" fill="#cfd6df"/>'; };
    s += prism(x, y, 16, 8, 8, mat, { shadow: false, sw: 1.4 });
    var c = Q(x, y - 7, -dir * 2, 0);
    s += prism(c[0], c[1], 8, 7, 7, mat, { shadow: false, sw: 1.3 });
    s += '<g transform="' + onLeft(c[0], c[1], 7) + '"><rect x="-6.4" y="1.4" width="12.8" height="4.8" rx="1" fill="#e6f4fb" stroke="' + INK + '" stroke-width=".9"' + NS + '/><path d="M0,1.4 V6.2" stroke="' + INK + '" stroke-width=".9"' + NS + '/></g>';
    s += '<g transform="' + onRight(c[0], c[1], 8) + '"><rect x="-5.6" y="1.4" width="11.2" height="4.8" rx="1" fill="#e6f4fb" stroke="' + INK + '" stroke-width=".9"' + NS + '/></g>';
    if (dir > 0) s += '<g transform="' + onRight(x, y, 16) + '"><circle cx="-5" cy="3.6" r="1.6" fill="#ffe08a" stroke="' + INK + '" stroke-width=".8"/><circle cx="5" cy="3.6" r="1.6" fill="#ffe08a" stroke="' + INK + '" stroke-width=".8"/></g>';
    s += wheel(-9, -8) + wheel(9, -8);
    if (load) { var b = Q(c[0], c[1] - 5, 0, 0); s += prism(b[0], b[1], 6, 5, 5, WOOD, { shadow: false, sw: 1.1 }); [[-3, 0], [0, 0], [3, 0]].forEach(function (q) { var r = Q(b[0], b[1], q[0], q[1]); s += '<ellipse cx="' + n(r[0]) + '" cy="' + n(r[1] - 1.4) + '" rx="3.4" ry="1.9" fill="' + (load === 'fish' ? '#a9c9de' : '#e0a052') + '" stroke="' + INK + '" stroke-width=".8"/>'; }); }
    return s;
  }
  // Car: a small car with a load on its roof. In this course: a thread that wants two locks, one after the other.
  // o: mat (the body, default blue), dir (1 default: it goes down-right, -1: up-left), load ('bread' | 'fish'), highlight,
  //    enter, dim. (x, y) is the outline top; floor at y + 22. Outline G.car(x, y).
  function Car(o) {
    o = o || {}; var s = o.highlight ? ring(o.x, o.y + 22, 24, 16) : '';
    return wrapG('ido-car', s + carAt(o.x, o.y + 22, o.mat || 'blue', o.dir || 1, o.load), o);
  }
  G.car = function (x, y) { return { x: x, y: y, a: 26, t: 22, hu: 17, hv: 9 }; };

  // Bridge: a bridge with one lane over a river, long along U, in two halves. In this course: two locks, one for each half.
  // o: north (true: the blue car is on the first half), south (true: the orange car is on the second half), numbers (true:
  //    a sign 1 and a sign 2 on the halves), highlight, enter, dim.
  // (x, y) is the top-face centre of the road; the water is at y + 24. Outline G.bridge(x, y).
  function Bridge(o) {
    o = o || {}; var x = o.x, y = o.y, hv = 13, F = y + 24, s = '', BL = '#a9c5e8', OR = '#f3b47f';
    if (o.highlight) s += ring(x, F, 76, 32);
    s += '<path d="' + poly([Q(x, F, -42, -38), Q(x, F, -42, 38), Q(x, F, 42, 38), Q(x, F, 42, -38)]) + '" fill="#bfe0f2" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    [[-24, 28], [12, 30], [-12, -30], [24, -27], [-30, -20]].forEach(function (q) { var c = Q(x, F, q[0], q[1]); s += '<path d="M' + P([c[0] - 8, c[1]]) + ' q4,-3 8,0 t8,0" fill="none" stroke="#5d9cc0" stroke-width="1.5" stroke-linecap="round"/>'; });
    var b = Q(x, y, -55, 0); s += prism(b[0], b[1], 13, 18, 24, 'green', { shadow: false, sw: 1.4 });
    s += prism(x, y + 5, 4, 9, 19, 'slab', { shadow: false, sw: 1.3 });
    var c1 = Q(x, y, -32, 0), c2 = Q(x, y, 32, 0);
    b = Q(x, y, 55, 0); s += prism(b[0], b[1] + .5, 13, 18, 23.5, 'green', { shadow: false, sw: 1.4 });
    s += prism(c1[0], c1[1], 32, hv, 6, o.north ? { top: '#dfebf9', side: BL } : PAPER, { shadow: false, sw: 1.4 });
    s += prism(c2[0], c2[1], 32, hv, 6, o.south ? { top: '#fee6cc', side: OR } : PAPER, { shadow: false, sw: 1.4 });
    var rail = function (v) { var g = ''; for (var u = -60; u <= 60; u += 20) { var a = Q(x, y, u, v); g += '<path d="M' + P(a) + ' V' + n(a[1] - 8) + '" stroke="' + INK + '" stroke-width="1.6"/>'; } return g + '<path d="M' + P(Q(x, y, -62, v, 8)) + ' L' + P(Q(x, y, 62, v, 8)) + '" stroke="' + INK + '" stroke-width="3.2" stroke-linecap="round"/><path d="M' + P(Q(x, y, -62, v, 8)) + ' L' + P(Q(x, y, 62, v, 8)) + '" stroke="#ecd2a6" stroke-width="1.5" stroke-linecap="round"/>'; };
    s += rail(hv);
    if (o.numbers) [[-34, '1'], [34, '2']].forEach(function (q) { var a = Q(x, y, q[0], hv); s += '<path d="M' + P(a) + ' V' + n(a[1] - 20) + '" stroke="' + INK + '" stroke-width="3.6"/><path d="M' + P(a) + ' V' + n(a[1] - 20) + '" stroke="#cdd5df" stroke-width="1.6"/><circle cx="' + n(a[0]) + '" cy="' + n(a[1] - 27) + '" r="9.4" fill="#fff" stroke="' + INK + '" stroke-width="1.5"/>' + txt(a[0], a[1] - 22.4, q[1], 13, { weight: 800 }); });
    var k;
    if (o.north) { k = Q(x, y, -20, 0); s += carAt(k[0], k[1], 'blue', 1, 'bread'); }
    if (o.south) { k = Q(x, y, 20, 0); s += carAt(k[0], k[1], 'orange', -1, 'fish'); }
    return wrapG('ido-bridge', s + rail(-hv), o);
  }
  G.bridge = function (x, y) { return { x: x, y: y, a: 74, t: 24, hu: 68, hv: 18 }; };

  // KeyRack: a board with one or two hooks and their keys. In this course: the locks that a thread takes before it starts.
  // o: keys (a list for the hooks, 1 or 2: the number on the tag of the key, '*' for a key with no number, '' for an empty hook),
  //    highlight, enter, dim. (x, y) is the top edge of the board; its face is along U; floor at y + 56. Outline G.keyRack(x, y).
  function KeyRack(o) {
    o = o || {}; var x = o.x, y = o.y, L = o.keys || ['1', '2'], hu = L.length > 1 ? 25 : 15, s = '';
    if (o.highlight) s += ring(x, y + 56, hu + 9, 17);
    s += prism(x, y + 52, hu - 5, 9, 4, 'slab', { sdy: 3, sw: 1.3 });
    s += prism(x, y, hu, 2.5, 52, WOOD, { shadow: false, sw: 1.4 });
    var g = '';
    L.forEach(function (t, i) {
      var cx = L.length > 1 ? (i ? 12 : -12) : 0;
      g += '<path d="M' + n(cx) + ',6 V11" stroke="' + INK + '" stroke-width="2.6" stroke-linecap="round"' + NS + '/>';
      if (t === '') { g += '<circle cx="' + n(cx) + '" cy="20" r="9" fill="none" stroke="' + INK + '" stroke-opacity=".4" stroke-width="1.2" stroke-dasharray="2.4 2.2"' + NS + '/>'; return; }
      g += '<path d="M' + n(cx) + ',26 V45 M' + n(cx) + ',39 h5 M' + n(cx) + ',44 h5" stroke="' + INK + '" stroke-width="5" stroke-linecap="round"' + NS + '/><path d="M' + n(cx) + ',26 V45 M' + n(cx) + ',39 h5 M' + n(cx) + ',44 h5" stroke="#efb041" stroke-width="2.4" stroke-linecap="round"' + NS + '/>';
      g += '<circle cx="' + n(cx) + '" cy="20" r="9.4" fill="#f6cd82" stroke="' + INK + '" stroke-width="1.4"' + NS + '/>' + (t === '*' ? '<circle cx="' + n(cx) + '" cy="18" r="3.4" fill="#a77b47" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>' : txt(cx, 24.6, t, 13, { weight: 800, max: 15 }));
    });
    return wrapG('ido-keyrack', s + '<g transform="' + onLeft(x, y, 2.5) + '">' + g + '</g>', o);
  }
  G.keyRack = function (x, y) { return { x: x, y: y, a: 28, t: 56, parts: [{ hu: 25, hv: 2.5, t: 52 }, { z: 52, hu: 20, hv: 9, t: 4 }] }; };

  // ReadingRoom: a room of a library with its two front walls cut away: bookshelves, a door, and a long table. In this
  // course: shared data behind a read-write lock.
  // o: readers (0 to 8 people at the table), keeper (true: the librarian works alone in the room), sign (a short text on the
  //    door, 3 characters at most: the stamp), closed (true: a red sign: nobody can come in), highlight, enter, dim.
  // (x, y) is the top-face centre of the floor of the room; the ground is at y + 7. Outline G.readingRoom(x, y).
  function ReadingRoom(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 52, hv = 42, wh = 50, s = '', i, c;
    if (o.highlight) s += ring(x, y + 7, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, 7, WOOD, { sdy: 6, sw: 1.5 });
    c = Q(x, y, -hu + 2, 0, wh); s += prism(c[0], c[1], 2, hv, wh, { top: '#f2eaf9', side: '#e6dbf4' }, { shadow: false, sw: 1.4 });
    var d = '<rect x="-15" y="13" width="30" height="' + (wh - 13) + '" fill="' + (o.closed ? '#4f8f6b' : '#ffe9b8') + '" stroke="' + INK + '" stroke-width="1.3"' + NS + '/>';
    if (o.sign != null && o.sign !== '') d += '<rect x="-13" y="20" width="26" height="17" rx="1.4" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>' + txt(0, 33, o.sign, 13, { weight: 800, max: 22 });
    s += '<g transform="' + onRight(c[0], c[1], 2) + '">' + d + '</g>';
    c = Q(x, y, 2, hv - 2, wh); s += prism(c[0], c[1], hu - 2, 2, wh, { top: '#f2eaf9', side: '#e6dbf4' }, { shadow: false, sw: 1.4 });
    var g = '<rect x="-42" y="7" width="84" height="36" fill="#c99a62" stroke="' + INK + '" stroke-width="1.3"' + NS + '/>', col = ['#e5534b', '#7fa6d6', '#efb041', '#7fc278', '#b79ce6', '#f3b47f'];
    for (var r = 0; r < 2; r++) for (i = 0; i < 13; i++) { var bh = 11 + (i * 7 + r * 3) % 4; g += '<rect x="' + n(-40 + i * 6.2) + '" y="' + n(23.5 + r * 17.6 - bh) + '" width="5.2" height="' + bh + '" fill="' + col[(i * 5 + r * 2) % 6] + '" stroke="' + INK + '" stroke-width=".7"' + NS + '/>'; }
    g += '<path d="M-42,24.4 H42" stroke="' + INK + '" stroke-width="1.6"' + NS + '/>';
    s += '<g transform="' + onLeft(c[0], c[1], 2) + '">' + g + '</g>';
    var m = Math.max(0, Math.min(8, o.readers || 0)), T = Q(x, y, 3, -2), at = [-27, -9, 9, 27];
    var order = [0, 2, 4, 6];   // the back row first
    order.forEach(function (k, j) { if (k < m) { c = Q(T[0], T[1], at[j], 15); s += mini(c[0], c[1], .62, folk(k, 'right')); } });
    s += prism(T[0], T[1] - 13, 36, 8, 13, WOOD, { sdy: 3, sw: 1.4 });
    for (i = 0; i < 3; i++) { c = Q(T[0], T[1] - 13, -22 + i * 22, 0); s += prism(c[0], c[1] - 1.4, 6, 4, 1.4, PAPER, { shadow: false, sw: 1 }) + '<path d="M' + P(Q(c[0], c[1] - 1.4, 0, -4)) + ' L' + P(Q(c[0], c[1] - 1.4, 0, 4)) + '" stroke="' + INK + '" stroke-width=".8"/>'; }
    order.forEach(function (k, j) { if (k + 1 < m) { c = Q(T[0], T[1], at[j], -20); s += mini(c[0], c[1], .62, folk(k + 1, 'right')); } });
    if (o.keeper) { c = Q(x, y, 14, -24); s += mini(c[0], c[1], .78, { role: 'librarian', hold: 'books', skin: 'light', face: 'left' }); }
    if (o.closed) { c = Q(x, y, hu - 8, -hv + 8); s += stopSign(c[0], c[1], 26); }
    return wrapG('ido-readingroom', s, o);
  }
  G.readingRoom = function (x, y) { return { x: x, y: y, a: 94, t: 7, hu: 52, hv: 42 }; };

  // BookCart: a cart for the books that come back. In this course: a bounded buffer with its two reasons to wait.
  // o: books (0 to 3), slots (1 to 3, default 3), highlight, enter, dim. (x, y) is the top of the cart; floor at y + 28.
  // Outline G.bookCart(x, y).
  function BookCart(o) {
    o = o || {}; var x = o.x, y = o.y, sl = o.slots || 3, hu = 8 * sl + 3, m = Math.min(sl, o.books || 0), s = '';
    if (o.highlight) s += ring(x, y + 28, hu + 9, 20);
    [[-1, 1], [-1, -1], [1, 1], [1, -1]].forEach(function (q) { var c = Q(x, y + 24, q[0] * (hu - 3), q[1] * 8); s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="3.6" fill="#3d3947" stroke="' + INK + '" stroke-width="1.1"/>'; });
    s += prism(x, y + 6, hu, 11, 15, WOOD, { sdy: 8, sw: 1.5 });
    s += '<path d="' + poly([Q(x, y + 6, -hu + 2, -9), Q(x, y + 6, -hu + 2, 9), Q(x, y + 6, hu - 2, 9), Q(x, y + 6, hu - 2, -9)]) + '" fill="#a77b47" stroke="' + INK + '" stroke-width="1"/>';
    for (var i = 0; i < sl; i++) if (i < m) { var c = Q(x, y + 6, (i - (sl - 1) / 2) * 16, 0, 12); s += prism(c[0], c[1], 5, 7, 14, [{ top: '#fff', side: '#e5534b' }, { top: '#fff', side: '#7fa6d6' }, { top: '#fff', side: '#b79ce6' }][i], { shadow: false, sw: 1.3 }); }
    return wrapG('ido-bookcart', s, o);
  }
  G.bookCart = function (x, y) { return { x: x, y: y, a: 34, t: 28, hu: 26, hv: 11 }; };

  // BidBoard: a blackboard on legs, with one number. In this course: an atomic variable. Its clerk changes the number only
  // when you say the number that it shows now.
  // o: value (6 characters at most), stamp (a short text on a white card under the number, 3 characters at most), bad (true:
  //    the number is red), highlight, enter, dim. (x, y) is the top edge; its face is along U; floor at y + 74. G.bidBoard(x, y).
  function BidBoard(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 38, h = 52, s = '';
    if (o.highlight) s += ring(x, y + 72, hu + 8, 20);
    [-1, 1].forEach(function (e) { var c = Q(x, y + h - 2, e * (hu - 7), 0); s += prism(c[0], c[1], 2.4, 2.4, 22, WOOD, { shadow: false, sw: 1.2 }); var f = Q(x, y + 71, e * (hu - 7), 0); s += prism(f[0], f[1], 3, 10, 3, WOOD, { sdy: 2, sw: 1.2 }); });
    s += prism(x, y, hu, 2.6, h, WOOD, { shadow: false, sw: 1.5 });
    var g = '<rect x="' + n(-hu + 4) + '" y="5" width="' + n(2 * hu - 8) + '" height="' + (h - 10) + '" rx="1" fill="#2f4a43" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>', st = o.stamp != null && o.stamp !== '';
    if (o.value != null && o.value !== '') g += ctxt(0, st ? 25 : 33.5, o.value, st ? 18 : 21, o.bad ? '#ff9d92' : '#fbf6ef', 2 * hu - 14);
    if (st) g += '<rect x="-15" y="29" width="30" height="16" rx="1.4" fill="#fff" stroke="' + INK + '" stroke-width="1"' + NS + '/>' + txt(0, 41.6, o.stamp, 12.8, { weight: 800, max: 26 });
    return wrapG('ido-bidboard', s + '<g transform="' + onLeft(x, y, 2.6) + '">' + g + '</g>', o);
  }
  G.bidBoard = function (x, y) { return { x: x, y: y, a: 42, t: 72, parts: [{ hu: 38, hv: 2.6, t: 52 }, { z: 69, hu: 34, hv: 10, t: 3 }] }; };

  // Bidder: a person with a numbered paddle. In this course: a thread that wants to write its value.
  // o: bid (the text on the paddle, 4 characters at most; none: the paddle is down), shirt, skin, hair, bun, glasses, face,
  //    highlight, enter, dim. (x, y) is the outline top of a Person: feet at y + 40. Outline G.bidder(x, y).
  function Bidder(o) {
    o = o || {}; var x = o.x, y = o.y, e = (o.face || 'right') === 'right' ? -1 : 1, s = D.Person(Object.assign({}, o, { enter: false, dim: false, hold: 'none' }));
    if (o.bid != null && o.bid !== '') { var a = [x + e * 12.4, y + 18], b = [x + e * 27, y - 18]; s += '<path d="M' + P(a) + ' L' + P(b) + '" stroke="' + INK + '" stroke-width="5" stroke-linecap="round"/><path d="M' + P(a) + ' L' + P(b) + '" stroke="#ecd2a6" stroke-width="2.6" stroke-linecap="round"/><circle cx="' + n(a[0]) + '" cy="' + n(a[1]) + '" r="2.9" fill="url(#ido-skin-' + (o.skin || 'mid') + ')" stroke="' + INK + '" stroke-width="1.1"/><rect x="' + n(b[0] - 19) + '" y="' + n(b[1] - 21) + '" width="38" height="22" rx="7" fill="#fff" stroke="' + INK + '" stroke-width="1.6"/>' + txt(b[0], b[1] - 5.4, o.bid, 13.4, { weight: 800, max: 32 }); }
    return wrapG('ido-bidder', s, o);
  }
  G.bidder = function (x, y) { return { x: x, y: y, a: 34, t: 38, hu: 10, hv: 10 }; };

  // PictureStack: framed pictures that lie one on the other. In this course: a stack of nodes behind one reference to its top.
  // o: list (the letters, the top one first, 3 at most), highlight, enter, dim. (x, y) is the top face of a full stack; floor
  //    at y + 52. Outline G.pictureStack(x, y).
  function PictureStack(o) {
    o = o || {}; var x = o.x, y = o.y, L = (o.list || ['A', 'B', 'C']).slice(0, 3), s = '', C = { A: '#f6cd82', B: '#a9c5e8', C: '#b3d79f' };
    if (o.highlight) s += ring(x, y + 52, 34, 28);
    s += prism(x, y + 48, 25, 19, 4, 'slab', { sdy: 4, sw: 1.4 });
    for (var i = L.length - 1; i >= 0; i--) {
      var ty = y + 48 - 16 * (L.length - i), m = C[L[i]] || '#cbbae6';
      s += prism(x, ty, 25, 19, 16, { top: '#fbf6ef', side: m }, { shadow: false, sw: 1.4 });
      s += '<g transform="' + onLeft(x, ty, 19) + '">' + txt(0, 12.8, L[i], 13.6, { weight: 800 }) + '</g>';
      if (i === 0) s += '<path d="' + poly([Q(x, ty, -20, -14), Q(x, ty, -20, 14), Q(x, ty, 20, 14), Q(x, ty, 20, -14)]) + '" fill="' + m + '" stroke="' + INK + '" stroke-width="1.1"/><path d="' + poly([Q(x, ty, -16, 9), Q(x, ty, -2, -6), Q(x, ty, 6, 2), Q(x, ty, 16, -9), Q(x, ty, 16, 9)]) + '" fill="#fff" fill-opacity=".55" stroke="' + INK + '" stroke-width=".9" stroke-linejoin="round"/>';
    }
    return wrapG('ido-picturestack', s, o);
  }
  G.pictureStack = function (x, y) { return { x: x, y: y, a: 44, t: 52, hu: 25, hv: 19 }; };

  // CardCabinet: a wide cabinet with six drawers of cards. In this course: a hash map with its bins; a drawer is a bin.
  // o: open (a list of [drawer, text]: the drawers that are out, 0 to 5, the upper row from the left first; the text stands on
  //    the card in front, 4 characters at most), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 58. Outline G.cardCabinet(x, y).
  function CardCabinet(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 44, hv = 15, h = 58, s = '', out = {};
    (o.open || []).forEach(function (q) { out[q[0]] = q[1] == null ? '' : q[1]; });
    if (o.highlight) s += ring(x, y + h, hu + 9, hv + 12);
    s += prism(x, y, hu, hv, h, 'green', { sdy: 5, sw: 1.5 });
    var g = '', i, cx, ry;
    for (i = 0; i < 6; i++) { cx = -28 + (i % 3) * 28; ry = 4 + Math.floor(i / 3) * 26; g += '<rect x="' + n(cx - 12.4) + '" y="' + ry + '" width="24.8" height="23" rx="1.4" fill="' + (i in out ? '#3d3947' : PAPER.top) + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>'; if (!(i in out)) g += '<rect x="' + n(cx - 7) + '" y="' + (ry + 4) + '" width="14" height="6" rx=".8" fill="#fff" stroke="' + INK + '" stroke-width=".8"' + NS + '/><path d="M' + n(cx - 5) + ',' + (ry + 16) + ' h10" stroke="' + INK + '" stroke-width="2.2" stroke-linecap="round"' + NS + '/>'; }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    for (i = 0; i < 6; i++) if (i in out) {
      cx = -28 + (i % 3) * 28; ry = 4 + Math.floor(i / 3) * 26;
      var c = Q(x, y + ry + 7, cx, -hv - 9);
      s += prism(c[0], c[1], 12, 9, 16, { top: '#3d3947', side: PAPER.side }, { shadow: false, sw: 1.3 });
      var k = [c[0], c[1] - 13];
      s += '<g transform="matrix(1 .5 0 1 ' + n(k[0]) + ' ' + n(k[1]) + ')"><rect x="-15" y="-7" width="30" height="20" rx="1.4" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>' + (out[i] !== '' ? txt(0, 7.6, out[i], 13, { weight: 800, max: 26 }) : '<path d="M-10,0 H10 M-10,5 H6" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.2"' + NS + '/>') + '</g>';
      s += '<g transform="' + onLeft(c[0], c[1], 9) + '"><path d="M-5,11 h10" stroke="' + INK + '" stroke-width="2.2" stroke-linecap="round"' + NS + '/></g>';
    }
    return wrapG('ido-cardcabinet', s, o);
  }
  G.cardCabinet = function (x, y) { return { x: x, y: y, a: 60, t: 58, hu: 44, hv: 15 }; };

  // WallBoard: a white board on two posts with up to four lines. In this course: data that many threads read and few write
  // (a price list, a list of listeners, a plan).
  // o: rows (a list of short texts, 7 characters at most; a text that starts with '!' is new: green), torn (true: the rest is in
  //    the middle of a change: a red frame), mat (the frame, default wood), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 84. Outline G.wallBoard(x, y).
  function WallBoard(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 34, h = 70, R = (o.rows || ['', '', '', '']).slice(0, 4), s = '';
    if (o.highlight) s += ring(x, y + 84, hu + 8, 18);
    [-1, 1].forEach(function (e) { var c = Q(x, y + h - 2, e * (hu - 5), 0); s += prism(c[0], c[1], 2.6, 2.6, 13, 'slab', { shadow: false, sw: 1.2 }); c = Q(x, y + 80, e * (hu - 5), 0); s += prism(c[0], c[1], 5, 9, 4, 'slab', { sdy: 3, sw: 1.3 }); });
    s += prism(x, y, hu, 2.6, h, o.mat || WOOD, { shadow: false, sw: 1.5 });
    var g = '<rect x="' + n(-hu + 3.4) + '" y="4" width="' + n(2 * hu - 6.8) + '" height="' + (h - 8) + '" rx="1" fill="' + PAPER.top + '" stroke="' + (o.torn ? '#d8443b' : INK) + '" stroke-width="' + (o.torn ? 2.4 : 1.1) + '"' + NS + '/>';
    R.forEach(function (t, i) {
      var nw = String(t).charAt(0) === '!', tx = nw ? String(t).slice(1) : t, ry = 6 + i * 15;
      if (nw) g += '<rect x="' + n(-hu + 5.4) + '" y="' + n(ry + .6) + '" width="' + n(2 * hu - 10.8) + '" height="13.6" rx="1.4" fill="#c3e1b2"/>';
      g += tx !== '' ? txt(0, ry + 12, tx, 12.8, { weight: 800, max: 2 * hu - 13 }) : '<path d="M' + n(-hu + 9) + ',' + n(ry + 8) + ' H' + n(hu - 9) + '" stroke="' + INK + '" stroke-opacity=".28" stroke-width="1.6" stroke-linecap="round"' + NS + '/>';
    });
    return wrapG('ido-wallboard', s + '<g transform="' + onLeft(x, y, 2.6) + '">' + g + '</g>', o);
  }
  G.wallBoard = function (x, y) { return { x: x, y: y, a: 38, t: 84, parts: [{ hu: 34, hv: 2.6, t: 70 }, { z: 80, hu: 34, hv: 9, t: 4 }] }; };

  // CountGate: a wide door with a number over it. In this course: a CountDownLatch (the number of events that are missing) or
  // a CyclicBarrier (the number of parties that are missing).
  // o: count (the number over the door, 3 characters at most), open (true: the door is open), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 82. Outline G.countGate(x, y).
  function CountGate(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 34, hv = 5, h = 82, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 9, 20);
    s += prism(x, y, hu, hv, h, { top: '#f2eaf9', side: '#cbbae6' }, { sdy: 5, sw: 1.6 });
    var g = '<rect x="-17" y="3.4" width="34" height="20" rx="2" fill="#1f1d26" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>' + (o.count != null && o.count !== '' ? ctxt(0, 19, o.count, 16, o.open ? '#8fe08a' : '#ffc94d', 30) : '');
    g += '<rect x="-25" y="28" width="50" height="' + (h - 28) + '" fill="' + (o.open ? '#ffe9b8' : '#4f8f6b') + '" stroke="' + INK + '" stroke-width="1.4"' + NS + '/>';
    if (!o.open) g += '<path d="M0,28 V' + h + '" stroke="' + INK + '" stroke-width="1.5"' + NS + '/><rect x="-21" y="33" width="17" height="20" rx="1" fill="#cfe6f1" stroke="' + INK + '" stroke-width="1"' + NS + '/><rect x="4" y="33" width="17" height="20" rx="1" fill="#cfe6f1" stroke="' + INK + '" stroke-width="1"' + NS + '/><circle cx="-4" cy="61" r="2" fill="#efb041" stroke="' + INK + '" stroke-width=".9"' + NS + '/><circle cx="4" cy="61" r="2" fill="#efb041" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.open) [-25, 25].forEach(function (u) { var a = Q(x, y + 28, u, -hv), b = Q(x, y + 28, u, -hv - 18); s += '<path d="' + poly([a, b, [b[0], b[1] + h - 28], [a[0], a[1] + h - 28]]) + '" fill="#4f8f6b" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>'; });
    return wrapG('ido-countgate', s, o);
  }
  G.countGate = function (x, y) { return { x: x, y: y, a: 39, t: 82, hu: 34, hv: 5 }; };

  // Balcony: a balcony on four posts, with people on it and a sign with its limit. In this course: a service that accepts only
  // some calls at one time.
  // o: people (0 to 8), limit (the number on the sign, default '5'), crack (true: too many people: red cracks), highlight,
  //    enter, dim. (x, y) is the top-face centre of the floor of the balcony; the ground is at y + 34. Outline G.balcony(x, y).
  function Balcony(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 42, hv = 24, s = '', m = Math.max(0, Math.min(8, o.people || 0)), i, c;
    if (o.highlight) s += ring(x, y + 34, hu + 9, hv + 9);
    [[-1, 1], [-1, -1], [1, 1], [1, -1]].forEach(function (q) { c = Q(x, y + 6, q[0] * (hu - 5), q[1] * (hv - 5)); s += prism(c[0], c[1], 3, 3, 28, 'slab', { sdy: 2, sw: 1.3 }); });
    s += prism(x, y, hu, hv, 8, o.crack ? { top: '#fbe3df', side: '#eeb3ab' } : 'slab', { shadow: false, sw: 1.6 });
    var rail = function (a, b) { var g = '', k; for (k = 0; k <= 5; k++) { var q = [a[0] + (b[0] - a[0]) * k / 5, a[1] + (b[1] - a[1]) * k / 5]; g += '<path d="M' + P(q) + ' v-13" stroke="' + INK + '" stroke-width="1.5"/>'; } return g + '<path d="M' + P([a[0], a[1] - 13]) + ' L' + P([b[0], b[1] - 13]) + '" stroke="' + INK + '" stroke-width="3.4" stroke-linecap="round"/><path d="M' + P([a[0], a[1] - 13]) + ' L' + P([b[0], b[1] - 13]) + '" stroke="#cdd5df" stroke-width="1.6" stroke-linecap="round"/>'; };
    var K = [Q(x, y, -hu + 2, hv - 2), Q(x, y, hu - 2, hv - 2), Q(x, y, hu - 2, -hv + 2), Q(x, y, -hu + 2, -hv + 2)];
    s += rail(K[0], K[1]) + rail(K[3], K[0]);
    for (i = 0; i < m; i++) { c = i < 4 ? Q(x, y, -28 + i * 19, 11) : Q(x, y, -28 + (i - 4) * 19, -9); s += mini(c[0], c[1], .72, folk(i)); }
    s += rail(K[3], K[2]) + rail(K[1], K[2]);
    if (o.crack) { c = Q(x, y, 0, -hv); s += '<path d="M' + P([c[0] - 14, c[1] - 6]) + ' l5,5 l-2,4 l6,4 M' + P([c[0] + 14, c[1] + 8]) + ' l4,5 l-3,3 l5,5" fill="none" stroke="#c0392b" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>'; }
    c = Q(x, y, hu, 0); s += '<g transform="matrix(1 -.5 0 1 ' + n(c[0] + .6) + ' ' + n(c[1] + 9) + ')"><circle r="12.6" fill="#fff" stroke="#d8443b" stroke-width="3.6"/><circle r="14.4" fill="none" stroke="' + INK + '" stroke-width="1"/>' + txt(0, 4.8, o.limit == null ? '5' : o.limit, 13.4, { weight: 800, max: 19 }) + '</g>';
    return wrapG('ido-balcony', s, o);
  }
  G.balcony = function (x, y) { return { x: x, y: y, a: 66, t: 34, hu: 42, hv: 24 }; };

  // TokenRack: a board with hooks for eight round tokens. In this course: a Semaphore; a token is a permit.
  // o: tokens (0 to 8 on the hooks, default 5), highlight, enter, dim. (x, y) is the top edge; its face is along U; floor at
  //    y + 58. Outline G.tokenRack(x, y).
  function TokenRack(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 30, m = o.tokens == null ? 5 : o.tokens, s = '', g = '';
    if (o.highlight) s += ring(x, y + 58, hu + 8, 17);
    [-1, 1].forEach(function (e) { var c = Q(x, y + 38, e * (hu - 5), 0); s += prism(c[0], c[1], 2.6, 2.6, 17, 'slab', { shadow: false, sw: 1.2 }); c = Q(x, y + 54, e * (hu - 5), 0); s += prism(c[0], c[1], 5, 9, 4, 'slab', { sdy: 3, sw: 1.3 }); });
    s += prism(x, y, hu, 2.6, 40, WOOD, { shadow: false, sw: 1.5 });
    for (var i = 0; i < 8; i++) { var cx = -21 + (i % 4) * 14, cy = 11.5 + Math.floor(i / 4) * 17; g += i < m ? '<circle cx="' + cx + '" cy="' + cy + '" r="6.2" fill="' + (i > 4 ? '#e5534b' : '#efb041') + '" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><circle cx="' + cx + '" cy="' + cy + '" r="3.4" fill="none" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1"' + NS + '/>' : '<circle cx="' + cx + '" cy="' + cy + '" r="1.9" fill="#3d3947"/>'; }
    return wrapG('ido-tokenrack', s + '<g transform="' + onLeft(x, y, 2.6) + '">' + g + '</g>', o);
  }
  G.tokenRack = function (x, y) { return { x: x, y: y, a: 34, t: 58, parts: [{ hu: 30, hv: 2.6, t: 40 }, { z: 54, hu: 30, hv: 9, t: 4 }] }; };

  // RoundTable: a round table with five people, five bowls and five chopsticks, one between each two neighbours. In this
  // course: five threads and five locks; each thread needs the two locks next to it.
  // o: hold (a list of 5: the number of the person, 0 to 4, who holds chopstick i, or null: it lies on the table), eat (a list of
  //    the people who eat), seats (how many people sit, default 5), numbers (true: the number of each chopstick), highlight,
  //    enter, dim. (x, y) is the centre of the table top; floor at y + 24. Outline G.roundTable(x, y).
  function RoundTable(o) {
    o = o || {}; var x = o.x, y = o.y, R = 72, s = '', hold = o.hold || [], eat = o.eat || [], N = o.seats == null ? 5 : o.seats, i;
    var ang = function (k) { return (-90 + 72 * k) * Math.PI / 180; }, at = function (a, r, z) { return [x + r * Math.cos(a), y + r * .5 * Math.sin(a) - (z || 0)]; };
    if (o.highlight) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 24) + '" rx="106" ry="53" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    var seat = function (k) { var p = at(ang(k), 92), g = ''; if (k < N) g = mini(p[0], p[1] + 22, .84, Object.assign(folk(k), { face: Math.cos(ang(k)) > .1 ? 'left' : 'right' })); else g = cyl(p[0], p[1] + 12, 10, 12, WOOD, { sw: 1.3 }); return g; };
    [0, 1, 4].forEach(function (k) { s += seat(k); });
    s += cyl(x, y + 5, 9, 18, 'slab', { sw: 1.3 }) + cyl(x, y, R, 6, WOOD, { sw: 1.6 }) + '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + (R - .8) + '" ry="' + (R / 2 - .8) + '" fill="#ecd2a6"/>';
    for (i = 0; i < 5; i++) {
      var b = at(ang(i), 54), on = eat.indexOf(i) >= 0;
      s += '<path d="M' + P([b[0] - 8, b[1] - 4]) + ' q1,8.4 8,8.4 t8,-8.4 Z" fill="' + (on ? '#b3d79f' : '#8fb6e0') + '" stroke="' + INK + '" stroke-width="1.3"/><ellipse cx="' + n(b[0]) + '" cy="' + n(b[1] - 4) + '" rx="8" ry="3.8" fill="' + (on ? '#f3d27a' : '#fff') + '" stroke="' + INK + '" stroke-width="1.2"/>';
      if (on) s += '<path d="M' + P([b[0] - 2, b[1] - 10]) + ' q-3,-4 0,-7 M' + P([b[0] + 3, b[1] - 10]) + ' q-3,-4 0,-7" fill="none" stroke="#8d8894" stroke-width="1.5" stroke-linecap="round"/>';
    }
    for (i = 0; i < 5; i++) {
      // chopstick i lies between person i - 1 and person i; in a hand it moves to that person and takes the colour
      var w = hold[i], a0 = ang(i - .5), a1 = w == null ? a0 : ang(w) + (w === i ? -.36 : .36), p1 = at(a1, w == null ? 69 : 72, w == null ? 1 : 7), p2 = at(a1, w == null ? 49 : 46, w == null ? 1 : 18);
      s += '<path d="M' + P(p1) + ' L' + P(p2) + '" stroke="' + INK + '" stroke-width="5" stroke-linecap="round"/><path d="M' + P(p1) + ' L' + P(p2) + '" stroke="' + (w == null ? '#fff' : '#e5534b') + '" stroke-width="2.6" stroke-linecap="round"/>';
      if (o.numbers) { var q = at(a0, 26, 1); s += txt(q[0], q[1] + 4.5, i, 13, { weight: 800 }); }
    }
    [2, 3].forEach(function (k) { s += seat(k); });
    return wrapG('ido-roundtable', s, o);
  }
  G.roundTable = function (x, y) { return { x: x, y: y, a: 92, t: 34, hu: 58, hv: 58 }; };

  // Crowd: people who stand close together, in two rows. In this course: many threads that come at the same time.
  // o: people (1 to 8, default 8), from (the first figure of the list of people, 0 to 7), face, highlight, enter, dim.
  // (x, y) is the outline top of a Person in the middle; the feet are at y + 40. Outline G.crowd(x, y).
  function Crowd(o) {
    o = o || {}; var x = o.x, y = o.y, m = Math.max(1, Math.min(8, o.people || 8)), s = '', per = m > 4 ? Math.ceil(m / 2) : m, i;
    if (o.highlight) s += ring(x, y + 40, 10 + per * 9, m > 4 ? 28 : 20);
    for (i = 0; i < m; i++) { var r = Math.floor(i / per), c = Q(x, y + 40, (i % per - (per - 1) / 2) * 18, m > 4 ? (r ? -12 : 12) : 0); s += mini(c[0], c[1], .84, folk(i + (o.from || 0), o.face)); }
    return wrapG('ido-crowd', s, o);
  }
  G.crowd = function (x, y) { return { x: x, y: y, a: 44, t: 40, hu: 40, hv: 20 }; };

  // ServiceDesk: a counter with a clerk behind it and a sign on its front. In this course: a thread with its own work, or the
  // code under test.
  // o: sign (a short text on the front, 8 characters at most), bad (true: the sign is red), clerk (false: nobody is behind the
  //    desk), sleep (true: the clerk does no work now), mat (the counter), skin, hair, bun, glasses, shirt, face, highlight, enter,
  //    dim. (x, y) is the top-face centre (64 x 28, 28 high); floor at y + 28. Outline G.serviceDesk(x, y).
  function ServiceDesk(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 14, s = '';
    if (o.highlight) s += ring(x, y + 28, hu + 9, hv + 13);
    if (o.clerk !== false) { var c = Q(x, y + 28, 0, hv + 8); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'purple', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
      if (o.sleep) s += ctxt(c[0] + 19, c[1] - 22, 'z', 14, '#5b92dc') + ctxt(c[0] + 27, c[1] - 32, 'z', 17, '#5b92dc'); }
    s += prism(x, y, hu, hv, 28, o.mat || WOOD, { sdy: 4, sw: 1.5 });
    s += prism(x, y - 2, hu + 2, hv + 2, 3, PAPER, { shadow: false, sw: 1.4 });
    if (o.sign != null && o.sign !== '') s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="' + n(-hu + 4) + '" y="5.4" width="' + n(2 * hu - 8) + '" height="18" rx="1.6" fill="' + (o.bad ? '#f8d5cf' : '#fff') + '" stroke="' + (o.bad ? '#c0392b' : INK) + '" stroke-width="1.3"' + NS + '/>' + txt(0, 19, o.sign, 13, { weight: 800, max: 2 * hu - 13 }) + '</g>';
    return wrapG('ido-servicedesk', s, o);
  }
  G.serviceDesk = function (x, y) { return { x: x, y: y, a: 48, t: 28, hu: 34, hv: 16 }; };

  // ---- the lighthouse of exec-05 ----
  // Lighthouse: a tower with a lamp and a fog horn. In this course: a repeating task that a ScheduledExecutorService runs; one
  // signal of the horn is one run.
  // o: horn ('quiet' default | 'sound': waves | 'stuck': a red horn with a cross), lamp (false: the lamp is off), highlight, enter,
  //    dim. (x, y) is the centre of the roof; floor at y + 92. Outline G.lighthouse(x, y).
  function Lighthouse(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 92, s = '', st = o.horn || 'quiet', RED = { top: '#ef8a7f', side: '#d8564b' };
    if (o.highlight) s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="42" ry="21" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    s += cyl(x, F - 8, 30, 8, { top: '#d9d3cb', side: '#aaa296' }, { sw: 1.5 });
    s += cyl(x, F - 28, 20, 20, PAPER, { shadow: false, sw: 1.5 }) + cyl(x, F - 44, 18, 16, RED, { shadow: false, sw: 1.5 }) + cyl(x, F - 60, 16, 16, PAPER, { shadow: false, sw: 1.5 });
    s += '<path d="M' + P([x - 5, F - 10.6]) + ' v-13 q5,-6 10,0 v13 Z" fill="#4f8f6b" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    s += cyl(x, F - 64, 21, 4, 'slab', { shadow: false, sw: 1.4 });
    s += cyl(x, F - 80, 11, 16, o.lamp === false ? { top: '#8d8894', side: '#6f6a78' } : { top: '#fff3c4', side: '#ffd95c' }, { shadow: false, sw: 1.4 });
    s += '<path d="M' + P([x - 14, F - 80]) + ' Q' + P([x - 12, F - 89]) + ' ' + P([x, F - 95]) + ' Q' + P([x + 12, F - 89]) + ' ' + P([x + 14, F - 80]) + ' A14,6 0 0 1 ' + P([x - 14, F - 80]) + ' Z" fill="#d8564b" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    // the horn on the balcony, at the right
    var hx = x + 16, hy = F - 72, c = st === 'stuck' ? '#e5534b' : '#efb041';
    s += '<path d="M' + P([hx, hy + 7]) + ' V' + n(hy + 1) + '" stroke="' + INK + '" stroke-width="3"/><path d="M' + P([hx - 5, hy - 2.4]) + ' L' + P([hx + 12, hy - 8]) + ' V' + n(hy + 8) + ' L' + P([hx - 5, hy + 2.4]) + ' Z" fill="' + c + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><ellipse cx="' + n(hx + 12) + '" cy="' + n(hy) + '" rx="3.2" ry="8" fill="#3d3947" stroke="' + INK + '" stroke-width="1.3"/>';
    if (st === 'sound') [0, 1, 2].forEach(function (i) { s += '<path d="M' + P([hx + 20 + i * 7, hy - 6 - i * 3]) + ' q' + (6 + i) + ',' + (6 + i * 3) + ' 0,' + (12 + i * 6) + '" fill="none" stroke="#c9733c" stroke-width="2.6" stroke-linecap="round"/>'; });
    if (st === 'stuck') s += '<path d="M' + P([hx + 20, hy - 5]) + ' l10,10 m0,-10 l-10,10" fill="none" stroke="#d8443b" stroke-width="3" stroke-linecap="round"/>';
    return wrapG('ido-lighthouse', s, o);
  }
  G.lighthouse = function (x, y) { return { x: x, y: y, a: 40, t: 92, hu: 21, hv: 21 }; };

  // a shape from points on the floor plane, h high, with its top at z: only the faces to the front get a side
  function slabOf(x, y, pts, h, top, side) {
    var T = pts.map(function (q) { return Q(x, y, q[0], q[1]); }), s = '';
    T.forEach(function (a, i) { var b = T[(i + 1) % T.length]; if (b[0] < a[0]) return; s += '<path d="' + poly([a, b, [b[0], b[1] + h], [a[0], a[1] + h]]) + '" fill="' + side + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>'; });
    return s + '<path d="' + poly(T) + '" fill="' + top + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
  }
  // Ship: a small ship on the water, long along U, with its bow at the front. In this course: the code that depends on a
  // signal (a bank that waits for a heartbeat), or a thing that arrives one time.
  // o: mat ({top, side} of the hull, default blue), load (true: boxes on the deck), highlight, enter, dim.
  // (x, y) is the outline top; the water is at y + 40. Outline G.ship(x, y).
  function Ship(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', m = o.mat || { top: '#a9c9ea', side: '#5d8fc7' };
    if (o.highlight) s += ring(x, F, 35, 22);
    s += '<path d="' + poly([Q(x, F, -29, -16), Q(x, F, -29, 16), Q(x, F, 29, 16), Q(x, F, 29, -16)]) + '" fill="#bfe0ee" stroke="#8fc1d6" stroke-width="1.4" stroke-linejoin="round"/>';
    [[-13, -12], [11, -12.5], [-17, 11], [16, 11]].forEach(function (q) { var c = Q(x, F, q[0], q[1]); s += '<path d="M' + P([c[0] - 6, c[1]]) + ' q3,-2.6 6,0 t6,0" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>'; });
    s += slabOf(x, F - 12, [[-22, -9], [12, -9], [25, 0], [12, 9], [-22, 9]], 12, m.top, m.side);
    var c = Q(x, F - 24, -9, 0); s += prism(c[0], c[1], 9, 6, 12, PAPER, { shadow: false, sw: 1.3 });
    s += '<g transform="' + onLeft(c[0], c[1], 6) + '"><circle cx="-4.6" cy="5.6" r="2.2" fill="#8fc1d6" stroke="' + INK + '" stroke-width="1"/><circle cx="4" cy="5.6" r="2.2" fill="#8fc1d6" stroke="' + INK + '" stroke-width="1"/></g>';
    c = Q(x, F - 24, -12, 1); s += cyl(c[0], c[1] - 10, 4, 10, { top: '#3d3947', side: '#d8564b' }, { shadow: false, sw: 1.2 });
    if (o.load) [[7, 3], [7, -4]].forEach(function (q) { var b = Q(x, F - 12, q[0], q[1]); s += prism(b[0], b[1] - 8, 4.6, 3.2, 8, WOOD, { shadow: false, sw: 1.1 }); });
    return wrapG('ido-ship', s, o);
  }
  G.ship = function (x, y) { return { x: x, y: y, a: 45, t: 40, hu: 29, hv: 16 }; };

  // ---- the piano shop of exec-06 ----
  // Piano: an upright piano with a price label on its top. In this course: a CompletableFuture; the label is its value.
  // o: label (6 characters at most; none: the label is empty), tone ('wait': yellow, 'ok': green, 'bad': red), mat, highlight, enter,
  //    dim. (x, y) is the top edge of the label; the top of the piano is at y + 24, the floor at y + 70. Outline G.piano(x, y).
  function Piano(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 70, s = '', hu = 30, hv = 9, m = o.mat || { top: '#8d5a3b', side: '#6b4029' }, g = '';
    if (o.highlight) s += ring(x, F, hu + 8, hv + 13);
    s += prism(x, F - 46, hu, hv, 46, m, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, F - 46, hv) + '"><rect x="-25" y="5" width="50" height="13" rx="1.4" fill="#a9704c" stroke="' + INK + '" stroke-width=".9"' + NS + '/><rect x="-25" y="32" width="50" height="10" rx="1.4" fill="#a9704c" stroke="' + INK + '" stroke-width=".9"' + NS + '/></g>';
    var c = Q(x, F - 24, 0, -hv - 5); s += prism(c[0], c[1], hu, 6, 5, m, { shadow: false, sw: 1.3 });
    [-1, 1].forEach(function (e) { var q = Q(x, F - 19, e * (hu - 3), -hv - 8); s += prism(q[0], q[1], 2, 2, 19, m, { shadow: false, sw: 1.1 }); });
    for (var i = 0; i < 13; i++) g += '<rect x="' + n(-26 + i * 4) + '" y="-4.4" width="4" height="8.8" fill="#fff" stroke="' + INK + '" stroke-width=".7"' + NS + '/>';
    for (i = 0; i < 12; i++) if (i % 7 !== 2 && i % 7 !== 6) g += '<rect x="' + n(-23.4 + i * 4) + '" y="-.4" width="2.8" height="5" fill="' + INK + '"/>';
    s += '<g transform="' + onTop(c[0], c[1]) + '">' + g + '</g>';
    var f = { wait: '#ffe9a8', ok: '#d3ebc6', bad: '#f8d5cf' }[o.tone] || '#fff', k = Q(x, y, 0, 2);
    s += prism(k[0], k[1], 25, 1.4, 22, { top: '#fff', side: '#e7ddd0' }, { shadow: false, sw: 1.3 });
    s += '<g transform="' + onLeft(k[0], k[1], 1.4) + '"><rect x="-23.6" y="1.8" width="47.2" height="18.6" rx="1.4" fill="' + f + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>' + (o.label ? txt(0, 16, o.label, 13.4, { weight: 800, max: 42 }) : '<path d="M-14,11.4 H14" stroke="' + INK + '" stroke-opacity=".3" stroke-width="1.8" stroke-linecap="round"' + NS + '/>') + '</g>';
    return wrapG('ido-piano', s, o);
  }
  G.piano = function (x, y) { return { x: x, y: y, a: 42, t: 70, hu: 32, hv: 21 }; };

  // ---- the summer camp of exec-07 ----
  // CampFire: a fire with stones and a grill. In this course: the first step of a pipeline, which can throw.
  // o: meat ('ok' default | 'burnt': black, with smoke | 'none'), highlight, enter, dim. (x, y) is the grill, in the middle; floor at
  //    y + 30. Outline G.campFire(x, y).
  function CampFire(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 30, s = '', st = o.meat || 'ok', i, a;
    if (o.highlight) s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="44" ry="22" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="30" ry="15" fill="#57504a" stroke="' + INK + '" stroke-width="1.2"/>';
    var stone = function (k) { a = k * Math.PI / 5; return '<ellipse cx="' + n(x + 29 * Math.cos(a)) + '" cy="' + n(F - 2 + 14.5 * Math.sin(a)) + '" rx="7" ry="5.4" fill="' + (k % 2 ? '#cfc9c1' : '#b9b1a7') + '" stroke="' + INK + '" stroke-width="1.3"/>'; };
    for (i = 5; i < 10; i++) s += stone(i);
    s += '<path d="M' + P([x - 15, F + 3]) + ' L' + P([x + 14, F - 5]) + ' M' + P([x - 13, F - 6]) + ' L' + P([x + 15, F + 4]) + '" stroke="' + INK + '" stroke-width="8" stroke-linecap="round"/><path d="M' + P([x - 15, F + 3]) + ' L' + P([x + 14, F - 5]) + ' M' + P([x - 13, F - 6]) + ' L' + P([x + 15, F + 4]) + '" stroke="#a9704c" stroke-width="5.4" stroke-linecap="round"/>';
    s += '<path d="M' + P([x - 13, F - 2]) + ' q-3,-12 5,-19 q1,6 4,7 q0,-9 6,-13 q1,9 6,12 q2,-3 2,-5 q6,9 1,18 Z" fill="#f2a03d" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M' + P([x - 6, F - 2]) + ' q-2,-8 4,-11 q1,4 4,4 q4,4 1,7 Z" fill="#ffe08a"/>';
    for (i = 0; i < 5; i++) s += stone(i);
    [-24, 24].forEach(function (d) { s += '<path d="M' + P([x + d, F - 2]) + ' V' + n(y - 1) + '" stroke="' + INK + '" stroke-width="3" stroke-linecap="round"/>'; });
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="27" ry="13.5" fill="#8d8894" fill-opacity=".35" stroke="' + INK + '" stroke-width="2.2"/>';
    [-14, -5, 5, 14].forEach(function (d) { var h = 13.5 * Math.sqrt(1 - d * d / 729); s += '<path d="M' + P([x + d, y - h]) + ' V' + n(y + h) + '" stroke="' + INK + '" stroke-width="1.2"/>'; });
    if (st !== 'none') s += '<path d="M' + P([x - 14, y - 1]) + ' q2,-9 13,-8 q12,0 14,6 q1,7 -10,7 q-16,2 -17,-5 Z" transform="translate(0 3)" fill="' + (st === 'burnt' ? '#1c1a18' : '#7a3b28') + '"/><path d="M' + P([x - 14, y - 1]) + ' q2,-9 13,-8 q12,0 14,6 q1,7 -10,7 q-16,2 -17,-5 Z" fill="' + (st === 'burnt' ? '#3a3634' : '#b5624a') + '" stroke="' + INK + '" stroke-width="1.4"/>' + (st === 'burnt' ? '' : '<ellipse cx="' + n(x + 5) + '" cy="' + n(y - 3) + '" rx="4" ry="2.2" fill="#f3d9c4" stroke="' + INK + '" stroke-width=".8"/>');
    if (st === 'burnt') s += '<path d="M' + P([x - 8, y - 13]) + ' q-5,-6 0,-12 t0,-11 M' + P([x + 1, y - 13]) + ' q-5,-6 0,-12 t0,-13 M' + P([x + 10, y - 13]) + ' q-5,-6 0,-12 t0,-9" fill="none" stroke="#8d8894" stroke-width="2.8" stroke-linecap="round"/>';
    return wrapG('ido-campfire', s, o);
  }
  G.campFire = function (x, y) { return { x: x, y: y, a: 40, t: 34, hu: 22, hv: 22 }; };

  // ---- the vote count of exec-08 ----
  // CountTable: a person behind a table with a stack of bundles; the largest bundle is at the bottom. In this course: a worker of a
  // ForkJoinPool and its deque.
  // o: stack (a list of heights in px, the bottom one first, 5 at most, default [9, 6, 4, 3]), work (true: an open bundle in front of
  //    the person), person (false: nobody), shirt, skin, hair, bun, glasses, face, mat, highlight, enter, dim.
  // (x, y) is the top-face centre of the table (64 x 28); floor at y + 26. Outline G.countTable(x, y).
  function CountTable(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 14, s = '', L = (o.stack || [9, 6, 4, 3]).slice(0, 5), z = 0, c;
    var COL = [{ top: '#cfe3f6', side: '#8fb6e0' }, { top: '#f6d9c0', side: '#e0a577' }, { top: '#d3ebc6', side: '#93c07c' }, { top: '#e6dcf6', side: '#b79ce6' }, { top: '#ffe9a8', side: '#efb041' }];
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 13);
    if (o.person !== false) { c = Q(x, y + 26, 0, hv + 8); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' }); }
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var k = Q(x, y + 5, q[0], q[1]); s += prism(k[0], k[1], 2.4, 2.4, 21, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 5, o.mat || PAPER, { sdy: 4, sw: 1.5 });
    c = Q(x, y, -14, 0);
    L.forEach(function (h, i) { z += h; s += prism(c[0], c[1] - z, 11, 8, h, COL[i % 5], { shadow: false, sw: 1.2 }); });
    if (o.work) { c = Q(x, y, 15, -1); s += '<g transform="' + onTop(c[0], c[1]) + '"><rect x="-10" y="-8" width="9" height="13" rx="1" fill="#fff" stroke="' + INK + '" stroke-width="1"/><rect x="2" y="-7" width="9" height="13" rx="1" fill="#fff" stroke="' + INK + '" stroke-width="1"/><path d="M-8,-4.5 h5 M-8,-1.5 h5 M4,-3.5 h5 M4,-.5 h5" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1"/></g>'; }
    return wrapG('ido-counttable', s, o);
  }
  G.countTable = function (x, y) { return { x: x, y: y, a: 48, t: 26, hu: 34, hv: 16 }; };

  // BallotBox: a box with a slot and a vote that goes in. In this course: the data that a job splits.
  // o: big (true: a large heap of votes lies next to the slot), mat, highlight, enter, dim. (x, y) is the top-face centre; floor at
  //    y + 32. Outline G.ballotBox(x, y).
  function BallotBox(o) {
    o = o || {}; var x = o.x, y = o.y, hu = o.big ? 24 : 15, hv = o.big ? 18 : 13, h = 32, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, o.mat || { top: '#cfe3f6', side: '#7fa9d6' }, { sdy: 4, sw: 1.5 });
    s += '<path d="' + poly([Q(x, y, -9, -1.8), Q(x, y, -9, 1.8), Q(x, y, 9, 1.8), Q(x, y, 9, -1.8)]) + '" fill="#2b2833" stroke="' + INK + '" stroke-width="1"/>';
    s += '<path d="' + poly([Q(x, y, -6, 0), Q(x, y, 6, 0), Q(x, y, 6, 0, 15), Q(x, y, -6, 0, 15)]) + '" fill="#fff" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="-10" y="8" width="20" height="17" rx="1.6" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M-5,16.4 l3.6,4 l7,-8.4" fill="none" stroke="#3f9a52" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"' + NS + '/></g>';
    return wrapG('ido-ballotbox', s, o);
  }
  G.ballotBox = function (x, y) { return { x: x, y: y, a: 38, t: 32, hu: 22, hv: 18 }; };

  // ---- the laundry of exec-09 ----
  // Washer: a washing machine with a round window. In this course: the work of a pool, one task at a time.
  // o: state ('off' default | 'run': water in the window | 'bad': red water, a task that failed), highlight, enter, dim.
  // (x, y) is the top-face centre (36 x 30); floor at y + 48. Outline G.washer(x, y).
  function Washer(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 20, hv = 16, h = 48, s = '', st = o.state || 'off', g;
    if (o.highlight) s += ring(x, y + h, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, h, PAPER, { sdy: 4, sw: 1.6 });
    g = '<path d="M' + (-hu) + ',11 H' + hu + '" stroke="' + INK + '" stroke-width="1"' + NS + '/><rect x="-16" y="3.4" width="12" height="4.6" rx="1" fill="#cfe6f1" stroke="' + INK + '" stroke-width=".9"' + NS + '/><circle cx="6" cy="5.8" r="2.2" fill="' + (st === 'bad' ? '#e5534b' : '#9fd28f') + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/><circle cx="13" cy="5.8" r="2.2" fill="#efb041" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    g += '<circle cx="0" cy="28.5" r="14" fill="#cdd5df" stroke="' + INK + '" stroke-width="1.5"' + NS + '/><circle cx="0" cy="28.5" r="10.4" fill="' + (st === 'off' ? '#57606b' : '#eaf6fb') + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    if (st !== 'off') g += '<path d="M-10.2,29.5 q5,-4 10,0 t10.2,0 a10.4,10.4 0 0 1 -20.2,0 Z" fill="' + (st === 'bad' ? '#e98a80' : '#8fc1e0') + '"/><path d="M-4,33 l3,-4 l4,3 l3,-2 l-1,6 h-8 Z" fill="' + (st === 'bad' ? '#c0392b' : '#fff') + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-washer', s, o);
  }
  G.washer = function (x, y) { return { x: x, y: y, a: 38, t: 48, hu: 20, hv: 16 }; };

  // Basket: a laundry basket with shirts and an order ticket. In this course: one task with its context (the request id).
  // o: tag (6 characters at most), bad (true: the ticket is red), empty (true: no shirts), n (more baskets behind it: 0 to 2),
  //    highlight, enter, dim. (x, y) is the centre of the rim; floor at y + 26. Outline G.basket(x, y).
  function Basket(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i;
    if (o.highlight) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 27) + '" rx="' + (o.n ? 46 : 34) + '" ry="' + (o.n ? 23 : 17) + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    var one = function (bx, by) {
      var g = '<ellipse cx="' + n(bx) + '" cy="' + n(by + 27) + '" rx="22" ry="10" fill="' + SHADOW + '" opacity=".2" filter="url(#ido-blur-md)"/>';
      if (!o.empty) g += '<ellipse cx="' + n(bx) + '" cy="' + n(by) + '" rx="22" ry="9" fill="#a9814c" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([bx - 18, by]) + ' q1,-15 11,-13 q5,-7 12,-1 q12,0 13,14 Z" fill="#fff" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M' + P([bx - 8, by - 12]) + ' q3,6 10,4 M' + P([bx + 6, by - 12]) + ' q0,7 6,10" fill="none" stroke="' + INK + '" stroke-opacity=".45" stroke-width="1.1"/>';
      g += '<path d="M' + P([bx - 22, by]) + ' L' + P([bx - 17, by + 25]) + ' A17,7 0 0 0 ' + P([bx + 17, by + 25]) + ' L' + P([bx + 22, by]) + ' A22,9 0 0 1 ' + P([bx - 22, by]) + ' Z" fill="#e6c48f" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
      g += '<path d="M' + P([bx - 20.6, by + 9]) + ' A20.6,8.6 0 0 0 ' + P([bx + 20.6, by + 9]) + ' M' + P([bx - 19, by + 17]) + ' A19,8 0 0 0 ' + P([bx + 19, by + 17]) + '" fill="none" stroke="#b98a4f" stroke-width="1.4"/>';
      if (o.empty) g += '<ellipse cx="' + n(bx) + '" cy="' + n(by) + '" rx="22" ry="9" fill="#a9814c" stroke="' + INK + '" stroke-width="1.4"/>';
      return g;
    };
    for (i = Math.min(2, o.n || 0); i > 0; i--) s += one(x + i * 20, y - i * 5);
    s += one(x, y);
    if (o.tag) s += '<rect x="' + n(x - 25) + '" y="' + n(y + 6) + '" width="50" height="18" rx="2.4" fill="' + (o.bad ? '#f8d5cf' : '#fff') + '" stroke="' + (o.bad ? '#c0392b' : INK) + '" stroke-width="1.4"/>' + txt(x, y + 19.6, o.tag, 13, { weight: 800, max: 44 });
    return wrapG('ido-basket', s, o);
  }
  G.basket = function (x, y) { return { x: x, y: y, a: 34, t: 28, hu: 18, hv: 18 }; };

  // ---- the attic of co-07 ----
  // Typist: a person behind a table with a typewriter. In this course: the collector of a flow, which handles one value at a time.
  // o: lines (0 to 4 typed lines on the paper, default 1), torn (true: the paper is torn), person (false: nobody), shirt, skin, hair,
  //    bun, glasses, face, mat, highlight, enter, dim. (x, y) is the top-face centre of the table; floor at y + 26. Outline G.typist(x, y).
  function Typist(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 28, hv = 16, s = '', c, i, L = o.lines == null ? 1 : o.lines;
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 12);
    if (o.person !== false) { c = Q(x, y + 26, 0, hv + 8); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' }); }
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var k = Q(x, y + 5, q[0], q[1]); s += prism(k[0], k[1], 2.4, 2.4, 21, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 5, o.mat || PAPER, { sdy: 4, sw: 1.5 });
    c = Q(x, y, 1, 0);
    s += prism(c[0], c[1] - 6, 14, 9, 6, DARK, { shadow: false, sw: 1.2 });
    c = [c[0], c[1] - 6];
    s += prism(Q(c[0], c[1], 0, 4)[0], Q(c[0], c[1], 0, 4)[1] - 7, 15, 3.4, 7, DARK, { shadow: false, sw: 1.2 });
    for (i = 0; i < 8; i++) { var k = Q(c[0], c[1], -9 + (i % 4) * 6, i < 4 ? -2.4 : -6); s += '<ellipse cx="' + n(k[0]) + '" cy="' + n(k[1]) + '" rx="2" ry="1.2" fill="#f4f1ec"/>'; }
    var p = Q(c[0], c[1] - 7, 0, 4), g = '<path d="' + (o.torn ? 'M-11,0 V-19 l4,4 l4,-6 l5,7 l4,-5 l5,4 V0 Z' : 'M-11,0 V-25 H11 V0 Z') + '" fill="#fff" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"' + NS + '/>';
    for (i = 0; i < Math.min(4, L); i++) g += '<path d="M-7.5,' + (-4.6 - i * 4.4) + ' h' + [15, 12, 15, 10][i] + '" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1.5"' + NS + '/>';
    s += '<g transform="' + onLeft(p[0], p[1], 0) + '">' + g + '</g>';
    return wrapG('ido-typist', s, o);
  }
  G.typist = function (x, y) { return { x: x, y: y, a: 44, t: 26, hu: 30, hv: 18 }; };

  // FloorLamp: a lamp on a long foot. In this course: the code that runs at each end, such as onCompletion or finally.
  // o: on (default true), highlight, enter, dim. (x, y) is the centre of the shade; floor at y + 46. Outline G.floorLamp(x, y).
  function FloorLamp(o) {
    o = o || {}; var x = o.x, y = o.y, on = o.on !== false, s = '';
    if (o.highlight) s += ring(x, y + 46, 20, 20);
    if (on) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 46) + '" rx="38" ry="19" fill="#ffe9a8" opacity=".55"/>';
    s += cyl(x, y + 42, 11, 4, DARK.top, DARK.side) + '<path d="M' + P([x, y + 42]) + ' V' + n(y + 8) + '" stroke="' + INK + '" stroke-width="5"/><path d="M' + P([x, y + 42]) + ' V' + n(y + 8) + '" stroke="#8b929c" stroke-width="2.4"/>';
    if (on) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 10) + '" rx="14" ry="6" fill="#fff3c4" stroke="' + INK + '" stroke-width="1"/>';
    s += '<path d="M' + P([x - 10, y - 12]) + ' L' + P([x - 19, y + 9]) + ' A19,7.6 0 0 0 ' + P([x + 19, y + 9]) + ' L' + P([x + 10, y - 12]) + ' A10,4 0 0 0 ' + P([x - 10, y - 12]) + ' Z" fill="' + (on ? '#ffd45e' : '#9aa1ab') + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><ellipse cx="' + n(x) + '" cy="' + n(y - 12) + '" rx="10" ry="4" fill="' + (on ? '#fff3c4' : '#7d848e') + '" stroke="' + INK + '" stroke-width="1.3"/>';
    return wrapG('ido-floorlamp', s, o);
  }
  G.floorLamp = function (x, y) { return { x: x, y: y, a: 24, t: 48, hu: 13, hv: 13 }; };

  // ---- the beach of co-08 ----
  // BeachFlag: a flag on a mast that stands in the sand. In this course: a StateFlow, which has one value at each point in time.
  // o: color ('yellow' default | 'green' | 'red' | 'blue'), box (true: the rope is in a locked box: a read-only type for callers), highlight,
  //    enter, dim. (x, y) is the top of the mast; floor at y + 86. Outline G.beachFlag(x, y).
  function BeachFlag(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', c = { yellow: ['#ffd45e', '#e0a92c'], green: ['#8fd08a', '#4f9a55'], red: ['#f0796d', '#c0392b'], blue: ['#9cc4ee', '#4f86c6'] }[o.color || 'yellow'];
    if (o.highlight) s += ring(x, y + 86, 26, 26);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 86) + '" rx="27" ry="13" fill="#f0dcae" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(x) + '" cy="' + n(y + 83) + '" rx="15" ry="6.5" fill="#f9ecca"/>';
    s += '<path d="M' + P([x, y + 84]) + ' V' + n(y) + '" stroke="' + INK + '" stroke-width="5.4" stroke-linecap="round"/><path d="M' + P([x, y + 84]) + ' V' + n(y) + '" stroke="#e8e4dc" stroke-width="2.8" stroke-linecap="round"/><path d="M' + P([x + 4.6, y + 74]) + ' V' + n(y + 6) + '" stroke="' + INK + '" stroke-width="1" stroke-opacity=".6"/>';
    s += '<path d="M' + P([x + 2, y + 3]) + ' q12,-5 22,1 t20,1 v25 q-10,4 -20,-1 t-22,-1 Z" fill="' + c[0] + '" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/><path d="M' + P([x + 24, y + 4.5]) + ' q10,5 20,.6 v24.6 q-10,4 -20,-.8 Z" fill="' + c[1] + '" opacity=".45"/>';
    if (o.box) { s += prism(x, y + 54, 8, 6, 14, DARK, { shadow: false, sw: 1.3 }); s += '<g transform="' + onLeft(x, y + 54, 6) + '"><path d="M-3,6 v-2 a3,3 0 0 1 6,0 v2" fill="none" stroke="#ffd45e" stroke-width="1.6"' + NS + '/><rect x="-4" y="5.6" width="8" height="5.6" rx="1" fill="#ffd45e"/></g>'; }
    return wrapG('ido-beachflag', s, o);
  }
  G.beachFlag = function (x, y) { return { x: x + 6, y: y, a: 34, t: 88, hu: 18, hv: 18 }; };

  // Horn: a loudspeaker on a post. In this course: a SharedFlow, which gives an event to the listeners of that time.
  // o: on (true: sound comes out), highlight, enter, dim. (x, y) is the top; floor at y + 60. Outline G.horn(x, y).
  function Horn(o) {
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += ring(x, y + 60, 20, 20);
    s += cyl(x, y + 56, 12, 4, DARK.top, DARK.side) + '<path d="M' + P([x, y + 56]) + ' V' + n(y + 16) + '" stroke="' + INK + '" stroke-width="5.4"/><path d="M' + P([x, y + 56]) + ' V' + n(y + 16) + '" stroke="#8b929c" stroke-width="2.8"/>';
    s += '<path d="M' + P([x + 13, y + 8]) + ' L' + P([x - 12, y - 2]) + ' L' + P([x - 12, y + 30]) + ' L' + P([x + 13, y + 20]) + ' Z" fill="#f0a077" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/><rect x="' + n(x + 12) + '" y="' + n(y + 6) + '" width="10" height="16" rx="2.4" fill="#57606b" stroke="' + INK + '" stroke-width="1.5"/><ellipse cx="' + n(x - 12) + '" cy="' + n(y + 14) + '" rx="6.6" ry="16.4" fill="#f8d2b8" stroke="' + INK + '" stroke-width="1.6"/><ellipse cx="' + n(x - 11) + '" cy="' + n(y + 14) + '" rx="2.6" ry="6.6" fill="#57606b"/>';
    if (o.on) s += '<path d="M' + P([x - 23, y + 4]) + ' q-6,10 0,20 M' + P([x - 30, y - 2]) + ' q-9,16 0,32" fill="none" stroke="#e0762f" stroke-width="2.6" stroke-linecap="round"/>';
    return wrapG('ido-horn', s, o);
  }
  G.horn = function (x, y) { return { x: x, y: y, a: 34, t: 62, hu: 16, hv: 14 }; };

  // Visitor: the person of the object Person, with an outline that is taller, so a name "over" it is clear of the head. In this
  // course: a thread or a coroutine at the back of the drawing.
  // o: all the options of Person, and cap (a colour: a cap on the head). (x, y) is as in Person. Outline G.visitor(x, y).
  function Visitor(o) {
    o = o || {}; var x = o.x, y = o.y, k = {}, q, s = '';
    for (q in o) if (q !== 'enter' && q !== 'dim' && q !== 'cap') k[q] = o[q];
    s = D.Person(k);
    if (o.cap) s += '<path d="M' + P([x - 9.4, y - 12.5]) + ' a9.4,9.6 0 0 1 18.8,0 Z" fill="' + o.cap + '" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M' + P([o.face === 'left' ? x - 15 : x + 15, y - 12.2]) + ' H' + n(x) + '" stroke="' + INK + '" stroke-width="3.6" stroke-linecap="round"/>';
    return wrapG('ido-visitor', s, o);
  }
  G.visitor = function (x, y) { return { x: x, y: y, a: 44, t: 40, hu: 11, hv: 11 }; };

  // ---- the flower shop of co-09 ----
  // FlowerShelf: a low shelf with places for bunches of flowers. In this course: a channel with its capacity.
  // o: places (1 to 4, default 2), full (how many places have flowers, default 0), closed (true: a card that says "end" hangs at the
  //    front: the channel is closed), mat, highlight, enter, dim. (x, y) is the top-face centre; floor at y + 24. Outline
  //    G.flowerShelf(x, y).
  function FlowerShelf(o) {
    o = o || {}; var x = o.x, y = o.y, m = Math.max(1, Math.min(4, o.places || 2)), hu = 27, hv = 13, s = '', i, c, w = 2 * hu / m;
    if (o.highlight) s += ring(x, y + 24, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 24, o.mat || WOOD, { sdy: 4, sw: 1.5 });
    for (i = 1; i < m; i++) s += '<path d="M' + P(Q(x, y, -hu + i * w, -hv)) + ' L' + P(Q(x, y, -hu + i * w, hv)) + '" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.2" stroke-dasharray="3 2.4"/>';
    for (i = 0; i < Math.min(m, o.full || 0); i++) { c = Q(x, y, -hu + (i + .5) * w, 0); s += bunch(c[0], c[1], i); }
    if (o.closed) s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="-17" y="4" width="34" height="16" rx="1.6" fill="#fff" stroke="#c0392b" stroke-width="1.4"' + NS + '/>' + txt(0, 16.6, 'end', 13, { weight: 800 }) + '</g>';
    return wrapG('ido-flowershelf', s, o);
  }
  function bunch(x, y, i) {
    var C = [['#f0796d', '#ffd45e'], ['#f6a8c8', '#fff'], ['#b79ce6', '#ffd45e'], ['#ffd45e', '#f0796d']][i % 4], s = '<path d="M' + P([x - 6, y - 9]) + ' L' + P([x - 3.6, y + 2]) + ' H' + n(x + 3.6) + ' L' + P([x + 6, y - 9]) + ' Z" fill="#6fae63" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    [[-6.6, -12], [6.6, -12], [0, -17], [0, -10.4]].forEach(function (q, k) { s += '<circle cx="' + n(x + q[0]) + '" cy="' + n(y + q[1]) + '" r="4.8" fill="' + C[k % 2 && k > 1 ? 1 : 0] + '" stroke="' + INK + '" stroke-width="1.2"/><circle cx="' + n(x + q[0]) + '" cy="' + n(y + q[1]) + '" r="1.5" fill="' + (k === 3 ? C[0] : '#ffe9a8') + '"/>'; });
    return s;
  }
  G.flowerShelf = function (x, y) { return { x: x, y: y, a: 40, t: 24, hu: 28, hv: 14 }; };

  // Van: a delivery van with its side to the front. In this course: the caller that waits for the end of a loop, or for a full result.
  // o: load (true: flowers stand on its roof rack), mat, highlight, enter, dim. (x, y) is the top-face centre; floor at y + 40.
  //    Outline G.van(x, y).
  function Van(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 30, hv = 14, s = '', c, m = o.mat || { top: '#e6f0fb', side: '#9cc4ee' }, g;
    if (o.highlight) s += ring(x, y + 40, hu + 12, hv + 8);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 38) + '" rx="42" ry="20" fill="' + SHADOW + '" opacity=".18" filter="url(#ido-blur-md)"/>';
    c = Q(x, y, hu + 4, 0); s += prism(Q(x, y, -5, 0)[0], Q(x, y, -5, 0)[1], hu - 5, hv, 33, m, { shadow: false, sw: 1.5 });
    c = Q(x, y, hu - 2, 0); s += prism(c[0], c[1] + 14, 8, hv, 19, m, { shadow: false, sw: 1.5 });
    g = '<rect x="-29" y="6" width="32" height="15" rx="2" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><circle cx="-13" cy="13.5" r="5" fill="#f0796d" stroke="' + INK + '" stroke-width="1"' + NS + '/><circle cx="-13" cy="13.5" r="1.8" fill="#ffe9a8"/><rect x="7" y="5" width="11" height="10" rx="1.4" fill="#cfe6f1" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
    [-20, 20].forEach(function (q) { g += '<circle cx="' + q + '" cy="33.6" r="6.6" fill="#39414b" stroke="' + INK + '" stroke-width="1.4"' + NS + '/><circle cx="' + q + '" cy="33.6" r="2.6" fill="#cdd5df"/>'; });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.load) [-22, -7, 8].forEach(function (u, i) { c = Q(x, y, u, 0); s += bunch(c[0], c[1], i); });
    return wrapG('ido-van', s, o);
  }
  G.van = function (x, y) { return { x: x, y: y, a: 46, t: 40, hu: 34, hv: 16 }; };

  // ---- the theatre of co-10 ----
  // TheatreStage: a small theatre stage with red curtains. In this course: a test that runs in the test scope.
  // o: open (true: the curtains are at the sides), crown (true: a crown lies on a stand in the middle), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 80. Outline G.theatreStage(x, y).
  function TheatreStage(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 38, hv = 10, s = '', g = '', i, R = '#d9584c', E = '#a93a30';
    if (o.highlight) s += ring(x, y + 80, hu + 8, hv + 12);
    s += prism(x, y + 68, hu, hv + 5, 12, WOOD, { sdy: 4, sw: 1.5 });
    g += '<rect x="' + -hu + '" y="4" width="' + 2 * hu + '" height="62" fill="#3a3350" stroke="' + INK + '" stroke-width="1.4"' + NS + '/>';
    if (o.open) {
      g += '<ellipse cx="0" cy="62" rx="20" ry="4" fill="#ffe9a8" opacity=".8"/><path d="M-9,4 L-20,62 H20 L9,4 Z" fill="#ffe9a8" opacity=".22"/>';
      if (o.crown) g += '<path d="M-5,62 V48 H5 V62 Z" fill="#c9ced6" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-10,47 V32 l5,6 l5,-9 l5,9 l5,-6 V47 Z" fill="#ffd45e" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"' + NS + '/><circle cx="0" cy="42" r="2" fill="#e5534b"/>';
      [-1, 1].forEach(function (k) { g += '<path d="M' + k * hu + ',4 H' + k * 13 + ' q' + k * 3 + ',30 ' + k * 14 + ',34 q' + k * 1 + ',14 ' + k * -1 + ',28 H' + k * hu + ' Z" fill="' + R + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"' + NS + '/><path d="M' + k * 31 + ',8 V62 M' + k * 24 + ',8 q' + k * 2 + ',20 ' + k * 5 + ',26" fill="none" stroke="' + E + '" stroke-width="1.4"' + NS + '/>'; });
    } else {
      g += '<rect x="' + -hu + '" y="4" width="' + 2 * hu + '" height="62" fill="' + R + '" stroke="' + INK + '" stroke-width="1.4"' + NS + '/>';
      for (i = -3; i <= 3; i++) g += '<path d="M' + i * 9.6 + ',12 V65" stroke="' + (i ? E : INK) + '" stroke-width="1.5"' + NS + '/>';
    }
    g += '<path d="M' + -hu + ',2 H' + hu + ' V12 q-6.3,7 -12.6,0 q-6.3,7 -12.7,0 q-6.3,7 -12.7,0 q-6.3,7 -12.7,0 q-6.3,7 -12.7,0 q-6.3,7 -12.6,0 Z" fill="#ffd45e" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv - 8) + '">' + g + '</g>';
    return wrapG('ido-theatrestage', s, o);
  }
  G.theatreStage = function (x, y) { return { x: x, y: y, a: 44, t: 80, hu: 40, hv: 14 }; };

  // FogMachine: a box on wheels that blows fog. In this course: a coroutine that never ends (a poll loop, a collector).
  // o: on (true: fog comes out), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 26. Outline G.fogMachine(x, y).
  function FogMachine(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 18, hv = 12, s = '', c;
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, 24, { top: '#cdd5df', side: '#8b95a3' }, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, hv) + '"><circle cx="-8" cy="11" r="6" fill="#39414b" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><circle cx="7" cy="8" r="2.4" fill="' + (o.on ? '#8fd08a' : '#f0796d') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M2,16 h11" stroke="' + INK + '" stroke-width="1.6"' + NS + '/></g>';
    if (o.on) { c = Q(x, y, -8, hv); [[-9, 15, 6], [-18, 20, 8], [-30, 19, 8], [-25, 28, 8], [-13, 27, 6]].forEach(function (q) { s += '<circle cx="' + n(c[0] + q[0]) + '" cy="' + n(c[1] + q[1]) + '" r="' + q[2] + '" fill="#eef3f8" stroke="#9aa7b6" stroke-width="1.2"/>'; }); }
    return wrapG('ido-fogmachine', s, o);
  }
  G.fogMachine = function (x, y) { return { x: x, y: y, a: 34, t: 28, hu: 20, hv: 14 }; };

  // ---- the bicycle shop of co-11 ----
  // Bicycle: a bicycle on a low stand, with its side along U. In this course: the job that the code must end (a request).
  // o: wheel (false: the front wheel is missing), color, flag (true: a start number is on it: it is ready for the race), highlight,
  //    enter, dim. (x, y) is the top edge; floor at y + 56. Outline G.bicycle(x, y).
  function Bicycle(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = '', c = o.color || '#e5534b';
    if (o.highlight) s += ring(x, y + 56, 42, 16);
    s += prism(x, y + 52, 30, 7, 4, WOOD, { sdy: 3, sw: 1.3 });
    var wh = function (cx) { var k = '<circle cx="' + cx + '" cy="36" r="14" fill="none" stroke="' + INK + '" stroke-width="4.6"/><circle cx="' + cx + '" cy="36" r="14" fill="none" stroke="#6b7480" stroke-width="1.8"/>', i; for (i = 0; i < 4; i++) k += '<path d="M' + n(cx - 12.6 * Math.cos(i * Math.PI / 4)) + ',' + n(36 - 12.6 * Math.sin(i * Math.PI / 4)) + ' L' + n(cx + 12.6 * Math.cos(i * Math.PI / 4)) + ',' + n(36 + 12.6 * Math.sin(i * Math.PI / 4)) + '" stroke="#8b95a3" stroke-width=".9"/>'; return k + '<circle cx="' + cx + '" cy="36" r="2.6" fill="#cdd5df" stroke="' + INK + '" stroke-width="1"/>'; };
    g += wh(-21) + (o.wheel === false ? '<circle cx="21" cy="36" r="14" fill="none" stroke="#c0392b" stroke-width="1.6" stroke-dasharray="3.4 3"/>' : wh(21));
    var F = 'M-21,36 L-9,18 H12 L-2,36 Z M-2,36 L-11,14 M21,36 L11,12';
    g += '<path d="' + F + '" fill="none" stroke="' + INK + '" stroke-width="5.6" stroke-linejoin="round" stroke-linecap="round"/><path d="' + F + '" fill="none" stroke="' + c + '" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>';
    g += '<path d="M-17,12.6 H-6" stroke="' + INK + '" stroke-width="4.6" stroke-linecap="round"/><path d="M11,12 L10,8 H17 q4,1 3,5" fill="none" stroke="' + INK + '" stroke-width="3" stroke-linecap="round"/><circle cx="-2" cy="36" r="4" fill="#cdd5df" stroke="' + INK + '" stroke-width="1.4"/>';
    if (o.flag) g += '<rect x="-7" y="17" width="16" height="13" rx="1.6" fill="#fff" stroke="' + INK + '" stroke-width="1.3"/><path d="M-3.4,23.6 l3,3.4 l5.4,-6.6" fill="none" stroke="#3f9a52" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>';
    s += '<g transform="' + onLeft(x, y, 0) + '">' + g + '</g>';
    return wrapG('ido-bicycle', s, o);
  }
  G.bicycle = function (x, y) { return { x: x, y: y, a: 46, t: 56, hu: 36, hv: 8 }; };

  // The catalog of this course: the things above, and what each thing of library.js stands for in the JVM lessons.
  var JVM_CATALOG = [
    { name: 'Tally', geo: 'tally', what: 'a paper tally with its total: one shared variable (a counter, a balance, a list of records)' },
    { name: 'Pen', geo: 'pen', what: 'one pen in a holder: a lock (state in | out); the packet "mine" is the pen on its way to a thread' },
    { name: 'Till', geo: 'till', what: 'a cash register: the own work of one thread, next to its cashier' },
    { name: 'Cabinet', geo: 'cabinet', what: 'a filing cabinet with three drawers: the heap, the store that all threads share (open: the drawer that is out)' },
    { name: 'Adder', geo: 'adder', what: 'an adding machine: a core of the processor, which a thread needs while it works' },
    { name: 'Cook', geo: 'cook', what: 'a cook with a white hat behind a stove or a chopping board: a worker thread (state idle | work, order: the task that it runs, note: an interrupt)' },
    { name: 'Rail', geo: 'rail', what: 'a kitchen rail with order tickets: the work queue of a pool (orders, slots: its capacity, closed: the pool takes no new task; a red ticket is a poison pill)' },
    { name: 'Waiter', geo: 'waiter', what: 'a waiter with an apron, or the manager with a tie (manager: true): the code that sends tasks to a pool, or that closes the pool' },
    { name: 'MailDesk', geo: 'mailDesk', what: 'the desk of one clerk, with a place for a note: the interrupt flag of a thread (note: a short text, or none)' },
    { name: 'LetterTray', geo: 'letterTray', what: 'a tray with letters: the work that waits for a thread, an outbox (letters: 0 to 3)' },
    { name: 'PostBox', geo: 'postBox', what: 'a post box: the place where finished work goes, a broker or a remote service' },
    { name: 'AlarmClock', geo: 'alarmClock', what: 'an alarm clock: the end of a timed wait, a sleep or a timeout (ringing: true)' },
    { name: 'GlassVault', geo: 'glassVault', what: 'a vault with glass walls, one door, one key on a hook and a balance book: shared data behind a monitor (key in | out, book: a short value)' },
    { name: 'Bin', geo: 'bin', what: 'an open waste bin (ticket: the order in it): work that a pool drops with no error' },
    { name: 'Bell', geo: 'bell', what: 'a brass bell on a post: a signal to threads that wait, notify or notifyAll (ringing: true)' },
    { name: 'Bench', geo: 'bench', what: 'a bench with the people who sit on it: the wait set of a monitor (sit: a list of cook | waiter)' },
    { name: 'Oven', geo: 'oven', what: 'an oven with ten places: a slow service or a connection pool that a thread waits for (dishes: how many are inside, count: a number on the display, limit: a bulkhead)' },
    { name: 'Chef', geo: 'chef', what: 'a cook with no station, on the same floor level as Waiter: a consumer thread next to its producers' },
    { name: 'OrderScreen', geo: 'orderScreen', what: 'the screen of a takeaway counter: a Future and its state (ticket, word, tone)' },
    { name: 'Hob', geo: 'hob', what: 'a hob with six places: the coroutines of one thread (pots: a list of boil | still | burnt), and the timer that resumes them (timer: set | ring)' },
    { name: 'RecipeBook', geo: 'recipeBook', what: 'an open recipe book with a red bookmark: a suspend function and its continuation (mark: the number of the next step)' },
    { name: 'Telephone', geo: 'telephone', what: 'a telephone on a small table: a call to a library or a slow service, and its callback (state down | ring | up)' },
    { name: 'Stall', geo: 'stall', what: 'a market stall with a striped awning: a slow service that answers later (answer: true, closed: the call fails)' },
    { name: 'DinnerTable', geo: 'dinnerTable', what: 'a table with the plates of one course: a scope that ends when each child is done (plates: empty | full | cover), or the place of a cancel (note)' },
    { name: 'Trolley', geo: 'trolley', what: 'a serving trolley with three places: a node of the job tree that waits for its children (dishes: cover or empty, off: cancelled)' },
    { name: 'Burner', geo: 'burner', what: 'a small stove with one pot: one coroutine, a child in the job tree (state on | off | burnt | done)' },
    { name: 'House', geo: 'house', what: 'the house of a neighbour: work outside the job tree, GlobalScope (smoke: it still works)' },
    { name: 'HelperRow', geo: 'helperRow', what: 'three helpers behind a counter with cutting boards, or on a bench: the threads of a dispatcher (place: boards | bench, people: chop | wait | idle, limit: the number on its sign)' },
    { name: 'FrontDoor', geo: 'frontDoor', what: 'a front door with a mat: the place where a slow answer comes in (open, parcel)' },
    { name: 'NotedDish', geo: 'notedDish', what: 'a dish with a paper note: a coroutine and its context (note: a short word)' },
    { name: 'LentilTable', geo: 'lentilTable', what: 'a helper with a sack of lentils: a long calculation with no pause, which hears a cancel only at a check (sack: full | half | empty, stones: 0 to 5)' },
    { name: 'BakeTray', geo: 'bakeTray', what: 'a baking tray: one child of a scope with a result of its own (what: cookies | scones | muffins | cake, state: baking | baked | burnt | stopped)' },
    { name: 'Car', geo: 'car', what: 'a small car with a load: a thread that wants two locks, one after the other (mat, dir: 1 | -1, load: bread | fish)' },
    { name: 'Bridge', geo: 'bridge', what: 'a bridge with one lane, in two halves: two locks (north, south: the car that holds a half, numbers: the order of the locks)' },
    { name: 'KeyRack', geo: 'keyRack', what: 'a board with one or two keys on hooks: the locks that a thread takes before it starts (keys: a short text, or an empty hook)' },
    { name: 'ReadingRoom', geo: 'readingRoom', what: 'a room of a library with a table: shared data behind a read-write lock (readers: 0 to 8, keeper: the writer alone, sign: the stamp on the door, closed)' },
    { name: 'BookCart', geo: 'bookCart', what: 'a cart for books that come back: a bounded buffer (books: 0 to 3, slots: 1 to 3)' },
    { name: 'BidBoard', geo: 'bidBoard', what: 'a blackboard with one number: an atomic variable (value, stamp, bad)' },
    { name: 'Bidder', geo: 'bidder', what: 'a person with a numbered paddle: a thread that wants to write its value (bid)' },
    { name: 'PictureStack', geo: 'pictureStack', what: 'framed pictures, one on the other: a stack of nodes behind one reference (list: the letters, the top one first)' },
    { name: 'CardCabinet', geo: 'cardCabinet', what: 'a wide cabinet with six drawers of cards: a hash map and its bins (open: a list of [drawer, text])' },
    { name: 'WallBoard', geo: 'wallBoard', what: 'a white board with up to four lines: data that many threads read and few write (rows, torn: in the middle of a change)' },
    { name: 'CountGate', geo: 'countGate', what: 'a wide door with a number over it: a CountDownLatch or a CyclicBarrier (count, open)' },
    { name: 'Balcony', geo: 'balcony', what: 'a balcony with people and a limit: a service that accepts only some calls at one time (people: 0 to 8, limit, crack: too many)' },
    { name: 'TokenRack', geo: 'tokenRack', what: 'a board with round tokens on hooks: a Semaphore and its permits (tokens: 0 to 8)' },
    { name: 'RoundTable', geo: 'roundTable', what: 'a round table with five people and five chopsticks: five threads and five locks (hold, eat, seats, numbers)' },
    { name: 'Crowd', geo: 'crowd', what: 'people who stand close together: many threads that come at the same time (people: 1 to 8)' },
    { name: 'ServiceDesk', geo: 'serviceDesk', what: 'a counter with a clerk and a sign: a thread with its own work, or the code under test (sign, bad, clerk, sleep)' },
    { name: 'Lighthouse', geo: 'lighthouse', what: 'a lighthouse with a fog horn: a repeating task of a scheduler (horn: quiet | sound | stuck, lamp)' },
    { name: 'Ship', geo: 'ship', what: 'a small ship on the water: the code that depends on a signal, or a thing that arrives one time (mat, load)' },
    { name: 'Piano', geo: 'piano', what: 'a piano with a price label: a CompletableFuture and its value (label, tone: wait | ok | bad)' },
    { name: 'CampFire', geo: 'campFire', what: 'a camp fire with a grill: the first step of a pipeline, which can throw (meat: ok | burnt | none)' },
    { name: 'CountTable', geo: 'countTable', what: 'a table with a person and a stack of bundles, the largest one at the bottom: a worker of a ForkJoinPool and its deque (stack, work)' },
    { name: 'BallotBox', geo: 'ballotBox', what: 'a box with votes: the data that a job splits (big)' },
    { name: 'Washer', geo: 'washer', what: 'a washing machine: the work of a pool (state: off | run | bad)' },
    { name: 'Basket', geo: 'basket', what: 'a laundry basket with an order ticket: one task with its context, the request id (tag, bad, empty, n: more baskets behind it)' },
    { name: 'Typist', geo: 'typist', what: 'a person behind a table with a typewriter: the collector of a flow (lines, torn, person)' },
    { name: 'FloorLamp', geo: 'floorLamp', what: 'a lamp on a long foot: the code that runs at each end (on)' },
    { name: 'BeachFlag', geo: 'beachFlag', what: 'a flag on a mast: a StateFlow, which has one value at each point in time (color, box)' },
    { name: 'Horn', geo: 'horn', what: 'a loudspeaker on a post: a SharedFlow, which gives an event to the listeners of that time (on)' },
    { name: 'Visitor', geo: 'visitor', what: 'a person whose name can be over the head, also with a cap (cap, and all the options of Person)' },
    { name: 'FlowerShelf', geo: 'flowerShelf', what: 'a shelf with places for flowers: a channel with its capacity (places, full, closed)' },
    { name: 'Van', geo: 'van', what: 'a delivery van: the caller that waits for the full result (load)' },
    { name: 'TheatreStage', geo: 'theatreStage', what: 'a theatre stage with curtains: a test in its test scope (open, crown)' },
    { name: 'FogMachine', geo: 'fogMachine', what: 'a machine that blows fog: a coroutine that never ends (on)' },
    { name: 'Bicycle', geo: 'bicycle', what: 'a bicycle on a stand: the job that the code must end (wheel, flag)' }
  ];
  Object.assign(D, { Tally: Tally, Pen: Pen, Till: Till, Cabinet: Cabinet, Adder: Adder, Cook: Cook, Rail: Rail, Waiter: Waiter, MailDesk: MailDesk, LetterTray: LetterTray, PostBox: PostBox, AlarmClock: AlarmClock, GlassVault: GlassVault, Bin: Bin, Bell: Bell, Bench: Bench, Oven: Oven, Chef: Chef, OrderScreen: OrderScreen, Hob: Hob, RecipeBook: RecipeBook, Telephone: Telephone, Stall: Stall, DinnerTable: DinnerTable, Trolley: Trolley, Burner: Burner, House: House, HelperRow: HelperRow, FrontDoor: FrontDoor, NotedDish: NotedDish, LentilTable: LentilTable, BakeTray: BakeTray,
    Car: Car, Bridge: Bridge, KeyRack: KeyRack, ReadingRoom: ReadingRoom, BookCart: BookCart, BidBoard: BidBoard, Bidder: Bidder, PictureStack: PictureStack, CardCabinet: CardCabinet, WallBoard: WallBoard, CountGate: CountGate, Balcony: Balcony, TokenRack: TokenRack, RoundTable: RoundTable, Crowd: Crowd, ServiceDesk: ServiceDesk,
    Lighthouse: Lighthouse, Ship: Ship,
    Piano: Piano,
    CampFire: CampFire,
    CountTable: CountTable, BallotBox: BallotBox,
    Washer: Washer, Basket: Basket,
    Typist: Typist, FloorLamp: FloorLamp,
    BeachFlag: BeachFlag, Horn: Horn,
    Visitor: Visitor,
    FlowerShelf: FlowerShelf, Van: Van,
    TheatreStage: TheatreStage, FogMachine: FogMachine,
    Bicycle: Bicycle });
  JVM_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
