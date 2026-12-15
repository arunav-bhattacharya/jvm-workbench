// The isometric scene of flow-02. site/isofig.cjs runs this file and writes flow-02.json.

// Part 2: flow { } puts a checker, SafeCollector, between the block and the collector. From the first block of
// TransparencyTrap: the salad came back, and the next emit, with the roast, did not reach the diner.
// The picture of the lesson ("Picture it"): an inspector stands in the kitchen door, and each plate goes past the
// inspector on its way from the cook to the table.
// Layout: a triangle. The door with the inspector is at the back on the centre line. The cook with the stove (left)
// and the diner with the table (right) are a mirror pair: node (u, v) mirrors node (-v, -u).
figures.door = function (phone) {
  var kids = [], T = O.things, W, H, ox, oy, h, k, s;
  if (phone) { W = 340; H = 244; ox = 170; oy = 188; h = 4.6; k = 0.8; s = 0.6; } else { W = 700; H = 336; ox = 350; oy = 270; h = 8.5; k = 1; s = 1; }
  var guard = O.node(ox, oy, -h, h), cook = O.node(ox, oy, -h, -h), diner = O.node(ox, oy, h, h);
  var b = 3.2 * (phone ? 0.8 : 1), door = O.node(ox, oy, -h - b, h + b);     // the door is behind the inspector, on the centre line
  var stove = { s: s }, table = { s: s, round: true }, plate = { s: s * 0.55 }, wall = { s: s, sign: 'bad' };
  kids.push(O.floor(W, H, ox, oy));
  // An arrow stops 8 px before an object. The sides that look at the door are back sides: an object hides the floor behind it.
  var body = 15 * k + 9;
  var s1 = O.trim(cook, guard, T.trim('stove', '+v', stove), body), s2 = O.trim(guard, diner, body, T.trim('table', '-u', table));
  var NOW = 2;   // the claim of the figure: the emit with the roast stops at the inspector
  kids.push(O.link(s2, 'call', true), O.link(s1, 'call'));
  // Objects, back to front. The cook and the diner stand one step behind their objects.
  var back = 15.4 * s;
  kids.push(T.door(door[0], door[1], wall), T.person(guard[0], guard[1], 'teacher', k, {}));
  kids.push(T.person(cook[0], cook[1] - back, 'person', k, { hat: 'cook', m: 'mint' }), T.stove(cook[0], cook[1], stove));
  kids.push(T.person(diner[0], diner[1] - back, 'customer', k, { face: 'left' }), T.table(diner[0], diner[1], table), T.dish(diner[0], diner[1] - 24 * s, plate));
  // Tags: the door has its tag above it. The cook and the diner are the front objects, with their tags below them.
  var above = T.size('door', wall).h + 18, low = 7 * s * 3 + 22;
  if (phone) {
    kids.push(O.tag(door[0], door[1] - above, 'Inspector: SafeCollector'));
    kids.push(O.tag(8, cook[1] + low, 'Cook: flow { }', { anchor: 'start' }), O.tag(W - 8, diner[1] + low, 'Diner: collect', { anchor: 'end' }));
  } else {
    kids.push(O.tag(door[0], door[1] - above, 'Inspector in the door: SafeCollector'));
    kids.push(O.tag(cook[0], cook[1] + low, 'Cook at the stove: flow { }'), O.tag(diner[0], diner[1] + low, 'Diner at the table: collect'));
  }
  // Step marks in the order of the events. In the wide drawing each mark has its words below it, in the open floor between the three.
  var words = ['emit(salad): the diner threw', 'emit(roast): refused'];
  [[s2, 1, -16, 27, 'end'], [s1, 2, 16, 23, 'start']].forEach(function (mk) {
    var p = O.mid(mk[0], 0.62), on = mk[1] === NOW;
    kids.push(O.step(p[0], p[1], mk[1], !on));
    if (!phone) kids.push(O.note(p[0] + mk[2], p[1] + mk[3], words[mk[1] - 1], { anchor: mk[4], strong: on }));
  });
  var story = 'A kitchen with an inspector in the door. The cook at the stove is the block of flow. The inspector is SafeCollector, the checker that flow puts before the collector. The diner at the table is the collector. ' +
    '1: the inspector gave the salad to the diner, and the diner threw an exception. The inspector keeps that exception. ' +
    '2: the cook calls emit with the roast. The inspector refuses it with an IllegalStateException, and the roast does not reach the table.';
  var legend = ['emit(salad) went to the diner, and the diner threw', 'The next emit, with the roast, is refused in the door'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: i + 1 === NOW }; }) : null };
};
