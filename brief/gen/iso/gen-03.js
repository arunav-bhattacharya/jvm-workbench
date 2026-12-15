// The isometric scene of gen-03. site/isofig.cjs runs this file and writes gen-03.json.

// Part 3: one crate with two labels. From the run of InvarianceDemo, with the check turned off by an unchecked cast.
// The picture of the lesson: a crate of apples in the storeroom. A helper reads the label "fruit" and adds a lemon.
// A customer reads the label "apples", and the item on the plate is the lemon.
// Layout: a rhombus. The crate on its table is at the back on the centre line, the low plate with the lemon is at
// the front on the centre line, and the helper and the customer are a mirror pair at the left and the right. Each
// link comes to its object from the open floor, so the cut at each end is short.
figures.crate = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 250; ox = 170; oy = 143; d = 8; k = 0.8; s = 0.7; } else { W = 700; H = 316; ox = 350; oy = 186; d = 11; k = 1; s = 1; }
  var h = d / 2;
  var crate = O.node(ox, oy, -h, h), plate = O.node(ox, oy, h, -h), helper = O.node(ox, oy, -h, -h), buyer = O.node(ox, oy, h, h);
  var top = { s: s * 0.9, len: 3, dep: 2.4 }, box = { s: s * 0.9, a: 2, h: 20, label: true }, dish = { s: s * 0.8, m: 'butter' };
  // The px from the centre of an object to a point `gap` px outside its outline, along one grid axis.
  // From a back side ('-u', '+v') the object hides the floor behind it, but only as far as its side edge or its top edge.
  function cut(name, opts, side, gap) {
    var z = T.size(name, opts), onU = side.charAt(1) === 'u', along = onU ? z.u : z.v, other = onU ? z.v : z.u;
    var back = side === '-u' || side === '+v';
    return (along + (back ? Math.min(other, z.h / 14) : 0)) * STEP + gap;
  }
  kids.push(O.floor(W, H, ox, oy));
  var man = 15 * k + 10;
  var s1 = O.trim(helper, crate, man, cut('table', top, '-v', 12)), s2 = O.trim(buyer, plate, man, cut('dish', dish, '+v', 12));
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front.
  var z = T.size('table', top);
  kids.push(T.table(crate[0], crate[1], top), T.parcel(crate[0], crate[1] - z.h, box));
  kids.push(T.person(helper[0], helper[1], 'person', k, { m: 'peach' }), T.person(buyer[0], buyer[1], 'customer', k, { face: 'left', m: 'sky' }));
  kids.push(T.dish(plate[0], plate[1], dish));
  // Tags: each tag is at its object. The accent is the tag of the plate: the place where the lemon shows.
  // The tags of the two people are a mirror pair: the outer edges are at the same distance from the centre line.
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, helper[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  var zb = T.size('parcel', box), zd = T.size('dish', dish), up = 80 * k + 22, above = z.h + zb.h + 7 * (zb.u + zb.v) + 19, low = 7 * (zd.u + zd.v) + 20;
  if (phone) {
    pair(helper[1] - up, 'The helper', 'The customer');
    kids.push(O.tag(crate[0], crate[1] - above - 6, 'One crate, two labels'), O.tag(plate[0], plate[1] + low, 'Read as an Apple: the lemon', { tone: 'accent' }));
  } else {
    pair(helper[1] - up, 'Helper: label "fruit"', 'Customer: label "apples"');
    kids.push(O.tag(crate[0], crate[1] - above, 'One crate with two labels: apples, and fruit'),
      O.tag(plate[0], plate[1] + low, 'Read as an Apple: it is the lemon, and the cast throws', { tone: 'accent' }));
  }
  // Step marks in the order of the events. A mark is nearer to the start of its link, so that the arrowhead has room.
  var words = ['adds a lemon: no error', 'reads item 2'];
  [[s1, 1], [s2, 2]].forEach(function (mk) {
    var p = O.mid(mk[0], 0.42);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + 15, p[1] + 19, words[mk[1] - 1], { anchor: 'start' }));
  });
  var story = 'One crate of apples has two labels: apples, and fruit. ' +
    '1: a helper reads the label fruit, and adds a lemon to the crate. A lemon is a fruit, so nothing fails. ' +
    '2: a customer reads the label apples, and takes the second item as an apple. The item is the lemon, and the cast throws a ClassCastException.';
  var legend = ['The helper adds a lemon: no error', 'The customer reads item 2 as an Apple: the cast throws'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
