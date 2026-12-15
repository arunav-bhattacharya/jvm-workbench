// The isometric scene of mem-03. site/isofig.cjs runs this file and writes mem-03.json.

// Part 1: two roots, the objects that they lead to, and a ring with no root. From GcRootsDemo.
// The picture of the lesson: the cleaning crew of the warehouse starts at the desk and at the noticeboard, and follows
// each note to a box. Three boxes with notes to each other have no note from a desk or the board.
// Layout: the two roots are a mirror pair at the back, and each one leads to a box in front of it. The ring is in the
// front on the centre line. The accent is on the name of the ring.
figures.roots = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, a, r, d, s, bs;
  // a: steps from the middle to a root. d: length of the link from a root to its box. r: length of a side of the ring.
  if (phone) { W = 340; H = 262; ox = 170; oy = 122; a = 4.5; d = 6.05; r = 5.5; s = 0.72; bs = 0.6; }
  else { W = 700; H = 312; ox = 350; oy = 150; a = 9.5; d = 7.4; r = 8; s = 1.05; bs = 0.85; }
  var up = 2.6;                                          // how far the roots are behind the middle
  var desk = O.node(ox, oy, -a / 2 - up, -a / 2 + up), board = O.node(ox, oy, a / 2 - up, a / 2 + up);
  var b1 = O.node(ox, oy, -a / 2 - up, -a / 2 + up - d), b2 = O.node(ox, oy, a / 2 - up + d, a / 2 + up);
  var low = phone ? 3.1 : 3;                                         // how far the ring is in front of the middle
  var r1 = O.node(ox, oy, low - r / 2, -low - r / 2), r2 = O.node(ox, oy, low + r / 2, -low + r / 2), r3 = O.node(ox, oy, low + r / 2, -low - r / 2);
  kids.push(O.floor(W, H, ox, oy));
  var dk = { s: s, len: 3.2, m: 'sky', flip: true }, bd = { s: s, kind: 'slips', n: 3, m: 'butter' }, px = { s: bs };
  var half = bs * STEP + (phone ? 12 : 13), zd = T.size('counter', dk), zb = T.size('board', bd), zp = T.size('parcel', px);
  var l1 = O.trim(desk, b1, zd.v * STEP + 10, half + 6), l2 = O.trim(board, b2, zb.u * STEP + 10, half + 6);
  kids.push(O.link(l1, 'call', false), O.link(l2, 'call', false));
  // The ring: 1 to 3, 3 to 2, 2 to 1. A box hides the floor behind it, so the trim on a back side is larger.
  var tall = half + 6;
  kids.push(O.link(O.trim(r1, r3, half, tall), 'call', false), O.link(O.trim(r3, r2, tall, half), 'call', false));
  kids.push(O.link(O.trim(r2, r1, bs * 28 + 9, bs * 28 + 9), 'call', false));
  kids.push(T.counter(desk[0], desk[1], dk), T.board(board[0], board[1], bd));
  kids.push(T.parcel(b1[0], b1[1], px), T.parcel(b2[0], b2[1], px), T.parcel(r1[0], r1[1], px), T.parcel(r2[0], r2[1], px), T.parcel(r3[0], r3[1], px));
  function pair(y, l, rr, at) {
    var w = Math.max(+O.tag(0, 0, l).firstChild.getAttribute('width'), +O.tag(0, 0, rr).firstChild.getAttribute('width'));
    var x = Math.max(w / 2 + 8, at);
    kids.push(O.tag(x, y, l), O.tag(W - x, y, rr));
  }
  var above = zb.h + 7 * (zb.u + zb.v) + 17, under = 14 * bs + 20;
  pair(desk[1] - above, phone ? 'Desk: a local' : 'Desk: a local variable', phone ? 'Board: static' : 'Noticeboard: a static field', desk[0]);
  pair(b1[1] + under, 'Kept', 'Kept', b1[0]);
  kids.push(O.tag(ox, r3[1] + under, phone ? 'Ring: no root, so it goes' : 'Ring: no root leads here, so it goes', { tone: 'accent' }));
  var story = 'Two roots are at the back: a desk, which is a local variable, and a noticeboard, which is a static field. Each one has an arrow to a box, and the crew keeps these two boxes. ' +
    'In front, three boxes have arrows to each other in a ring. No arrow from a root goes to the ring, so the crew takes the three boxes away.';
  return { svg: O.svg(W, H, story, kids), legend: null };
};
