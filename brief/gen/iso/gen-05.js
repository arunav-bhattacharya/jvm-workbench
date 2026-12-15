// The isometric scene of gen-05. site/isofig.cjs runs this file and writes gen-05.json.

// Part 1: the compost bin behind the shop. From the lines of BinDemo.
// The picture of the lesson: a bin that only takes fruit in. A helper who sorts apples drops an apple, and a second
// helper drops a lemon into the same bin. No link comes out of the bin.
// Layout: a triangle with a mirror pair. The bin is at the back on the centre line, and the two helpers are in front
// of it, at the left and the right. Each link comes to the bin from the open floor in front of it.
figures.bin = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 196; ox = 170; oy = 150; d = 8; k = 0.8; s = 0.85; } else { W = 700; H = 246; ox = 350; oy = 200; d = 14; k = 1; s = 1.1; }
  var h = d / 2;
  var bin = O.node(ox, oy, -h, h), left = O.node(ox, oy, -h, -h), right = O.node(ox, oy, h, h);
  var can = { s: s };
  kids.push(O.floor(W, H, ox, oy));
  var man = 15 * k + 10, z = T.size('bin', can);
  // The bin is round: its wall is 0.75 of a grid step from its centre. Each cut ends about 10 px from the wall.
  var s1 = O.trim(left, bin, man, 0.75 * z.v * STEP + 11), s2 = O.trim(right, bin, man, 0.75 * z.u * STEP + 11);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front.
  kids.push(T.bin(bin[0], bin[1], can));
  kids.push(T.person(left[0], left[1], 'person', k, { m: 'mint' }), T.person(right[0], right[1], 'person', k, { face: 'left', m: 'butter' }));
  // Tags: each tag is at its object. The accent is the tag of the bin: the type that takes each fruit.
  // The tags of the two helpers are a mirror pair: the outer edges are at the same distance from the centre line.
  function pair(y, a, b) {
    var w = Math.max(+O.tag(0, 0, a).firstChild.getAttribute('width'), +O.tag(0, 0, b).firstChild.getAttribute('width'));
    var x0 = Math.max(8, left[0] - w / 2);
    kids.push(O.tag(x0, y, a, { anchor: 'start' }), O.tag(W - x0, y, b, { anchor: 'end' }));
  }
  var up = 80 * k + 22, above = z.h + 7 * (z.u + z.v) + 19;
  if (phone) {
    pair(left[1] - up, 'A: has Apples', 'B: has a Lemon');
    kids.push(O.tag(bin[0], bin[1] - above, 'Compost bin: Bin<Fruit>', { tone: 'accent' }));
  } else {
    pair(left[1] - up, 'Helper A: needs a Bin<Apple>', 'Helper B: drops a Lemon too');
    kids.push(O.tag(bin[0], bin[1] - above, 'Compost bin: a Bin<Fruit>, values only go in', { tone: 'accent' }));
  }
  // Step marks. A mark is nearer to the start of its link, so that the arrowhead has room.
  var words = ['an Apple in', 'a Lemon in'];
  [[s1, 1], [s2, 2]].forEach(function (mk, i) {
    var p = O.mid(mk[0], 0.42);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(i ? O.note(p[0] - 15, p[1] + 19, words[i], { anchor: 'end' }) : O.note(p[0] + 15, p[1] + 19, words[i], { anchor: 'start' }));
    if (phone) console.log('gen-05 bin, phone link ' + mk[1] + ': ' + Math.round(Math.hypot(mk[0][1][0] - mk[0][0][0], mk[0][1][1] - mk[0][0][1]) - 20) + ' units outside the mark');
  });
  var story = 'A compost bin behind the shop. The bin is a Bin of Fruit, and Bin has the word in: values of T only go in. ' +
    '1: a helper who sorts apples needs a bin for apples, and drops an apple into the compost bin. The bin takes each fruit, so it takes each apple. ' +
    '2: a second helper drops a lemon into the same bin. No link comes out of the bin: the bin gives nothing back.';
  var legend = ['An Apple goes in: the job needs a Bin<Apple>', 'A Lemon goes in too: the bin is a Bin<Fruit>'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
