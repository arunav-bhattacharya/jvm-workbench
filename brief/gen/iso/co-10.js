// The isometric scene of co-10. site/isofig.cjs runs this file and writes co-10.json.

// Part 2: two helpers and one shopping list, on a view with one thread. From the lines of NotAMutex and FlourList.
// The picture of the lesson: a list on a board, and a recipe book that helper A reads while helper B comes to the list.
// Layout: a rhombus. The tall board is at the back on the centre line, the low table with the book is at the front on
// the centre line, and the two helpers are a mirror pair at the left and the right. Each link comes to its object
// from the open floor, so the cut at each end is short.
figures.pen = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 256; ox = 170; oy = 143; d = 8; k = 0.8; s = 0.7; } else { W = 700; H = 318; ox = 350; oy = 186; d = 11; k = 1; s = 1; }
  var h = d / 2;
  var list = O.node(ox, oy, -h, h), desk = O.node(ox, oy, h, -h), a = O.node(ox, oy, -h, -h), b = O.node(ox, oy, h, h);
  var board = { s: s, kind: 'lines' }, top = { s: s * 0.9, len: 3, dep: 2 };
  // The px from the centre of an object to a point `gap` px outside its outline, along one grid axis.
  // The outline is at an angle to the link, so a gap of 12 px on the link is 10 px to the nearest point of the outline.
  // From a back side ('-u', '+v') the object hides the floor behind it, but only as far as its side edge or its top edge.
  function cut(name, opts, side, gap) {
    var z = T.size(name, opts), onU = side.charAt(1) === 'u', along = onU ? z.u : z.v, other = onU ? z.v : z.u;
    var back = side === '-u' || side === '+v';
    return (along + (back ? Math.min(other, z.h / 14) : 0)) * STEP + gap;
  }
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10;
  var s1 = O.trim(a, desk, body, cut('table', top, '-u', 12)), s2 = O.trim(b, list, body, cut('board', board, '+u', 12));
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front.
  kids.push(T.board(list[0], list[1], board));
  kids.push(T.person(a[0], a[1], 'person', k, { m: 'mint' }), T.person(b[0], b[1], 'person', k, { face: 'left', m: 'sky' }));
  var z = T.size('table', top);
  kids.push(T.table(desk[0], desk[1], top), T.book(desk[0], desk[1] - z.h, { s: s * 0.8 }));
  // Tags: each tag is at its object. The accent is the tag of helper B.
  // The tags of the two helpers are a mirror pair: the outer edges are at the same distance from the centre line.
  function pair(y, left, right, tone) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, a[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end', tone: tone }));
  }
  var zb = T.size('board', board), up = 80 * k + 14, above = zb.h + 7 * (zb.u + zb.v) + 17, low = 7 * (z.u + z.v) + 20;
  if (phone) {
    pair(a[1] - up, 'A is paused', 'B reads 200 g', 'accent');
    kids.push(O.tag(list[0], list[1] - above, 'List: flour 200 g'), O.tag(desk[0], desk[1] + low, 'Recipe book'));
  } else {
    pair(a[1] - up, 'Helper A: paused at the book', 'Helper B: reads 200 g too', 'accent');
    kids.push(O.tag(list[0], list[1] - above, 'Shopping list: flour 200 g'), O.tag(desk[0], desk[1] + low, 'Recipe book: the call toGrams'));
  }
  // Step marks in the order of the events. A mark is nearer to the start of its link, so that the arrowhead has room.
  var words = ['A goes to the book', 'B comes to the list'];
  [[s1, 1], [s2, 2]].forEach(function (mk) {
    var p = O.mid(mk[0], 0.42);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] - 15, p[1] + 19, words[mk[1] - 1], { anchor: 'end' }));
  });
  var story = 'Two helpers add flour to one shopping list on a board. The list says flour, 200 grams. ' +
    '1: helper A read 200 grams on the list. Now helper A goes to the recipe book to look up one scoop, and the coroutine pauses. ' +
    '2: helper B comes to the list and reads 200 grams too. Each helper then writes 300 grams, and one addition is lost.';
  var legend = ['A read 200 g, and goes to the recipe book', 'B comes to the list, and reads 200 g too'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
