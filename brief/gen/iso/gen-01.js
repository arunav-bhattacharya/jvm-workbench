// The isometric scene of gen-01. site/isofig.cjs runs this file and writes gen-01.json.

// Part 1: a box of Any in the storeroom of a fruit shop. From the three lines of AnyBoxDemo.
// The picture of the lesson: the back room fills a box on the shelf, and the clerk reads the box at the counter.
// Layout: a rhombus. The tall wall of boxes is at the back on the centre line, the low counter is at the front on the
// centre line, and the two people are a mirror pair at the left and the right. Each link comes to its object from
// the open floor, so the cut at each end is short.
figures.box = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 250; ox = 170; oy = 137; d = 8; k = 0.8; s = 0.7; } else { W = 700; H = 312; ox = 350; oy = 178; d = 11; k = 1; s = 1; }
  var h = d / 2;
  var shelf = O.node(ox, oy, -h, h), desk = O.node(ox, oy, h, -h), a = O.node(ox, oy, -h, -h), b = O.node(ox, oy, h, h);
  var wall = { s: s, cols: 4, rows: 3, lit: [5] }, top = { s: s * 0.9, len: 3, dep: 1.6 };
  // The px from the centre of an object to a point `gap` px outside its outline, along one grid axis.
  // From a back side ('-u', '+v') the object hides the floor behind it, but only as far as its side edge or its top edge.
  function cut(name, opts, side, gap) {
    var z = T.size(name, opts), onU = side.charAt(1) === 'u', along = onU ? z.u : z.v, other = onU ? z.v : z.u;
    var back = side === '-u' || side === '+v';
    return (along + (back ? Math.min(other, z.h / 14) : 0)) * STEP + gap;
  }
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10;
  var s1 = O.trim(a, shelf, body, cut('lockers', wall, '-v', 14)), s2 = O.trim(b, desk, body, cut('counter', top, '+v', 12));
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front.
  kids.push(T.lockers(shelf[0], shelf[1], wall));
  kids.push(T.person(a[0], a[1], 'person', k, { m: 'peach' }), T.person(b[0], b[1], 'person', k, { face: 'left', m: 'sky' }));
  kids.push(T.counter(desk[0], desk[1], top));
  // Tags: each tag is at its object. The accent is the tag of the counter, where the exception comes.
  // The tags of the two people are a mirror pair: the outer edges are at the same distance from the centre line.
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, a[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  var zb = T.size('lockers', wall), z = T.size('counter', top), up = 80 * k + 14, above = zb.h + 7 * (zb.u + zb.v) + 17, low = 7 * (z.u + z.v) + 20;
  if (phone) {
    pair(a[1] - up, 'Back room', 'The clerk');
    kids.push(O.tag(shelf[0], shelf[1] - above, 'Box of Any'), O.tag(desk[0], desk[1] + low, 'Counter: the cast fails', { tone: 'accent' }));
  } else {
    pair(a[1] - up, 'Back room: restock() writes 12', 'Clerk: signFor() reads a name');
    kids.push(O.tag(shelf[0], shelf[1] - above, 'Box on the shelf: a value of type Any'), O.tag(desk[0], desk[1] + low, 'Counter: the cast to String throws here', { tone: 'accent' }));
  }
  // Step marks in the order of the events. A mark is nearer to the start of its link, so that the arrowhead has room.
  var words = ['puts 12 in the box', 'opens the box'];
  [[s1, 1], [s2, 2]].forEach(function (mk, i) {
    var p = O.mid(mk[0], 0.42);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + 15, p[1] + 19, words[i], { anchor: 'start' }));
  });
  var story = 'The storeroom of a fruit shop. A box on the shelf holds a value of type Any. ' +
    '1: the back room puts the number 12 in the box, where the name of an apple goes. Nothing checks it. ' +
    '2: the clerk opens the box at the counter to read the name. The cast to String throws a ClassCastException at the counter, and not in the back room.';
  var legend = ['The back room puts 12 in the box, with no check', 'The clerk opens the box at the counter: the cast throws'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
