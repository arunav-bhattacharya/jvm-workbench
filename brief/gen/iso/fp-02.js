// The isometric scene of fp-02. site/isofig.cjs runs this file and writes fp-02.json.

// Part 4: two cooks share one recipe card, and the note of the card is on one board. From the lines of CapturedRace.
// The card is the closure, and the note is the captured `var`. The note is not on the card: it is on a board on the wall
// (the Ref box on the heap), and each cook who has the card reads and writes that one note.
// The kit has no recipe card: the nearest object is the ticket, one slip on a stand.
// Layout: a rhombus. The tall board is at the back on the centre line, the low card is at the front on the centre line,
// and the two cooks are a mirror pair. Each link comes to its object from the open floor.
figures.note = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 262; ox = 170; oy = 152; d = 8; k = 0.8; s = 0.7; } else { W = 700; H = 328; ox = 350; oy = 198; d = 11; k = 1; s = 1; }
  var h = d / 2;
  var wall = O.node(ox, oy, -h, h), card = O.node(ox, oy, h, -h), a = O.node(ox, oy, -h, -h), b = O.node(ox, oy, h, h);
  var board = { s: s, kind: 'lines' }, small = { s: s };
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10, z = T.size('board', board), slip = 13 * s + 10;
  // The two front sides of the board: its long side for cook A, and its short side for cook B.
  var s1 = O.trim(a, wall, body, z.v * STEP + 14), s2 = O.trim(b, wall, body, z.u * STEP + 12);
  kids.push(O.link(O.trim(card, a, slip, body), 'ref', false), O.link(O.trim(card, b, slip, body), 'ref', false));
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front.
  kids.push(T.board(wall[0], wall[1], board));
  kids.push(T.person(a[0], a[1], 'person', k, { hat: 'cook', m: 'mint' }), T.person(b[0], b[1], 'person', k, { face: 'left', hat: 'cook', m: 'mint' }));
  kids.push(T.ticket(card[0], card[1], small));
  // The tags of the two cooks are a mirror pair: the outer edges are at the same distance from the centre line.
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, a[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  var zt = T.size('ticket', small), up = 80 * k + 30, above = z.h + 7 * (z.u + z.v) + 17, low = 7 * (zt.u + zt.v) + 20;
  if (phone) {
    pair(a[1] - up, 'Thread A', 'Thread B');
    kids.push(O.tag(wall[0], wall[1] - above, 'One note: the Ref box', { tone: 'accent' }), O.tag(card[0], card[1] + low, 'Card: the closure'));
  } else {
    pair(a[1] - up, 'Cook A: thread A', 'Cook B: thread B');
    kids.push(O.tag(wall[0], wall[1] - above, 'One note on one board: the Ref box', { tone: 'accent' }), O.tag(card[0], card[1] + low, 'One recipe card: the closure'));
  }
  [[s1, 1], [s2, 2]].forEach(function (mk) { var p = O.mid(mk[0], 0.42); kids.push(O.step(p[0], p[1], mk[1], true)); });
  // One note for the two links, on the open floor between the cooks.
  if (!phone) kids.push(O.note(ox, oy + 14, 'each reads 41, each writes 42', { anchor: 'middle' }));
  var story = 'Two cooks share one recipe card. The card is the closure, and the two cooks are two threads. ' +
    'The note of the card is not on the card. It is on one board on the wall: the Ref box on the heap. ' +
    '1: cook A reads 41 on the note, and writes 42. 2: cook B also read 41, and also writes 42. Two additions, and the note grew by one.';
  var legend = ['Thread A reads 41, and writes 42', 'Thread B also read 41, and writes 42'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
