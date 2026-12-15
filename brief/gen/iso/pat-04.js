// The isometric scene of pat-04. site/isofig.cjs runs this file and writes pat-04.json.

// Part 3: the reception of a hotel. From FrontDeskDemo: one call of the customer, and three steps of the desk.
// The guest asks one time. The desk takes a lunch box from the kitchen (the stock), books a taxi (the van), and makes a
// phone call (the message to the customer).
// Layout: the desk with its clerk is in the center, and each other object is on one axis of the floor. The guest is at the
// front left, the kitchen at the back left, the taxi at the back right, and the telephone at the front right.
figures.reception = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, a, k, s;
  if (phone) { W = 340; H = 288; ox = 170; oy = 156; a = 8.2; k = 0.8; s = 0.7; } else { W = 700; H = 346; ox = 350; oy = 190; a = 11.4; k = 1; s = 1; }
  var desk = O.node(ox, oy, 0, 0), guest = O.node(ox, oy, 0, -a), kitchen = O.node(ox, oy, -a, 0), taxi = O.node(ox, oy, 0, a), tel = O.node(ox, oy, a, 0);
  var co = { s: s, len: 3, dep: 1.6 }, sm = { s: s };
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10, zc = T.size('counter', co), zk = T.size('stove', sm), zt = T.size('car', sm), zp = T.size('phone', sm);
  // Two links leave the desk at its back sides, where it hides the floor. The clerk stands there too.
  var s0 = O.trim(guest, desk, body, zc.v * STEP + 12);
  var s1 = O.trim(desk, kitchen, (zc.u + zc.h / 14) * STEP * 0.8 + 12, zk.u * STEP + 12);
  var s2 = O.trim(desk, taxi, (zc.v + zc.h / 14) * STEP + 12, zt.v * STEP + 14);
  var s3 = O.trim(desk, tel, zc.u * STEP + 12, (zp.u + zp.h / 14) * STEP + 8);
  [s0, s1, s2, s3].forEach(function (q) { kids.push(O.link(q, 'call', true)); });
  // Objects, back to front. The clerk is one step behind the counter.
  kids.push(T.stove(kitchen[0], kitchen[1], sm), T.car(taxi[0], taxi[1], sm));
  kids.push(T.person(desk[0], desk[1] - 20 * s, 'person', k, { m: 'mint' }), T.counter(desk[0], desk[1], co));
  kids.push(T.person(guest[0], guest[1], 'customer', k, { m: 'sky' }), T.phone(tel[0], tel[1], sm));
  function pair(y, l, r, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, l[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  var top = zk.h + 7 * (zk.u + zk.v) + 20, low = Math.max(22 * k + 14, 7 * (zp.u + zp.v) + 20);
  if (phone) { pair(kitchen[1] - top, kitchen, taxi, 'Kitchen', 'Taxi'); pair(guest[1] + low, guest, tel, 'Guest', 'Phone'); }
  else { pair(kitchen[1] - top, kitchen, taxi, 'Kitchen: the stock', 'Taxi: the vans'); pair(guest[1] + low, guest, tel, 'Guest: your code', 'Phone: the message'); }
  kids.push(O.tag(desk[0], desk[1] - 20 * s - 80 * k - (phone ? 22 : 16), phone ? 'Desk: facade' : 'The desk: the facade', { tone: 'accent' }));
  var words = ['a lunch box', 'a taxi', 'a call'];
  [[s1, 1], [s2, 2], [s3, 3]].forEach(function (mk) {
    var p = O.mid(mk[0], 0.44);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + (mk[1] === 1 ? -14 : 14), p[1] + (mk[1] === 3 ? -12 : 24), words[mk[1] - 1], { anchor: mk[1] === 1 ? 'end' : 'start' }));
  });
  if (!phone) { var q = O.mid(s0, 0.5); kids.push(O.note(q[0] + 12, q[1] + 24, 'one request', { anchor: 'start' })); }
  var story = 'A guest stands in front of the reception desk of a hotel and makes one request. The clerk behind the desk does three steps. ' +
    '1: the clerk takes a lunch box from the kitchen. 2: the clerk books a taxi. 3: the clerk makes a phone call to the guest. ' +
    'The guest is your code, the desk is the facade, the kitchen is the stock, the taxi is the van, and the phone is the message.';
  var legend = ['A lunch box: reserve the stock', 'A taxi: book a van', 'A call: tell the customer'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
