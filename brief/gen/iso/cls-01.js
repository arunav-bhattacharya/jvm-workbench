// The isometric scene of cls-01. site/isofig.cjs runs this file and writes cls-01.json.

// Part 6: one class file and two loaders. From TwoLoadersDemo.
// The picture of the lesson: two stage managers make a crown from the same drawing, and each one has an own till with an
// own count. A crown of the left one goes to the main stage, and the gate stays closed: the main stage accepts only its own.
// Layout: a rhombus. The tall drawing board is at the back on the centre line, the two stage managers are a mirror pair,
// and the low gate is at the front on the centre line. The accent is on the name of the gate.
figures.loaders = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 286; ox = 170; oy = 162; d = 8.8; k = 0.78; s = 0.74; } else { W = 700; H = 338; ox = 350; oy = 194; d = 11.6; k = 1; s = 1; }
  var h = d / 2;
  var board = O.node(ox, oy, -h, h), gate = O.node(ox, oy, h, -h), a = O.node(ox, oy, -h, -h), b = O.node(ox, oy, h, h);
  var bd = { s: s, kind: 'lines', m: 'lilac' }, rg = { s: s * 0.92 }, gt = { s: s, flip: true };
  kids.push(O.floor(W, H, ox, oy));
  var zb = T.size('board', bd), zr = T.size('register', rg), zg = T.size('gate', gt);
  var tall = (zr.u + zr.h / 14) * STEP * 0.8 - 7 * s;
  var s1 = O.trim(board, a, zb.v * STEP + 14, tall + 8), s2 = O.trim(board, b, zb.u * STEP + 12, tall + 8);
  var s3 = O.trim(a, gate, zr.u * STEP + 10, (zg.u + zg.h / 14) * STEP + 10);
  [s1, s2, s3].forEach(function (q) { kids.push(O.link(q, 'call', true)); });
  // Objects, back to front. A stage manager stands one step behind the till, to its outer side.
  kids.push(T.board(board[0], board[1], bd));
  var out = 17 * s, up = 12 * s;
  kids.push(T.person(a[0] - out, a[1] - up, 'person', k, { m: 'mint' }), T.register(a[0], a[1], rg));
  kids.push(T.person(b[0] + out, b[1] - up, 'person', k, { m: 'mint', face: 'left' }), T.register(b[0], b[1], { s: rg.s, flip: true }));
  kids.push(T.gate(gate[0], gate[1], gt));
  function pair(y, at, l, r) {
    var w = Math.max(+O.tag(0, 0, l).firstChild.getAttribute('width'), +O.tag(0, 0, r).firstChild.getAttribute('width'));
    var x0 = Math.max(8, at - w / 2);
    kids.push(O.tag(x0, y, l, { anchor: 'start' }), O.tag(W - x0, y, r, { anchor: 'end' }));
  }
  var above = zb.h + 7 * (zb.u + zb.v) + 17, over = 64 * k + up + 18, low = 7 * (zg.u + zg.v) + 20;
  pair(a[1] - over, a[0] - out / 2, phone ? 'plugin-1: hits 2' : 'Loader plugin-1: hits = 2', phone ? 'plugin-2: hits 0' : 'Loader plugin-2: hits = 0');
  kids.push(O.tag(board[0], board[1] - above, phone ? 'One file: Counter.class' : 'One drawing: the file Counter.class'));
  kids.push(O.tag(gate[0], gate[1] + low, phone ? 'Cast to the Counter of app' : 'Closed gate: the cast to the Counter of app', { tone: 'accent' }));
  var words = ['defineClass', 'defineClass', 'an object goes to the cast'];
  [[s1, 1, -13, -14, 'end'], [s2, 2, 13, -14, 'start'], [s3, 3, -13, 24, 'end']].forEach(function (m) {
    var p = O.mid(m[0], 0.5);
    if (m[1] < 3) { var off = (Math.abs(O.mid(s1, 0.5)[0] - ox) + Math.abs(O.mid(s2, 0.5)[0] - ox)) / 2; p = [ox + (m[1] === 1 ? -off : off), board[1] + off / 2]; }   // a mirror pair
    kids.push(O.step(p[0], p[1], m[1], true));
    if (!phone) kids.push(O.note(p[0] + m[2], p[1] + m[3], words[m[1] - 1], { anchor: m[4] }));
  });
  var story = 'A drawing board at the back holds one class file, Counter.class. 1 and 2: two stage managers, the loaders plugin-1 and plugin-2, each define their own class from it. ' +
    'Each one has an own till: the static field hits is 2 at plugin-1 and 0 at plugin-2. 3: an object of plugin-1 goes to a gate, the cast to the Counter of the app loader. The gate is closed.';
  var legend = ['plugin-1 defines a class from the file', 'plugin-2 defines another class from the same file', 'An object of plugin-1 comes to the cast, and the JVM refuses it'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
