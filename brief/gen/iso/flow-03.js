// The isometric scene of flow-03. site/isofig.cjs runs this file and writes flow-03.json.

// Part 3: two flowOn calls make two walls and three rooms. From the first block of FlowOnThreads.
// The picture of the lesson ("Picture it"): the reader works in the back room, a helper works in the middle room,
// and the pantry book stays on the kitchen table. Each flowOn is a wall, and a value goes through a hatch in it.
// Layout: a triangle. The middle room is at the back on the centre line. The back room (left) and the table (right)
// are a mirror pair: node (u, v) mirrors node (-v, -u). Wall 1 mirrors wall 2: one door and its flip.
figures.rooms = function (phone) {
  var kids = [], T = O.things, W, H, ox, oy, h, k, s;
  if (phone) { W = 340; H = 234; ox = 170; oy = 172; h = 4.8; k = 0.72; s = 0.55; } else { W = 700; H = 318; ox = 350; oy = 248; h = 8.5; k = 1; s = 0.9; }
  var reader = O.node(ox, oy, -h, -h), helper = O.node(ox, oy, -h, h), diner = O.node(ox, oy, h, h);
  var wall1 = O.node(ox, oy, -h, 0), wall2 = O.node(ox, oy, 0, h);
  var w1 = { s: s, m: 'lilac' }, w2 = { s: s, m: 'lilac', flip: true }, table = { s: s, round: true }, book = { s: s * 0.6 };
  kids.push(O.floor(W, H, ox, oy));
  // Each leg has two arrows: to the wall, and from the wall. An arrow stops 8 px before an object.
  var body = 15 * k + 9;
  // Behind a wall, an arrow starts where the wall no longer hides the floor: one half-length of the wall, plus a gap.
  var front = T.trim('door', '-v', w1), behind = Math.round((1.6 * s + 0.6) * 15.65);
  var a1 = O.trim(reader, wall1, body, front), a2 = O.trim(wall1, helper, behind, body);
  var b1 = O.trim(helper, wall2, body, behind), b2 = O.trim(wall2, diner, front, T.trim('table', '-u', table));
  var NOW = 1;   // the claim of the figure: flowOn(io) moved only the code above it
  kids.push(O.link(b1, 'call', true), O.link(b2, 'call', true), O.link(a1, 'call'), O.link(a2, 'call'));
  // Objects, back to front.
  var back = 15.4 * s;
  kids.push(T.person(helper[0], helper[1], 'person', k, { m: 'sky' }));
  kids.push(T.door(wall1[0], wall1[1], w1), T.door(wall2[0], wall2[1], w2));
  kids.push(T.person(reader[0], reader[1], 'person', k, { m: 'mint' }));
  kids.push(T.person(diner[0], diner[1] - back, 'customer', k, { face: 'left' }), T.table(diner[0], diner[1], table), T.book(diner[0], diner[1] - 24 * s, book));
  // Tags: the middle room and the two walls have their tags above them. The back room and the table have their tags below.
  var up = 64 * k + 30, over = T.size('door', w1).h + 26, low = 30;
  if (phone) {
    kids.push(O.tag(helper[0], helper[1] - up, 'map2: cpu-thread'));
    kids.push(O.tag(8, reader[1] + low, 'emit, map1: io-thread', { anchor: 'start' }), O.tag(W - 8, diner[1] + low + 4, 'collect: main', { anchor: 'end' }));
  } else {
    kids.push(O.tag(helper[0], helper[1] - up, 'Middle room, cpu-thread: map2'));
    kids.push(O.tag(wall1[0] - 26, wall1[1] - over, 'Wall: flowOn(io)', { anchor: 'end' }), O.tag(wall2[0] + 26, wall2[1] - over, 'Wall: flowOn(cpu)', { anchor: 'start' }));
    kids.push(O.tag(8, reader[1] + low, 'Back room, io-thread: emit, map1', { anchor: 'start' }), O.tag(W - 8, diner[1] + low + 4, 'Kitchen table, main: collect', { anchor: 'end' }));
  }
  // Step marks: one for each wall, at the arrow that comes to the wall.
  [[a1, 1], [b1, 2]].forEach(function (mk) {
    var p = O.mid(mk[0], phone && mk[1] === 2 ? 0.25 : 0.45), on = mk[1] === NOW;
    kids.push(O.step(p[0], p[1], mk[1], !on));
  });
  var story = 'A kitchen with two walls and three rooms. In the back room, a reader runs emit and map1 on the thread io-thread. ' +
    '1: the first wall is flowOn(io). The values go through a hatch in the wall to the middle room. In the middle room, a helper runs map2 on the thread cpu-thread. ' +
    '2: the second wall is flowOn(cpu). The values go through its hatch to the table with the pantry book, where the collector runs on the thread main. ' +
    'Each flowOn moved only the code above it, up to the wall before it.';
  var legend = ['Wall flowOn(io): the code above it runs on io-thread', 'Wall flowOn(cpu): map2 runs on cpu-thread, and collect stays on main'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: i + 1 === NOW }; }) : null };
};
