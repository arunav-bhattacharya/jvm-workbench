// The isometric scene of flow-04. site/isofig.cjs runs this file and writes flow-04.json.

// Part 2: a full buffer with the policy DROP_OLDEST does not make the producer wait. From the row
// buffer(10, DROP_OLDEST) of DropPolicies: 200 values, and the collector got 1 and 191 to 200.
// The picture of the lesson ("Picture it"): the cook puts each dumpling on a belt with 10 places, and the diner
// takes them at the table. The diner is on the phone. With this policy, the oldest dumpling on a full belt goes in the bin.
// Layout: a triangle. The belt is at the back on the centre line. The cook (left) and the diner (right) are a
// mirror pair: node (u, v) mirrors node (-v, -u). The bin is on the centre line, in front of the belt.
figures.belt = function (phone) {
  var kids = [], T = O.things, W, H, ox, oy, h, k, s, d;
  if (phone) { W = 340; H = 236; ox = 170; oy = 150; h = 4.8; k = 0.72; s = 0.55; d = 1.5; } else { W = 700; H = 286; ox = 350; oy = 204; h = 8.5; k = 1; s = 0.9; d = 1.3; }
  var cook = O.node(ox, oy, -h, -h), belt = O.node(ox, oy, -h, h), diner = O.node(ox, oy, h, h), bin = O.node(ox, oy, d, -d);
  var line = { s: s, len: 6, n: 5, m: 'butter' }, stove = { s: s, flip: true }, table = { s: s, round: true }, plate = { s: s * 0.55 }, can = { s: s };
  kids.push(O.floor(W, H, ox, oy));
  // An arrow stops 8 px before an object. The belt is low, so it hides little floor behind it.
  var z = T.size('belt', line), side = Math.round(z.v * 15.65 + 12), end = Math.round(z.u * 15.65 + 10);
  var s1 = O.trim(cook, belt, T.trim('stove', '+v', stove), side), s2 = O.trim(belt, diner, end, T.trim('table', '-u', table));
  var drop = O.trim(belt, bin, Math.round((z.u + z.v) * 7 + 10), Math.round(30 * s + 15 * s + 9));
  var NOW = 0;   // the claim of the figure is about the bin: the accent is on its tag
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true), O.link(drop, 'call'));
  // Objects, back to front. A person stands one step behind an object.
  var back = 15.4 * s;
  kids.push(T.belt(belt[0], belt[1], line));
  kids.push(T.person(cook[0], cook[1] - back, 'person', k, { hat: 'cook', m: 'mint' }), T.stove(cook[0], cook[1], stove));
  kids.push(T.person(diner[0], diner[1] - back, 'customer', k, { face: 'left' }), T.table(diner[0], diner[1], table), T.dish(diner[0], diner[1] - 24 * s, plate));
  kids.push(T.bin(bin[0], bin[1], can));
  // Tags: the belt is the upper object, with its tag above it. The cook, the diner and the bin have their tags below.
  var top = belt[1] - z.h - z.u * 7 - 22, low = 7 * s * 2.6 + 22, under = 15 * s + 20;
  if (phone) {
    kids.push(O.tag(belt[0], top, 'Belt of 10: buffer(10, DROP_OLDEST)'));
    kids.push(O.tag(8, cook[1] + low, 'Cook: 200', { anchor: 'start' }), O.tag(W - 8, diner[1] + low, 'Diner: 11', { anchor: 'end' }));
    kids.push(O.tag(bin[0], bin[1] + under, 'Bin: 189 values', { tone: 'accent' }));
  } else {
    kids.push(O.tag(belt[0], top, 'Belt with 10 places: buffer(10, DROP_OLDEST)'));
    kids.push(O.tag(8, cook[1] + low, 'Cook: emits 200 values', { anchor: 'start' }), O.tag(W - 8, diner[1] + low, 'Diner: gets 11 values', { anchor: 'end' }));
    kids.push(O.tag(bin[0], bin[1] + under, 'Bin: the 189 oldest values', { tone: 'accent' }));
  }
  // Step marks in the order of the events. In the wide drawing each mark has its words beside it, on the open side of the link.
  var words = ['send: no wait', '1, then 191 to 200'];
  [[s1, 1, -16, -22, 'end'], [s2, 2, 16, -22, 'start']].forEach(function (mk) {
    var p = O.mid(mk[0], 0.46);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + mk[2], p[1] + mk[3], words[mk[1] - 1], { anchor: mk[4] }));
  });
  var story = 'A kitchen with a belt between the cook and the diner. The belt has 10 places: it is buffer(10, DROP_OLDEST). The diner is on the phone and holds value 1. ' +
    '1: the cook sends 200 values to the belt, and does not wait when the belt is full. ' +
    'For each new value on a full belt, the oldest value on the belt goes in the bin: 189 values in all. ' +
    '2: after the call, the diner gets the 10 values that are on the belt, 191 to 200. The diner got 11 of the 200 values.';
  var legend = ['The cook sends 200 values, and does not wait', 'The diner gets value 1, and then 191 to 200'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
