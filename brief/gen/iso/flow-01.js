// The isometric scene of flow-01. site/isofig.cjs runs this file and writes flow-01.json.

// Part 5: an operator is a collector between the producer and the collector. From the first block of OperatorChain.
// The picture of the lesson ("Picture it"): the cook carries each plate from the stove, a helper adds the sauce and
// carries the plate on, and the diner eats at the table. No shelf is between them.
figures.chain = function (phone) {
  var kids = [], T = O.things, W, H, ox, oy, n, k, s;
  if (phone) { W = 340; H = 262; ox = 170; oy = 186; n = 8; k = 0.8; s = 0.6; } else { W = 700; H = 300; ox = 350; oy = 226; n = 13; k = 1; s = 1; }
  // The helper is on the centre line. Node (u, v) mirrors node (-v, -u): the cook mirrors the diner.
  var helper = O.node(ox, oy, 0, 0), cook = O.node(ox, oy, -n, 0), diner = O.node(ox, oy, 0, n);
  var stove = { s: s, flip: true }, desk = { s: s, len: 3, dep: 2.2, m: 'sky' }, table = { s: s, round: true }, plate = { s: s * 0.55 };
  kids.push(O.floor(W, H, ox, oy));
  // An arrow stops 8 px before an object. A back side of an object cuts more, because the object hides the floor behind it.
  var s1 = O.trim(cook, helper, T.trim('stove', '+u', stove), T.trim('counter', '-u', desk)), s2 = O.trim(helper, diner, T.trim('counter', '+v', desk), T.trim('table', '-v', table));
  var NOW = 2;   // the claim of the figure is about the call of the helper, which runs inside the call of the cook
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call'));
  // Objects, back to front. A person stands one step behind an object.
  var back = 15.4 * s;
  kids.push(T.person(cook[0], cook[1] - back, 'person', k, { hat: 'cook', m: 'mint' }), T.stove(cook[0], cook[1], stove));
  kids.push(T.person(diner[0], diner[1] - back, 'customer', k, { face: 'left' }), T.table(diner[0], diner[1], table), T.dish(diner[0], diner[1] - 24 * s, plate));
  kids.push(T.person(helper[0], helper[1] - back, 'person', k, { m: 'sky' }), T.counter(helper[0], helper[1], desk), T.dish(helper[0], helper[1] - 26 * s, plate));
  // Tags: the cook and the diner are the upper objects, with their tags above them. The helper has the tag below.
  var up = back + 77 * k + 18, low = 7 * s * 2.6 + 22;
  if (phone) {
    kids.push(O.tag(8, cook[1] - up, 'Cook: flow { }', { anchor: 'start' }), O.tag(W - 8, diner[1] - up, 'Diner: collect', { anchor: 'end' }));
    kids.push(O.tag(helper[0], helper[1] + low, 'Helper with sauce: map'));
  } else {
    kids.push(O.tag(cook[0], cook[1] - up, 'Cook at the stove: flow { }'), O.tag(diner[0], diner[1] - up, 'Diner at the table: collect'));
    kids.push(O.tag(helper[0], helper[1] + low, 'Helper with the sauce: map'));
  }
  // Step marks in the order of the calls. In the wide drawing each mark has its words beside it, on the open side of the link.
  var words = ['emit(1): upstream of map', 'emit(100): downstream of map'];
  [[s1, 1, -15, 19, 'end'], [s2, 2, 15, 19, 'start']].forEach(function (mk) {
    var p = O.mid(mk[0], 0.5), on = mk[1] === NOW;
    kids.push(O.step(p[0], p[1], mk[1], !on));
    if (!phone) kids.push(O.note(p[0] + mk[2], p[1] + mk[3], words[mk[1] - 1], { anchor: mk[4], strong: on }));
  });
  var story = 'A kitchen with no shelf. The cook at the stove is the block of flow. The helper with the sauce is the operator map. The diner at the table is the collector. ' +
    '1: the cook calls emit(1), and that call goes to the helper. This side of map is the upstream. ' +
    '2: inside that call, the helper calls emit(100), and that call goes to the diner. This side of map is the downstream. The call of the cook returns after the diner is done.';
  var legend = ['The cook calls emit(1): the upstream of map', 'Inside that call, map calls emit(100): the downstream'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: i + 1 === NOW }; }) : null };
};
