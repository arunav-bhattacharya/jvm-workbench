// The isometric scene of gen-10. site/isofig.cjs runs this file and writes gen-10.json.

// Part 1: one gift-box form and two helpers. From the output and the wrong line of SelfTypeDemo.
// The picture of the lesson: a form on a board has a line for the ribbon. Each helper writes the weight and hands the form
// back. Helper 1 calls it "an order form". Helper 2 reads the name in the blank B, and calls it "a gift-box form".
// Layout: a triangle with a mirror pair. The board is at the back on the centre line. The helpers are in front, at the
// left and the right. Each link starts at a front side of the board.
figures.form = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 238; ox = 170; oy = 170; d = 9; k = 0.8; s = 0.85; } else { W = 700; H = 290; ox = 350; oy = 222; d = 14; k = 1; s = 1.15; }
  var h = d / 2;
  var form = O.node(ox, oy, -h, h), left = O.node(ox, oy, -h, -h), right = O.node(ox, oy, h, h);
  var board = { s: s, kind: 'lines', m: 'peach' }, z = T.size('board', board);
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 12;
  var s1 = O.trim(form, left, z.v * STEP + 12, body), s2 = O.trim(form, right, z.u * STEP + 10, body);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  kids.push(T.board(form[0], form[1], board));
  kids.push(T.person(left[0], left[1], 'person', k, { m: 'stone' }), T.person(right[0], right[1], 'person', k, { face: 'left', m: 'mint' }));
  // Tags: the accent is the tag of helper 2. The tag of a helper is below the helper.
  var below = 30, above = form[1] - z.h - 7 * (z.u + z.v) - 18;
  function pair(y, l, r) {
    var w = Math.max(+O.tag(0, 0, l).firstChild.getAttribute('width'), +O.tag(0, 0, r).firstChild.getAttribute('width'));
    var x = Math.max(8 + w / 2, left[0]);
    kids.push(O.tag(x, y, l), O.tag(W - x, y, r, { tone: 'accent' }));
  }
  if (phone) {
    pair(left[1] + below, '"order form"', '"gift-box form"');
    kids.push(O.tag(form[0], above, 'The gift-box form'));
  } else {
    pair(left[1] + below, 'Helper 1: "an order form"', 'Helper 2: "a gift-box form"');
    kids.push(O.tag(form[0], above, 'The gift-box form: weight, ribbon'));
  }
  var words = ['PlainBuilder', 'type B'];
  [[s1, 1], [s2, 2]].forEach(function (mk, i) {
    var len = Math.hypot(mk[0][1][0] - mk[0][0][0], mk[0][1][1] - mk[0][0][1]);
    var p = O.mid(mk[0], 1 - (phone ? 46 : 104) / len);   // the two marks have one height
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(i ? O.note(p[0] - 15, p[1] + 19, words[i], { anchor: 'end' }) : O.note(p[0] + 15, p[1] + 19, words[i], { anchor: 'start' }));
    if (phone) console.log('gen-10 form, phone link ' + mk[1] + ': ' + Math.round(Math.hypot(mk[0][1][0] - mk[0][0][0], mk[0][1][1] - mk[0][0][1]) - 20) + ' units outside the mark');
  });
  var story = 'A gift-box form is on a board, with a line for the weight and a line for the ribbon. Two helpers write the weight. ' +
    '1: the helper of the plain base class hands it back as an order form, with the type PlainBuilder. The ribbon line is out of reach. ' +
    '2: the helper of the base class with the type parameter B hands it back as a gift-box form, so the ribbon line stays in reach.';
  var legend = ['grams returns PlainBuilder: no ribbon', 'grams returns B: the ribbon is in reach'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
