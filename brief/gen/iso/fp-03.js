// The isometric scene of fp-03. site/isofig.cjs runs this file and writes fp-03.json.

// Part 1: you give a card to a friend, and the friend calls the recipe site. From the lines of Retry.
// The card is the work (the lambda `block`), the friend is `retry`, and the phone is the call to the site.
// There is no link between you and the phone: you give the work, and you do not do it.
// The kit has no recipe card: the nearest object is the ticket, one slip on a stand.
// Layout: a rhombus. The tall phone is at the back on the centre line, the low card is at the front on the centre line,
// and the two people are a mirror pair.
figures.friend = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 262; ox = 170; oy = 152; d = 8; k = 0.8; s = 0.85; } else { W = 700; H = 328; ox = 350; oy = 198; d = 11; k = 1; s = 1.15; }
  var h = d / 2;
  var tel = O.node(ox, oy, -h, h), card = O.node(ox, oy, h, -h), you = O.node(ox, oy, -h, -h), friend = O.node(ox, oy, h, h);
  var big = { s: s }, small = { s: phone ? 0.7 : 1, accent: true };
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10, z = T.size('phone', big), slip = 13 * small.s + 10;
  var s1 = O.trim(you, card, body, slip), s2 = O.trim(card, friend, slip, body), s3 = O.trim(friend, tel, body, z.u * STEP + 12);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true), O.link(s3, 'call', true));
  // Objects, back to front.
  kids.push(T.phone(tel[0], tel[1], big));
  kids.push(T.person(you[0], you[1], 'person', k, { m: 'sky' }), T.person(friend[0], friend[1], 'person', k, { face: 'left', hat: 'cook', m: 'mint' }));
  kids.push(T.ticket(card[0], card[1], small));
  // The tags of the two people are a mirror pair: the outer edges are at the same distance from the centre line.
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, you[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  var zt = T.size('ticket', small), up = 80 * k + 30, above = z.h + 7 * (z.u + z.v) + 17, low = 7 * (zt.u + zt.v) + 20;
  if (phone) {
    pair(you[1] - up, 'You', 'retry');
    kids.push(O.tag(tel[0], tel[1] - above, 'The recipe site'), O.tag(card[0], card[1] + low, 'The card: the work', { tone: 'accent' }));
  } else {
    pair(you[1] - up, 'You: the caller', 'Friend: retry');
    kids.push(O.tag(tel[0], tel[1] - above, 'The recipe site'), O.tag(card[0], card[1] + low, 'The card: the work, a lambda', { tone: 'accent' }));
  }
  [[s1, 1], [s2, 2], [s3, 3]].forEach(function (mk) { var p = O.mid(mk[0], 0.42); kids.push(O.step(p[0], p[1], mk[1], true)); });
  if (!phone) kids.push(O.note(ox, oy + 14, 'up to 3 calls, until it answers', { anchor: 'middle' }));
  var story = 'You give a card to a friend. The card has the work: call the recipe site. You do not call the site yourself. ' +
    '1: you write the card. 2: the friend takes the card. 3: the friend calls the site, up to three times, until it answers.';
  var legend = ['You write the work on a card', 'The friend takes the card', 'The friend calls the site, up to 3 times'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
