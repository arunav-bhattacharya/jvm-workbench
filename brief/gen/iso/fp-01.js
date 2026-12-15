// The isometric scene of fp-01. site/isofig.cjs runs this file and writes fp-01.json.

// Part 2: two cooks and one recipe card. From the picture of the lesson, and from the lines of HiddenInputs.
// Cook A reads only the card. Cook B reads the same card and also the clock on the wall: an input that is not on the card.
// The kit has no recipe card: the nearest object is the ticket, one slip on a stand.
// Layout: a rhombus. The clock is at the back on the centre line, the low card is at the front on the centre line,
// and the two cooks are a mirror pair at the left and the right. Each link comes to its object from the open floor.
figures.cooks = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 252; ox = 170; oy = 146; d = 8; k = 0.8; s = 0.75; } else { W = 700; H = 318; ox = 350; oy = 190; d = 11; k = 1; s = 1; }
  var h = d / 2;
  var wall = O.node(ox, oy, -h, h), card = O.node(ox, oy, h, -h), a = O.node(ox, oy, -h, -h), b = O.node(ox, oy, h, h);
  var small = { s: s }, face = { s: s };
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10;
  // The card of the ticket is 11 px to the side of its stand, and the clock is a disc of 12 px on a pole.
  var s1 = O.trim(a, card, body, 13 * s + 10), s2 = O.trim(b, card, body, 13 * s + 10), s3 = O.trim(b, wall, body, 13 * s + 10);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true), O.link(s3, 'call', true));
  // Objects, back to front.
  kids.push(T.clock(wall[0], wall[1], face));
  kids.push(T.person(a[0], a[1], 'person', k, { hat: 'cook', m: 'mint' }), T.person(b[0], b[1], 'person', k, { face: 'left', hat: 'cook', m: 'sky' }));
  kids.push(T.ticket(card[0], card[1], small));
  // Tags: each tag is at its object. The accent is the tag of the clock.
  // The tags of the two cooks are a mirror pair: the outer edges are at the same distance from the centre line.
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, a[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  var z = T.size('ticket', small), zc = T.size('clock', face), up = 80 * k + 30, above = zc.h + 7 * (zc.u + zc.v) + 17, low = 7 * (z.u + z.v) + 20;
  if (phone) {
    pair(a[1] - up, 'Cook A: pure', 'Cook B: impure');
    kids.push(O.tag(wall[0], wall[1] - above, 'Clock: a hidden input', { tone: 'accent' }), O.tag(card[0], card[1] + low, 'Card: the arguments'));
  } else {
    pair(a[1] - up, 'Cook A: a pure function', 'Cook B: an impure function');
    kids.push(O.tag(wall[0], wall[1] - above, 'Clock: a hidden input, LocalDate.now()', { tone: 'accent' }), O.tag(card[0], card[1] + low, 'Recipe card: the arguments'));
  }
  // Step marks. A mark is nearer to the start of its link, so that the arrowhead has room.
  var words = ['reads the card', 'reads the card', 'reads the clock too'];
  [[s1, 1], [s2, 2], [s3, 3]].forEach(function (mk, i) {
    var p = O.mid(mk[0], 0.42);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (phone) return;
    if (i === 0) kids.push(O.note(p[0] - 15, p[1] + 19, words[i], { anchor: 'end' }));
    if (i === 1) kids.push(O.note(p[0] + 15, p[1] + 19, words[i], { anchor: 'start' }));
    if (i === 2) kids.push(O.note(p[0] - 15, p[1] + 19, words[i], { anchor: 'end' }));
  });
  var story = 'Two cooks and one recipe card for pancakes. ' +
    '1: cook A reads only the card, so the same card gives the same pancakes. Cook A is a pure function, and the card has the arguments. ' +
    '2: cook B reads the same card. 3: cook B also reads the clock on the wall, and makes half a batch because it is late. ' +
    'The clock is a hidden input: it is not on the card, and it changes the result. Cook B is an impure function.';
  var legend = ['Cook A reads only the card', 'Cook B reads the same card', 'Cook B also reads the clock, and makes half a batch'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
