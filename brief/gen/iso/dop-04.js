// The isometric scene of dop-04. site/isofig.cjs runs this file and writes dop-04.json.

// Part 4: the array { a, b, a } of IdentityDemo, and the two records on the heap. From the lines of the demo.
// The picture of the lesson: a board with three slips is the array, and a parcel with a label is one object.
// Layout: the tall board is at the back on the centre line. The two parcels are a mirror pair in front of it.
figures.shelf = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, s;
  if (phone) { W = 340; H = 230; ox = 170; oy = 163; d = 8.8; s = 0.85; } else { W = 700; H = 264; ox = 350; oy = 200; d = 11; s = 1.15; }
  var h = d / 2;
  var top = O.node(ox, oy, -h, h), a = O.node(ox, oy, -h, -h), b = O.node(ox, oy, h, h);
  var board = { s: s, kind: 'slips', n: 3 }, box = { s: s, label: true };
  // The px from the centre of an object to a point `gap` px outside its outline, along one grid axis (the same helper is in io-05.js).
  function cut(name, opts, side, gap) {
    var z = T.size(name, opts), onU = side.charAt(1) === 'u', along = onU ? z.u : z.v, other = onU ? z.v : z.u;
    var back = side === '-u' || side === '+v';
    return (along + (back ? Math.min(other, z.h / 14) : 0)) * STEP + gap;
  }
  kids.push(O.floor(W, H, ox, oy));
  var s1 = O.trim(top, a, cut('board', board, '-v', 12), cut('parcel', box, '+v', 12));
  var s2 = O.trim(top, b, cut('board', board, '+u', 12), cut('parcel', box, '-u', 12));
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  kids.push(T.board(top[0], top[1], board));
  var flip = { s: s, label: true, flip: true };
  kids.push(T.parcel(a[0], a[1], box), T.parcel(b[0], b[1], flip));
  var zt = T.size('board', board), above = zt.h + 7 * (zt.u + zt.v) + 17, low = 7 * 2 * T.size('parcel', box).u + 20;
  kids.push(O.tag(top[0], top[1] - above, phone ? 'Array shelf: 3 references' : 'Array shelf: 3 references, no record inside'));
  kids.push(O.tag(a[0], a[1] + low, phone ? 'Object a' : 'Object a: copy 1'));
  kids.push(O.tag(b[0], b[1] + low, phone ? 'Object b' : 'Object b: copy 1', { tone: 'accent' }));
  var words = ['slots 0 and 2', 'slot 1'];
  [[s1, 1], [s2, 2]].forEach(function (mk) {
    var p = O.mid(mk[0], 0.42), left = mk[1] === 1;
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + (left ? -15 : 15), p[1] - 14, words[mk[1] - 1], { anchor: left ? 'end' : 'start' }));
  });
  var story = 'A board with three slips is the array shelf. It has three references and no record inside. ' +
    '1: the references in slots 0 and 2 go to object a. 2: the reference in slot 1 goes to object b. ' +
    'The two objects have the same data, copy 1 of one ISBN, and they are in two places on the heap.';
  var legend = ['Slots 0 and 2 go to object a', 'Slot 1 goes to object b, with the same data'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
