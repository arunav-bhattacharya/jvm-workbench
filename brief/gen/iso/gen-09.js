// The isometric scene of gen-09. site/isofig.cjs runs this file and writes gen-09.json.

// Part 5: the card index of the shop. From the output of ShelfKeyDemo.
// The picture of the lesson: a card goes into the drawer with the word of its note. The note of each shelf has one word,
// Shelf, so the two cards go to one drawer, and the second card replaces the first.
// Layout: a triangle with a mirror pair. The cabinet is at the back on the centre line, with one open drawer. The two
// cards are in front, at the left and the right. Each link reaches the cabinet at a front side.
figures.drawer = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, s;
  if (phone) { W = 340; H = 226; ox = 170; oy = 164; d = 8.6; s = 0.8; } else { W = 700; H = 290; ox = 350; oy = 222; d = 14; s = 1.1; }
  var h = d / 2;
  var cab = O.node(ox, oy, -h, h), left = O.node(ox, oy, -h, -h), right = O.node(ox, oy, h, h);
  var box = { s: s * 1.1, drawers: 3, open: 1 }, one = { s: s }, two = { s: s, flip: true };
  var z = T.size('cabinet', box), b = T.size('ticket', one);
  kids.push(O.floor(W, H, ox, oy));
  // A back side of a card hides the floor behind it, as far as its side edge or its top edge.
  var back = (b.v + Math.min(b.u, b.h / 14)) * STEP + 5, front = z.v * STEP + 12;
  var s1 = O.trim(left, cab, back, front), s2 = O.trim(right, cab, back, front);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  kids.push(T.cabinet(cab[0], cab[1], box), T.ticket(left[0], left[1], one), T.ticket(right[0], right[1], two));
  // Tags: the accent is the tag of the cabinet. The tag of a card is below the card.
  var below = 7 * (b.u + b.v) + 21, above = cab[1] - z.h - 7 * (z.u + z.v) - 18;
  function pair(y, l, r) {
    var w = Math.max(+O.tag(0, 0, l).firstChild.getAttribute('width'), +O.tag(0, 0, r).firstChild.getAttribute('width'));
    var x = Math.max(8 + w / 2, left[0]);
    kids.push(O.tag(x, y, l), O.tag(W - x, y, r));
  }
  if (phone) {
    pair(left[1] + below, 'Shelf<Apple>', 'Shelf<Lemon>');
    kids.push(O.tag(cab[0], above, 'Drawer "Shelf": 1 card', { tone: 'accent' }));
  } else {
    pair(left[1] + below, 'Card of the Shelf<Apple>', 'Card of the Shelf<Lemon>');
    kids.push(O.tag(cab[0], above, 'Drawer with the word "Shelf": space for 1 card', { tone: 'accent' }));
  }
  var words = ['goes in', 'replaces it'];
  [[s1, 1], [s2, 2]].forEach(function (mk, i) {
    var p = O.mid(mk[0], 0.42);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(i ? O.note(p[0] - 15, p[1] + 19, words[i], { anchor: 'end' }) : O.note(p[0] + 15, p[1] + 19, words[i], { anchor: 'start' }));
    if (phone) console.log('gen-09 drawer, phone link ' + mk[1] + ': ' + Math.round(Math.hypot(mk[0][1][0] - mk[0][0][0], mk[0][1][1] - mk[0][0][1]) - 20) + ' units outside the mark');
  });
  var story = 'The card index of the shop: a cabinet with one open drawer. The drawer has the word Shelf. ' +
    '1: the card of the Shelf of Apple goes into that drawer. 2: the card of the Shelf of Lemon has the same word, so it goes ' +
    'into the same drawer and replaces the first card. One card is left.';
  var legend = ['The apple card goes into the drawer', 'The lemon card replaces it'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
