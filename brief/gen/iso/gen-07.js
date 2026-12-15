// The isometric scene of gen-07. site/isofig.cjs runs this file and writes gen-07.json.

// Part 1: the box with no label in the storeroom. From the lines of StarListDemo.
// The picture of the lesson: the label of a box came off. A helper takes one thing out and looks at it. A second helper
// holds a lemon, and it has no way in: the box can be a box of apples.
// The box is the parcel of the kit, without its label.
// Layout: a triangle with a mirror pair. The box is at the back on the centre line, and the two helpers are in front of
// it, at the left and the right. The dotted link is the way that is closed.
figures.unlabeled = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 200; ox = 170; oy = 154; d = 8.2; k = 0.8; s = 0.85; } else { W = 700; H = 246; ox = 350; oy = 200; d = 14; k = 1; s = 1.15; }
  var h = d / 2;
  var crate = O.node(ox, oy, -h, h), left = O.node(ox, oy, -h, -h), right = O.node(ox, oy, h, h);
  var box = { s: s, label: false, h: 30 };
  kids.push(O.floor(W, H, ox, oy));
  var man = 15 * k + 10, z = T.size('parcel', box);
  var s1 = O.trim(crate, left, z.v * STEP + 10, man), s2 = O.trim(right, crate, man, z.u * STEP + 10);
  kids.push(O.link(s1, 'reply', true), O.link(s2, 'ref', true));
  // Objects, back to front.
  kids.push(T.parcel(crate[0], crate[1], box));
  kids.push(T.person(left[0], left[1], 'person', k, { m: 'mint' }), T.person(right[0], right[1], 'person', k, { face: 'left', m: 'butter' }));
  // The tags of the two helpers are a mirror pair: the outer edges are at the same distance from the centre line.
  function pair(y, a, b) {
    var w = Math.max(+O.tag(0, 0, a).firstChild.getAttribute('width'), +O.tag(0, 0, b).firstChild.getAttribute('width'));
    var x0 = Math.max(8, left[0] - w / 2);
    kids.push(O.tag(x0, y, a, { anchor: 'start' }), O.tag(W - x0, y, b, { anchor: 'end' }));
  }
  var up = 80 * k + 22, above = z.h + 7 * (z.u + z.v) + 19;
  if (phone) {
    pair(left[1] - up, 'A: looks', 'B: lemon');
    kids.push(O.tag(crate[0], crate[1] - above, 'No label: MutableList<*>', { tone: 'accent' }));
  } else {
    pair(left[1] - up, 'Helper A: takes a thing out', 'Helper B: holds a Lemon');
    kids.push(O.tag(crate[0], crate[1] - above, 'Box with no label: a MutableList<*>', { tone: 'accent' }));
  }
  // Step marks. A mark is nearer to the start of its link, so that the arrowhead has room.
  var words = ['gives an Any?', 'no way in'];
  [[s1, 1, 0.5], [s2, 2, 0.42]].forEach(function (mk, i) {
    var p = O.mid(mk[0], mk[2]);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(i ? O.note(p[0] - 15, p[1] + 19, words[i], { anchor: 'end' }) : O.note(p[0] + 15, p[1] + 19, words[i], { anchor: 'start' }));
    if (phone) console.log('gen-07 unlabeled, phone link ' + mk[1] + ': ' + Math.round(Math.hypot(mk[0][1][0] - mk[0][0][0], mk[0][1][1] - mk[0][0][1]) - 20) + ' units outside the mark');
  });
  var story = 'A box in the storeroom. Its label came off, so nobody can read what kind of thing it holds. The box is a MutableList with a star. ' +
    '1: helper A takes one thing out and looks at it. The type of the thing is Any?. ' +
    '2: helper B holds a lemon. The box can be a box of apples, so the lemon has no way in.';
  var legend = ['A read gives an Any?: some thing', 'No way in: the box can be a box of apples'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
