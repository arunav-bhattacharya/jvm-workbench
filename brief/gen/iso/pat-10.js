// The isometric scene of pat-10. site/isofig.cjs runs this file and writes pat-10.json.

// Part 7: the dispatcher between four parts of the shop. From DispatcherDemo.
// The bike rider has a parcel of 30 kg. He calls the dispatcher, and the dispatcher calls the van. The bike does not know the van.
// Layout: an X. The dispatcher is in the center. The four arms run along the two axes of the floor: the stock room and the
// counter are a pair at the back, and the bike rider and the van are a pair at the front.
figures.dispatcher = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, a, s, k;
  if (phone) { W = 340; H = 290; ox = 170; oy = 164; a = 8.2; s = 0.72; k = 0.72; } else { W = 700; H = 362; ox = 350; oy = 214; a = 11.6; s = 1; k = 0.92; }
  var hub = O.node(ox, oy, 0, 0), stock = O.node(ox, oy, -a, 0), shop = O.node(ox, oy, 0, a), bike = O.node(ox, oy, 0, -a), van = O.node(ox, oy, a, 0);
  var desk = { s: s, len: 2.2, dep: 2.2 }, ca = { s: s * 0.95 }, rg = { s: s * 1.05, flip: true }, cr = { s: s * 0.95, van: true, flip: true }, pa = { s: s * 0.75 };
  var zd = T.size('table', desk), zc = T.size('cabinet', ca), zr = T.size('register', rg), zv = T.size('car', cr), zp = T.size('parcel', pa);
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 12, back = zd.h / 14 * STEP * 0.5;   // the desk hides a part of the floor behind it
  var s1 = O.trim(bike, hub, body, zd.v * STEP + 12);
  var s2 = O.trim(hub, van, zd.u * STEP + 12, zv.u * STEP + zv.h / 14 * STEP * 0.62 + 10);
  var r1 = O.trim(stock, hub, zc.u * STEP + 10, zd.u * STEP + back + 10), r2 = O.trim(shop, hub, zr.v * STEP + 10, zd.v * STEP + back + 10);
  kids.push(O.link(r1, 'ref', true), O.link(r2, 'ref', true), O.link(s1, 'call', true), O.link(s2, 'call', true));
  kids.push(T.cabinet(stock[0], stock[1], ca), T.register(shop[0], shop[1], rg));
  kids.push(T.person(hub[0], hub[1] - 17 * s, 'person', k, { m: 'butter' }), T.table(hub[0], hub[1], desk), T.phone(hub[0], hub[1] - zd.h, { s: s * 0.9 }));
  kids.push(T.person(bike[0], bike[1], 'person', k, { m: 'mint' }), T.parcel(bike[0] - 30 * s, bike[1] + 6 * s, pa), T.car(van[0], van[1], cr));
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, stock[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  pair(stock[1] - zc.h - 7 * (zc.u + zc.v) - 18, 'Stock room', 'Counter');
  pair(van[1] + 7 * (zv.u + zv.v) + 20, phone ? 'Bike rider' : 'Bike rider: 30 kg', phone ? 'Blue van' : 'Van: comes for it');
  kids.push(O.tag(hub[0], hub[1] - 64 * k - 17 * s - 22, phone ? 'Dispatcher' : 'Dispatcher: has the rules', { tone: 'accent' }));
  [[s1, 1], [s2, 2]].forEach(function (m) { var p = O.mid(m[0], 0.46); kids.push(O.step(p[0], p[1], m[1], true)); });
  if (!phone) [[s1, 10, 26, 'too heavy', 'start'], [s2, -10, 26, 'too heavy', 'end']].forEach(function (m) {
    var p = O.mid(m[0], 0.46);
    kids.push(O.note(p[0] + m[1], p[1] + m[2], m[3], { anchor: m[4] }));
  });
  var story = 'A dispatcher sits at a desk with a telephone, in the center of the shop. Around the desk are the stock room, the counter, a bike rider and a van. ' +
    '1: the bike rider has a parcel of 30 kilograms, and he tells the dispatcher that it is too heavy. 2: the dispatcher tells the van. ' +
    'The bike rider does not know the van. Each of the four parts knows only the dispatcher.';
  var legend = ['The bike rider says: too heavy', 'The dispatcher tells the van, and the bike rider does not know that'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
