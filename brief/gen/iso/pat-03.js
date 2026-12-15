// The isometric scene of pat-03. site/isofig.cjs runs this file and writes pat-03.json.

// Part 4: two carts and one list. From the first line of CopyTrap: c1.items after changing c2: [bread, milk].
// The picture of the lesson: an order form has the line "the shopping list is on the board". A photocopy of the form has
// the same line. So there are two forms, and one board.
// Layout: the board is the tall object, so it is at the back on the centre line. The two forms are at the two sides.
// Each link goes from a form to the board, because a form points at the list.
figures.board = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, s;
  if (phone) { W = 340; H = 234; ox = 170; oy = 172; d = 8.6; s = 0.75; } else { W = 700; H = 290; ox = 350; oy = 212; d = 12; s = 1; }
  var h = d / 2;
  var board = O.node(ox, oy, -h, h), c1 = O.node(ox, oy, -h, -h), c2 = O.node(ox, oy, h, h);
  var bo = { s: s, kind: 'lines' }, tk = { s: s * 1.1 };
  kids.push(O.floor(W, H, ox, oy));
  var zb = T.size('board', bo), zt = T.size('ticket', tk);
  // A form is tall and it hides the floor behind it: c1 at its side '+v', c2 at its side '-u'.
  var s1 = O.trim(c1, board, (zt.v + zt.u) * STEP + 3, zb.v * STEP + 14), s2 = O.trim(c2, board, (zt.u + zt.v) * STEP + 3, zb.u * STEP + 12);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front.
  kids.push(T.board(board[0], board[1], bo), T.ticket(c1[0], c1[1], tk), T.ticket(c2[0], c2[1], tk));
  var up = zb.h + 7 * (zb.u + zb.v) + 18, low = 7 * (zt.u + zt.v) + 22;
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, c1[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  kids.push(O.tag(board[0], board[1] - up, phone ? 'The one list' : 'The board: the one list', { tone: 'accent' }));
  if (phone) pair(c1[1] + low, 'The form: c1', 'The copy: c2'); else pair(c1[1] + low, 'The form: the cart c1', 'The copy: the cart c2');
  // 1 is the write through the copy, 2 is the read through the first form.
  var words = ['writes milk', 'reads milk'];
  [[s2, 1], [s1, 2]].forEach(function (mk) {
    var p = O.mid(mk[0], 0.46), left = mk[1] === 2;
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + (left ? 14 : -14), p[1] + 24, words[mk[1] - 1], { anchor: left ? 'start' : 'end' }));
  });
  var story = 'One board at the back has a shopping list. Two order forms stand in front of it, and each form points at the board. ' +
    'The left form is the cart c1, and the right form is its copy, the cart c2. 1: the copy c2 writes milk on the list of the board. ' +
    '2: the form c1 reads the same list, and finds milk.';
  var legend = ['The copy c2 writes milk on the list', 'c1 reads the same list, and finds milk'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
