// The isometric scene of pat-01. site/isofig.cjs runs this file and writes pat-01.json.

// Part 3: two threads at the door of the class Holder. From the lines of LazyRaceDemo (holder idiom) and FirstUse.
// The picture of the lesson: the shop has one price list, and its room has one door. Clerk A goes in first and writes the
// list. Clerk B waits at the door, and then reads the same list.
// Layout: a rhombus. The tall door is at the back on the centre line, the low book is at the front on the centre line,
// and the two clerks are a mirror pair. Each link comes to its object from the open floor.
figures.holder = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 250; ox = 170; oy = 143; d = 8; k = 0.8; s = 0.7; } else { W = 700; H = 322; ox = 350; oy = 186; d = 11; k = 1; s = 1; }
  var h = d / 2;
  var door = O.node(ox, oy, -h, h), list = O.node(ox, oy, h, -h), a = O.node(ox, oy, -h, -h), b = O.node(ox, oy, h, h);
  var wall = { s: s, open: true }, small = { s: s };
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10, zb = T.size('book', small);
  // The open leaf of the door comes 1.97 grid steps out of the wall, to the side of clerk A.
  // The book is low, so it hides almost no floor behind it: the cut is its half-size along v plus 12 px.
  var s1 = O.trim(a, door, body, 1.97 * s * STEP + 12), s2 = O.trim(list, b, zb.v * STEP + 12, body);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front.
  kids.push(T.door(door[0], door[1], wall));
  kids.push(T.person(a[0], a[1], 'person', k, { m: 'mint' }), T.person(b[0], b[1], 'person', k, { face: 'left', m: 'mint' }));
  kids.push(T.book(list[0], list[1], small));
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, a[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  var zd = T.size('door', wall), up = 80 * k + 14, above = zd.h + 7 * (zd.u + zd.v) + 17, low = 7 * (zb.u + zb.v) + 20;
  if (phone) {
    pair(a[1] - up, 'A: first', 'B: waits');
    kids.push(O.tag(door[0], door[1] - above, 'Door: the class Holder'), O.tag(list[0], list[1] + low, 'One list: INSTANCE', { tone: 'accent' }));
  } else {
    pair(a[1] - up, 'Clerk A: the first thread', 'Clerk B: waits at the door');
    kids.push(O.tag(door[0], door[1] - above, 'Door: the start of the class Holder'), O.tag(list[0], list[1] + low, 'One price list: INSTANCE', { tone: 'accent' }));
  }
  var words = ['goes in, and writes the list', 'gets the same list'];
  [[s1, 1], [s2, 2]].forEach(function (mk) {
    var p = O.mid(mk[0], 0.42);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + 15, p[1] + 19, words[mk[1] - 1], { anchor: 'start' }));
  });
  var story = 'Two clerks come to a room with one door. The room is the class Holder, and the JVM keeps the door. ' +
    '1: clerk A, the first thread, goes in and writes the price list. Clerk B, the second thread, waits at the door. ' +
    '2: then clerk B gets the same price list. There is one list, the field INSTANCE.';
  var legend = ['A goes in, and writes the list. B waits', 'Then B gets the same list'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
