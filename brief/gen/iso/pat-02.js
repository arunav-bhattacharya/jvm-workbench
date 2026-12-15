// The isometric scene of pat-02. site/isofig.cjs runs this file and writes pat-02.json.

// Part 2: a customer asks at the counter of a bakery, and the baker picks the loaf. From the lines of MessengerFactory.
// The customer is OrderNotices, the baker is the function that it got, and the loaf is the messenger.
// Layout: the baker behind the counter is at the back on the centre line. The customer and the table with the loaf are
// at the two sides. Each link is on the open floor in front of the counter.
figures.bakery = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 250; ox = 170; oy = 186; d = 9; k = 0.8; s = 0.7; } else { W = 700; H = 306; ox = 350; oy = 232; d = 12; k = 1; s = 1; }
  var h = d / 2;
  var counter = O.node(ox, oy, -h, h), buyer = O.node(ox, oy, -h, -h), place = O.node(ox, oy, h, h);
  var co = { s: s, len: 3, dep: 1.6 }, tb = { s: s, len: 2.8, dep: 2, h: 15 };
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10, zc = T.size('counter', co), zt = T.size('table', tb);
  // The table is tall, so it hides the floor behind its back side '-u', as far as its side edge.
  var s1 = O.trim(buyer, counter, body, zc.v * STEP + 12), s2 = O.trim(counter, place, zc.u * STEP + 12, (zt.u + Math.min(zt.v, zt.h / 14)) * STEP + 10);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front. The baker is one step behind the counter.
  var back = 20 * s;
  kids.push(T.person(counter[0], counter[1] - back, 'person', k, { hat: 'cook', m: 'mint' }), T.counter(counter[0], counter[1], co));
  kids.push(T.person(buyer[0], buyer[1], 'customer', k, { m: 'sky' }));
  kids.push(T.table(place[0], place[1], tb), T.loaf(place[0], place[1] - zt.h, { s: s * 0.95 }));
  var up = back + 80 * k + 30, low = Math.max(7 * (zt.u + zt.v) + 22, 22 * k + 14);
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, buyer[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  kids.push(O.tag(counter[0], counter[1] - up, phone ? 'The baker: the function' : 'The baker: the function that picks the class', { tone: 'accent' }));
  if (phone) pair(buyer[1] + low, 'Your code', 'A messenger'); else pair(buyer[1] + low, 'Customer: OrderNotices', 'The loaf: a messenger');
  var words = ['asks for a loaf', 'gives one loaf'];
  [[s1, 1], [s2, 2]].forEach(function (mk) {
    var p = O.mid(mk[0], 0.42), left = mk[1] === 1;
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + (left ? 14 : -17), p[1] + (left ? 26 : 8), words[mk[1] - 1], { anchor: left ? 'start' : 'end' }));
  });
  var story = 'A customer stands at the counter of a bakery, and a baker is behind the counter. ' +
    '1: the customer asks for a loaf, and names no recipe and no oven. 2: the baker picks one loaf and gives it. ' +
    'The customer is the class OrderNotices, the baker is the function that it got, and the loaf is the messenger.';
  var legend = ['Your code asks for a messenger', 'The function gives one, and picks its class'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
