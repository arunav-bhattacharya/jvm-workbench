// The isometric scene of pat-08. site/isofig.cjs runs this file and writes pat-08.json.

// Part 1: the bell between the order desk and the listeners. From EventBusDemo.
// The clerk at the order desk rings one bell and does not know who hears it. Three parts of the shop hear it, and the
// sales chart is broken. The bell still goes to the email.
// Layout: an X. The bell is in the center. The four arms run along the two axes of the floor: the order desk and the sales
// chart are a pair at the back, and the stock view and the email are a pair at the front.
figures.bell = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, a, s, k;
  if (phone) { W = 340; H = 284; ox = 170; oy = 160; a = 8.2; s = 0.72; k = 0.72; } else { W = 700; H = 352; ox = 350; oy = 205; a = 11.6; s = 1; k = 0.92; }
  var bell = O.node(ox, oy, 0, 0), desk = O.node(ox, oy, -a, 0), chart = O.node(ox, oy, 0, a), stock = O.node(ox, oy, 0, -a), mail = O.node(ox, oy, a, 0);
  var co = { s: s, len: 2.4, dep: 1.4 }, zo = { s: s * 1.1 }, sg = { s: s, tone: 'bad' }, ca = { s: s * 0.85 }, tr = { s: s * 1.05, flip: true };
  var zb = T.size('bell', zo), zd = T.size('counter', co), zg = T.size('sign', sg), zc = T.size('cabinet', ca), zt = T.size('tray', tr);
  kids.push(O.floor(W, H, ox, oy));
  var back = zb.h / 14 * STEP * 0.5;   // the bell hides the floor behind it
  var s1 = O.trim(desk, bell, zd.u * STEP + 12, zb.u * STEP + back + 10);
  var s2 = O.trim(bell, stock, zb.v * STEP + 10, zc.v * STEP + zc.h / 14 * STEP * 0.62 + 10);
  var s3 = O.trim(bell, chart, zb.v * STEP + back + 10, zg.v * STEP + 12);
  var s4 = O.trim(bell, mail, zb.u * STEP + 10, zt.u * STEP + zt.h / 14 * STEP * 0.62 + 10);
  [s1, s2, s3, s4].forEach(function (q) { kids.push(O.link(q, 'call', true)); });
  kids.push(T.person(desk[0], desk[1] - 19 * s, 'person', k, { m: 'sky' }), T.counter(desk[0], desk[1], co));
  kids.push(T.sign(chart[0], chart[1], sg), T.bell(bell[0], bell[1], { s: zo.s, ring: true }));
  kids.push(T.cabinet(stock[0], stock[1], ca), T.tray(mail[0], mail[1], tr));
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, desk[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  pair(desk[1] - 64 * k - 19 * s - 22, phone ? 'Order desk' : 'Order desk: rings one time', phone ? 'Sales chart: broken' : 'Sales chart: it is broken');
  pair(stock[1] + 7 * (zc.u + zc.v) + 20, phone ? 'Stock view' : 'Stock view: hears it', phone ? 'Email' : 'Email: still hears it');
  kids.push(O.tag(bell[0], bell[1] - (phone ? 62 : 84), phone ? 'Bell: the bus' : 'The bell: the event bus', { tone: 'accent' }));
  [[s1, 1], [s2, 2], [s3, 3], [s4, 4]].forEach(function (m) { var p = O.mid(m[0], 0.46); kids.push(O.step(p[0], p[1], m[1], true)); });
  if (!phone) [[s1, -13, 24, 'publish()', 'end'], [s2, -13, -12, 'the order', 'end'], [s3, 13, 24, 'exception', 'start'], [s4, 13, -12, 'the order', 'start']].forEach(function (m) {
    var p = O.mid(m[0], 0.46);
    kids.push(O.note(p[0] + m[1], p[1] + m[2], m[3], { anchor: m[4] }));
  });
  var story = 'A bell is in the center of a shop. 1: the clerk at the order desk rings the bell, because Ana ordered bread. 2: the stock view hears it. ' +
    '3: the sales chart hears it too, but it is broken. 4: the email still hears it. The clerk does not know who hears the bell. The bell is the event bus.';
  var legend = ['publish: Ana ordered rye bread', 'The stock view gets the order', 'The sales chart throws an exception, and the bus writes it down', 'The email still gets the order'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
