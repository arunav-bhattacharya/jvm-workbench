// The isometric scene of gen-02. site/isofig.cjs runs this file and writes gen-02.json.

// Part 2: the bound T : Fruit as a sign on the door of the storeroom. From the lines of HeavierDemo.
// The picture of the lesson: a door with a sign "fruit only". A caller with an apple passes, and the person who
// unpacks knows that each item has a weight.
// Layout: a rhombus. The tall door is at the back on the centre line, the low table with one item is at the front on
// the centre line, and the caller and the unpacker are a mirror pair at the left and the right. Each link comes to
// its object from the open floor, so the cut at each end is short.
figures.sign = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 250; ox = 170; oy = 143; d = 8; k = 0.8; s = 0.7; } else { W = 700; H = 316; ox = 350; oy = 186; d = 11; k = 1; s = 1; }
  var h = d / 2;
  var door = O.node(ox, oy, -h, h), desk = O.node(ox, oy, h, -h), caller = O.node(ox, oy, -h, -h), body = O.node(ox, oy, h, h);
  var wall = { s: s, open: true, sign: 'good' }, top = { s: s * 0.9, len: 3, dep: 2 };
  // The px from the centre of an object to a point `gap` px outside its outline, along one grid axis.
  // From a back side ('-u', '+v') the object hides the floor behind it, but only as far as its side edge or its top edge.
  function cut(name, opts, side, gap) {
    var z = T.size(name, opts), onU = side.charAt(1) === 'u', along = onU ? z.u : z.v, other = onU ? z.v : z.u;
    var back = side === '-u' || side === '+v';
    return (along + (back ? Math.min(other, z.h / 14) : 0)) * STEP + gap;
  }
  kids.push(O.floor(W, H, ox, oy));
  var man = 15 * k + 10;
  // The open leaf of the door comes 1.97 grid steps out of the wall, to the side of the caller.
  var s1 = O.trim(caller, door, man, 1.97 * s * STEP + 12), s2 = O.trim(body, desk, man, cut('table', top, '+v', 12));
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front.
  kids.push(T.door(door[0], door[1], wall));
  kids.push(T.person(caller[0], caller[1], 'customer', k, { m: 'sky' }), T.person(body[0], body[1], 'person', k, { face: 'left', m: 'mint' }));
  var z = T.size('table', top);
  kids.push(T.table(desk[0], desk[1], top), T.parcel(desk[0], desk[1] - z.h, { s: s * 0.75, a: 1.5, h: 16 }));
  // Tags: each tag is at its object. The accent is the tag of the door: the bound.
  // The tags of the two people are a mirror pair: the outer edges are at the same distance from the centre line.
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, caller[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  var zd = T.size('door', wall), up = 80 * k + 22, above = zd.h + 7 * (zd.u + zd.v) + 17, low = 7 * (z.u + z.v) + 20;
  if (phone) {
    pair(caller[1] - up, 'The caller', 'The body');
    kids.push(O.tag(door[0], door[1] - above, 'Sign: T : Fruit', { tone: 'accent' }), O.tag(desk[0], desk[1] + low, 'Item with grams'));
  } else {
    pair(caller[1] - up, 'Caller: heavier(gala, fuji)', 'Body: reads a.grams');
    kids.push(O.tag(door[0], door[1] - above, 'Door with a sign: the bound T : Fruit', { tone: 'accent' }), O.tag(desk[0], desk[1] + low, 'Item on the table: each T has grams'));
  }
  // Step marks in the order of the events. A mark is nearer to the start of its link, so that the arrowhead has room.
  var words = ['two apples pass the sign', 'weighs each item'];
  [[s1, 1], [s2, 2]].forEach(function (mk) {
    var p = O.mid(mk[0], 0.42);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + 15, p[1] + 19, words[mk[1] - 1], { anchor: 'start' }));
  });
  var story = 'The door of a storeroom has a sign: fruit only. The sign is the bound T : Fruit. ' +
    '1: a caller comes with two apples. An Apple is a Fruit, so the call passes the sign. A caller with two strings does not pass: the compiler stops the call. ' +
    '2: behind the door, the body of the function weighs each item. It can read grams, because each item that passed the sign is a Fruit.';
  var legend = ['Two apples pass the sign: an Apple is a Fruit', 'The body reads the grams of each item'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
