// The isometric scene of flow-06. site/isofig.cjs runs this file and writes flow-06.json.

// Part 1: which exception stops at catch, and which exception goes to the caller.
// From CatchNet: an IOException and a timeout of the bakery call gave [old loaf, crackers], and the caller saw nothing.
// The plate that the diner dropped gave the caller an IllegalStateException, and catch did not run.
// The picture of the lesson ("Picture it"): the cook phones the bakery from the kitchen. The pass has a plate of
// crackers ready. The diner eats at a table, and the desk at the door took the order for the bread.
// Layout: a rhombus. The stove with the cook is at the back on the centre line, the table with the diner is at the
// front on the centre line, and the desk and the pass are a pair at the left and the right.
figures.net = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 300; ox = 170; oy = 174; d = 9.4; k = 0.74; s = 0.66; } else { W = 700; H = 374; ox = 350; oy = 220; d = 13; k = 0.95; s = 0.95; }
  var h = d / 2;
  var cook = O.node(ox, oy, -h, h), diner = O.node(ox, oy, h, -h), desk = O.node(ox, oy, -h, -h), pass = O.node(ox, oy, h, h);
  var stove = { s: s }, shelf = { s: s, len: 1.9, dep: 1.9 }, till = { s: s, flip: true }, top = { s: s, round: true }, plate = { s: s * 0.55, cover: true };
  // The px from the centre of an object to a point `gap` px outside its outline, along one grid axis.
  // From a back side ('-u', '+v') the object hides the floor behind it, but only as far as its side edge or its top edge.
  function cut(name, opts, side, gap) {
    var z = T.size(name, opts), onU = side.charAt(1) === 'u', along = onU ? z.u : z.v, other = onU ? z.v : z.u;
    var back = side === '-u' || side === '+v';
    return (along + (back ? Math.min(other, z.h / 14) : 0)) * STEP + gap;
  }
  kids.push(O.floor(W, H, ox, oy));
  var s1 = O.trim(cook, pass, cut('stove', stove, '+u', 11), cut('counter', shelf, '-u', 11));
  var s2 = O.trim(pass, diner, cut('counter', shelf, '-v', 11), cut('table', top, '+v', 11));
  var s3 = O.trim(diner, desk, cut('table', top, '-u', 11), cut('register', till, '+u', 11));
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true), O.link(s3, 'call', true));
  // Objects, back to front. A person stands one step behind an object.
  var back = 15.4 * s, zs = T.size('counter', shelf), zt = T.size('table', top), zr = T.size('register', till);
  kids.push(T.person(cook[0], cook[1] - back, 'person', k, { hat: 'cook', m: 'mint' }), T.stove(cook[0], cook[1], stove));
  kids.push(T.register(desk[0], desk[1], till));
  kids.push(T.counter(pass[0], pass[1], shelf), T.dish(pass[0], pass[1] - zs.h, plate));
  kids.push(T.person(diner[0], diner[1] - back, 'customer', k, {}), T.table(diner[0], diner[1], top));
  // Tags. The accent is the tag of the pass: the claim of the figure is about what stops there.
  var up = back + 78 * k + 18, side = zr.h + 7 * (zr.u + zr.v) + 20, under = 7 * (zt.u + zt.v) + 20;
  function pair(y, left, right) {
    kids.push(O.tag(8, y, left, { anchor: 'start' }), O.tag(W - 8, y, right, { anchor: 'end', tone: 'accent' }));
  }
  if (phone) {
    kids.push(O.tag(cook[0], cook[1] - up, 'Upstream: the cook'));
    pair(desk[1] - side, 'The caller', 'catch');
    kids.push(O.tag(diner[0], diner[1] + under, 'Collector: the diner'));
  } else {
    kids.push(O.tag(cook[0], cook[1] - up, 'Upstream: the cook and her call to the bakery'));
    pair(desk[1] - side, 'The caller of collect', 'catch: sends crackers');
    kids.push(O.tag(diner[0], diner[1] + under, 'Collector: the diner at the table'));
  }
  // Step marks in the order of the events. A mark is nearer to the start of its link, so that the arrowhead has room.
  var words = ['a timeout', 'crackers', 'a dropped plate'];
  [[s1, 1, -14, 22, 'end'], [s2, 2, 14, 22, 'start'], [s3, 3, -14, 22, 'end']].forEach(function (mk) {
    var p = O.mid(mk[0], 0.42);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + mk[2], p[1] + mk[3], words[mk[1] - 1], { anchor: mk[4] }));
  });
  var story = 'A kitchen, a pass, a table and a desk. The cook at the stove is the upstream: she phones the bakery. ' +
    'The pass is catch: it has a plate of crackers ready. The diner at the table is the collector. The desk is the caller of collect. ' +
    '1: an exception from the upstream, such as a timeout of the call, stops at catch, and the action runs. ' +
    '2: catch emits the crackers to the collector. ' +
    '3: an exception from the collector, a dropped plate, goes to the caller. It does not go back to catch.';
  var legend = ['An exception from the upstream stops at catch: the action runs', 'catch emits the crackers to the collector',
    'An exception from the collector goes to the caller, and not to catch'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
