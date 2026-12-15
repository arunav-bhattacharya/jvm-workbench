// The isometric scene of gen-08. site/isofig.cjs runs this file and writes gen-08.json.

// Part 1: the clerk at the door of the storeroom. From the output of ErasureDemo.
// The picture of the lesson: a box of apples comes with a label. The clerk reads the label, checks the box and takes the
// label off. On the shelf, the box has no label.
// Layout: a triangle with a mirror pair. The clerk at the counter is at the back on the centre line. The box with the
// label and the box with no label are in front, at the left and the right.
figures.clerk = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 232; ox = 170; oy = 170; d = 8.4; k = 0.75; s = 0.75; } else { W = 700; H = 290; ox = 350; oy = 222; d = 14; k = 1; s = 1.05; }
  var h = d / 2;
  var desk = O.node(ox, oy, -h, h), left = O.node(ox, oy, -h, -h), right = O.node(ox, oy, h, h);
  var top = { s: s * 0.9, len: 2.6, dep: 2.6, h: 24 }, full = { s: s, label: true, h: 24 }, bare = { s: s, label: false, h: 24 };
  var z = T.size('counter', top), b = T.size('parcel', full);
  kids.push(O.floor(W, H, ox, oy));
  // A back side of a box hides the floor behind it, as far as its side edge or its top edge.
  var back = (b.v + Math.min(b.u, b.h / 14)) * STEP + 10;
  var s1 = O.trim(left, desk, back, z.v * STEP + 10), s2 = O.trim(desk, right, z.u * STEP + 10, (b.u + Math.min(b.v, b.h / 14)) * STEP + 10);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front. The clerk is behind the counter.
  var up = (z.u + z.v) * 7 * 0.75, man = [desk[0], desk[1] - up];
  kids.push(T.person(man[0], man[1], 'person', k, { m: 'sky' }));
  kids.push(T.counter(desk[0], desk[1], top));
  kids.push(T.parcel(left[0], left[1], full), T.parcel(right[0], right[1], bare));
  // Tags: each tag is at its object. The accent is the tag of the clerk. The tag of a box is below the box.
  function pair(y, l, r) {
    [[l, left[0]], [r, right[0]]].forEach(function (t) {
      var w = +O.tag(0, 0, t[0]).firstChild.getAttribute('width');
      kids.push(O.tag(Math.min(W - 8 - w / 2, Math.max(8 + w / 2, t[1])), y, t[0]));
    });
  }
  var below = 7 * (b.u + b.v) + 21, head = man[1] - 66 * k - 22;
  if (phone) {
    pair(left[1] + below, 'List<Apple>', 'List');
    kids.push(O.tag(desk[0], head, 'Clerk: the compiler', { tone: 'accent' }));
  } else {
    pair(left[1] + below, 'In the code: List<Apple>', 'At run time: a List');
    kids.push(O.tag(desk[0], head, 'Clerk: the compiler checks the label and takes it off', { tone: 'accent' }));
  }
  var words = ['label on', 'label off'];
  [[s1, 1, 0.42], [s2, 2, 0.58]].forEach(function (mk, i) {
    var p = O.mid(mk[0], mk[2]);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(i ? O.note(p[0] - 15, p[1] + 19, words[i], { anchor: 'end' }) : O.note(p[0] + 15, p[1] + 19, words[i], { anchor: 'start' }));
    if (phone) console.log('gen-08 clerk, phone link ' + mk[1] + ': ' + Math.round(Math.hypot(mk[0][1][0] - mk[0][0][0], mk[0][1][1] - mk[0][0][1]) - 20) + ' units outside the mark');
  });
  var story = 'The door of the storeroom, with a clerk at a counter. The clerk is the compiler. ' +
    '1: a box comes with a label, a List of Apple. The clerk reads the label and checks what goes into the box. ' +
    '2: the clerk takes the label off, and the box goes on as a plain List. At run time, no box has its label.';
  var legend = ['The box comes with its label: List<Apple>', 'The box goes on with no label: a List'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
