// The isometric scene of pat-11. site/isofig.cjs runs this file and writes pat-11.json.

// Part 1: the rail between the counter and the packers. From ProducerConsumerDemo.
// The clerk puts order slips on a rail, and a packer takes them. The two do not talk: they share only the rail. The rail has
// 16 places, so a fast clerk waits when it is full.
// Layout: a V. The rail is at the back on the centre line. The clerk and the packer are a mirror pair at the front.
figures.rail = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, a, s, k;
  if (phone) { W = 340; H = 256; ox = 170; oy = 118; a = 8.8; s = 0.8; k = 0.8; } else { W = 700; H = 318; ox = 350; oy = 144; a = 12; s = 1.1; k = 1; }
  var rail = O.node(ox, oy, 0, 0), clerk = O.node(ox, oy, 0, -a), packer = O.node(ox, oy, a, 0);
  var rl = { s: s, slots: 3, m: 'mint' };
  var zr = T.size('rail', rl);
  kids.push(O.floor(W, H, ox, oy));
  var s1 = O.trim(clerk, rail, 15 * k + 12, zr.v * STEP + 12), s2 = O.trim(rail, packer, zr.u * STEP + 12, 15 * k + 12);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  kids.push(T.rail(rail[0], rail[1], rl));
  kids.push(T.person(clerk[0], clerk[1], 'person', k, { m: 'sky' }), T.person(packer[0], packer[1], 'person', k, { m: 'mint' }));
  var y = clerk[1] + 34 * s;
  kids.push(O.tag(phone ? 8 : clerk[0], y, phone ? 'Counter' : 'Counter: waits if full', { anchor: phone ? 'start' : 'middle' }), O.tag(phone ? W - 8 : packer[0], y, phone ? '4 packers' : '4 packers: wait if empty', { anchor: phone ? 'end' : 'middle' }));
  kids.push(O.tag(rail[0], rail[1] - zr.h - 7 * (zr.u + zr.v) - 18, phone ? 'Rail: 16 slips' : 'Rail: room for 16 slips', { tone: 'accent' }));
  [[s1, 1], [s2, 2]].forEach(function (m) { var p = O.mid(m[0], 0.46); kids.push(O.step(p[0], p[1], m[1], true)); });
  var story = 'A rail for order slips is between the counter and a packer. 1: the clerk at the counter puts a slip on the rail, and waits if the rail is full. ' +
    '2: the packer takes a slip from the rail, and waits if the rail is empty. The clerk and the packer do not talk. They share only the rail.';
  var legend = ['put: the clerk waits if the rail is full', 'take: a packer waits if the rail is empty'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
