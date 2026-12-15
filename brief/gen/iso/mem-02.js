// The isometric scene of mem-02. site/isofig.cjs runs this file and writes mem-02.json.

// Part 1: two threads, each with its own TLAB, and the eden that they share. From the text of part 1.
// The picture of the lesson: a warehouse. Each worker has an own table for new boxes, and goes to the shared shelves
// only when the table is full.
// Layout: the tall shelves (lockers) are at the back on the centre line. The two workers are a mirror pair, and each
// one stands behind a table. The tables are at the outer sides, so that the link of B is free. Only worker B has a link: A still has room, so A goes nowhere.
figures.tlab = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, h, k, s;
  if (phone) { W = 340; H = 226; ox = 170; oy = 148; h = 4; k = 0.8; s = 0.75; } else { W = 700; H = 306; ox = 350; oy = 222; h = 7; k = 1.05; s = 1.1; }
  var step = phone ? 1.9 : 2.5;                                       // from a worker to the middle of the table
  var eden = O.node(ox, oy, -h, h), a = O.node(ox, oy, -h, -h), b = O.node(ox, oy, h, h);
  var ta = O.node(ox, oy, -h, -h - step), tb = O.node(ox, oy, h + step, h);
  var wall = { s: s, cols: phone ? 4 : 5, rows: 4, m: 'lilac' }, left = { s: s, len: 3, dep: 1.6, m: 'butter' }, right = { s: s, len: 3, dep: 1.6, m: 'butter', flip: true };
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10, ze = T.size('lockers', wall), zt = T.size('table', right);
  var s1 = O.trim(b, eden, body, ze.u * STEP + 12);
  kids.push(O.link(s1, 'call', false));
  // Objects, back to front.
  kids.push(T.lockers(eden[0], eden[1], wall));
  kids.push(T.person(a[0], a[1], 'person', k, { m: 'mint' }), T.person(b[0], b[1], 'person', k, { m: 'mint', face: 'left' }));
  kids.push(T.table(ta[0], ta[1], left), T.table(tb[0], tb[1], right));
  // The boxes: three places on each table, from the back to the front. A has one box, B has three.
  function box(t, dx, place) { var x = place * 0.95 * s; return T.parcel(t[0] + dx * 14 * x, t[1] + 7 * x - zt.h, { s: s * 0.36 }); }
  kids.push(box(ta, 1, -1));
  [-1, 0, 1].forEach(function (p) { kids.push(box(tb, -1, p)); });
  function pair(y, l, r, at, tone) {
    var w = Math.max(+O.tag(0, 0, l).firstChild.getAttribute('width'), +O.tag(0, 0, r).firstChild.getAttribute('width'));
    var x0 = Math.max(8, at - w / 2);
    kids.push(O.tag(x0, y, l, { anchor: 'start' }), O.tag(W - x0, y, r, { anchor: 'end', tone: tone }));
  }
  var up = 80 * k + 12, above = ze.h + 7 * (ze.u + ze.v) + 17, low = 7 * (zt.u + zt.v) + 20;
  kids.push(O.tag(eden[0], eden[1] - above, phone ? 'Shared eden' : 'Shared shelves: eden'));
  if (phone) { pair(a[1] - up, 'Thread A', 'Thread B', a[0]); pair(ta[1] + low, 'TLAB: has room', 'TLAB: is full', ta[0]); }
  else { pair(a[1] - up, 'Worker A: a thread', 'Worker B: a thread', a[0]); pair(ta[1] + low, 'Own table: a TLAB with room', 'Own table: a TLAB that is full', ta[0]); }
  var m = O.mid(s1, 0.42);
  kids.push(O.step(m[0], m[1], 1, false));
  if (!phone) kids.push(O.note(m[0] - 15, m[1] + 19, 'B gets a new TLAB', { anchor: 'end' }));
  var story = 'Two workers put new boxes on their own tables. The shared shelves are behind them. Worker A has room on the table, and does not go to the shelves. ' +
    '1: the table of worker B is full, so B goes to the shared shelves one time, and gets a new table. The workers are threads, the tables are TLABs, and the shelves are eden.';
  return { svg: O.svg(W, H, story, kids), legend: phone ? [{ n: 1, text: 'B goes to the shared eden one time, for a new TLAB', on: true }] : null };
};
