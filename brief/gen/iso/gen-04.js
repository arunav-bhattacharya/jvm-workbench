// The isometric scene of gen-04. site/isofig.cjs runs this file and writes gen-04.json.

// Part 1: the apple dispenser by the shop door. From the lines of ProducerDemo.
// The picture of the lesson: a machine that only gives apples out. A customer who wants fruit pulls an apple, and a
// helper with a lemon finds no slot. The kit has no dispenser: the nearest object is the cabinet with one open drawer.
// Layout: a triangle with a mirror pair. The tall machine is at the back on the centre line, and its drawers face the
// customer at the left. The helper is at the right, on the side of the machine that has no opening.
figures.dispenser = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 206; ox = 170; oy = 160; d = 8; k = 0.8; s = 0.7; } else { W = 700; H = 262; ox = 350; oy = 212; d = 13; k = 1; s = 1; }
  var h = d / 2;
  var box = O.node(ox, oy, -h, h), buyer = O.node(ox, oy, -h, -h), helper = O.node(ox, oy, h, h);
  var cab = { s: s, open: 1, m: 'mint' };
  kids.push(O.floor(W, H, ox, oy));
  var man = 15 * k + 10, z = T.size('cabinet', cab);
  // The open drawer comes 2.2 grid steps out of the centre of the machine, to the side of the customer.
  var s1 = O.trim(box, buyer, 2.2 * s * STEP + 12, man), s2 = O.trim(helper, box, man, (z.u + Math.min(z.v, z.h / 14)) * STEP + 12);
  kids.push(O.link(s1, 'reply', true), O.link(s2, 'ref', true));
  // Objects, back to front.
  kids.push(T.cabinet(box[0], box[1], cab));
  kids.push(T.person(buyer[0], buyer[1], 'customer', k, { m: 'sky' }), T.person(helper[0], helper[1], 'person', k, { face: 'left', m: 'butter' }));
  // Tags: each tag is at its object. The accent is the tag of the machine: the promise `out`.
  // The tags of the two people are a mirror pair: the outer edges are at the same distance from the centre line.
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, buyer[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  var up = 80 * k + 22, above = z.h + 7 * (z.u + z.v) + 17;
  if (phone) {
    pair(buyer[1] - up, 'Wants fruit', 'Has a lemon');
    kids.push(O.tag(box[0], box[1] - above, 'Dispenser<out T>', { tone: 'accent' }));
  } else {
    pair(buyer[1] - up, 'Customer: wants a Fruit', 'Helper: holds a Lemon');
    kids.push(O.tag(box[0], box[1] - above, 'Apple dispenser: Dispenser<out T>, values only come out', { tone: 'accent' }));
  }
  // Step marks. A mark is nearer to the start of its link, so that the arrowhead has room.
  var words = ['gives an Apple', 'no slot'], at = [0.42, 0.5];
  [[s1, 1], [s2, 2]].forEach(function (mk, i) {
    var p = O.mid(mk[0], at[i]);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(i ? O.note(p[0] - 15, p[1] + 19, words[i], { anchor: 'end' }) : O.note(p[0] + 15, p[1] + 19, words[i], { anchor: 'start' }));
  });
  var story = 'An apple dispenser by the shop door. The machine is a Dispenser with the word out: values of T only come out. ' +
    '1: a customer who wants a fruit pulls the lever. An apple comes out, and each apple is a fruit, so the dispenser of apples is safe as a dispenser of fruit. ' +
    '2: a helper holds a lemon. The machine has no slot, so the lemon has no way in.';
  var legend = ['An Apple comes out: each Apple is a Fruit', 'The machine has no slot: a lemon has no way in'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
