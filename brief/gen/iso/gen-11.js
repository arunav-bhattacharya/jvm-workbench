// The isometric scene of gen-11. site/isofig.cjs runs this file and writes gen-11.json.

// Part 3: the door in front of the sign-writer. From the output of BellBoardDemo.
// The picture of the lesson: each delivery comes to a door with a check. The check reads the kind on the box. An apple goes on to the
// sign-writer, and a lemon stops. The door is the adapter: it takes each Fruit, and it gives only an Apple.
// Layout: a triangle with a mirror pair. The door is at the back on the centre line. The box is in front at the left,
// and the sign-writer is in front at the right. Link 1 goes up to the door, and link 2 comes down from it.
figures.door = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s, sp;
  if (phone) { W = 340; H = 238; ox = 170; oy = 166; d = 9; k = 0.8; s = 0.8; sp = 1; } else { W = 700; H = 290; ox = 350; oy = 222; d = 14; k = 1; s = 1.1; sp = 1.15; }
  var h = d / 2;
  var door = O.node(ox, oy, -h, h), box = O.node(ox, oy, -h, -h), man = O.node(ox, oy, h, h);
  var g0 = { s: s, open: true }, z = T.size('door', g0), b0 = { s: sp }, zb = T.size('parcel', b0);
  kids.push(O.floor(W, H, ox, oy));
  var s1 = O.trim(box, door, zb.v * STEP + 12, z.v * STEP + (phone ? 28 : 40)), s2 = O.trim(door, man, z.u * STEP + 10, 15 * k + 12);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  kids.push(T.door(door[0], door[1], g0));
  kids.push(T.parcel(box[0], box[1], b0), T.person(man[0], man[1], 'person', k, { face: 'left', m: 'mint' }));
  var below = 30, above = door[1] - z.h - 7 * (z.u + z.v) - 18;
  var l = phone ? 'A delivery' : 'A delivery: each Fruit', r = phone ? 'Sign-writer' : 'The sign-writer: only an Apple';
  var w = Math.max(+O.tag(0, 0, l).firstChild.getAttribute('width'), +O.tag(0, 0, r).firstChild.getAttribute('width'));
  var x = Math.max(8 + w / 2, box[0]);
  kids.push(O.tag(x, box[1] + below, l), O.tag(W - x, box[1] + below, r));
  kids.push(O.tag(door[0], above, phone ? 'Adapter: an Apple?' : 'The adapter: is it an Apple?', { tone: 'accent' }));
  var words = ['a Fruit', 'an Apple'];
  [[s1, 1], [s2, 2]].forEach(function (mk, i) {
    var len = Math.hypot(mk[0][1][0] - mk[0][0][0], mk[0][1][1] - mk[0][0][1]);
    var p = O.mid(mk[0], i ? 0.45 : 0.5);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(i ? O.note(p[0] - 15, p[1] + 19, words[i], { anchor: 'end' }) : O.note(p[0] + 15, p[1] + 19, words[i], { anchor: 'start' }));
    if (phone) console.log('gen-11 door, phone link ' + mk[1] + ': ' + Math.round(len - 20) + ' units outside the mark');
  });
  var story = 'A door with a check is between a delivery and the sign-writer. 1: each delivery, an apple or a lemon, comes to the door. ' +
    'The door is the adapter, and it asks: is it an Apple? 2: an apple goes on to the sign-writer. A lemon stops at the door, and there is no error.';
  var legend = ['each Fruit comes to the adapter', 'only an Apple goes on'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
