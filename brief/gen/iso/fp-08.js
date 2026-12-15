// The isometric scene of fp-08. site/isofig.cjs runs this file and writes fp-08.json.

// Part 1: one board on the kitchen wall, one printed page, and a reader. From the lines of ReadOnly.
// The planner holds the mutable list and writes on the board. The reader has a read-only List: a view of the same board.
// The printed page is a copy, toList() or List.copyOf: the planner cannot change it later.
// The kit has no printed menu: the nearest object is the ticket, one slip on a stand.
// Layout: a rhombus. The board is at the back on the centre line, the page is at the front on the centre line,
// and the planner and the reader are a mirror pair at the left and the right.
figures.board = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 290; ox = 170; oy = 160; d = 8.6; k = 0.8; s = 0.72; } else { W = 700; H = 362; ox = 350; oy = 208; d = 13; k = 1.05; s = 1; }
  var h = d / 2;
  var plan = O.node(ox, oy, -h, -h), wall = O.node(ox, oy, -h, h), read = O.node(ox, oy, h, h), page = O.node(ox, oy, h, -h);
  var bd = { s: s }, tk = { s: s * (phone ? 1.05 : 1.2) };
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10, zb = T.size('board', bd), zp = T.size('ticket', tk);
  var s1 = O.trim(plan, wall, body, zb.u * STEP + 12), s2 = O.trim(read, wall, body, zb.v * STEP + (phone ? 22 : 30)),
    s3 = O.trim(plan, page, body, zp.u * STEP + 14), s4 = O.trim(read, page, body, zp.v * STEP + 14);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'reply', true), O.link(s3, 'call', true), O.link(s4, 'reply', true));
  // Objects, back to front.
  kids.push(T.board(wall[0], wall[1], bd));
  kids.push(T.person(plan[0], plan[1], 'person', k, { hat: 'cook', m: 'sky' }), T.person(read[0], read[1], 'person', k, { face: 'left', m: 'mint' }));
  kids.push(T.ticket(page[0], page[1], tk));
  var above = zb.h + 7 * (zb.u + zb.v) + (phone ? 12 : 14), low = 7 * (zp.u + zp.v) + 22, up = 80 * k + 15;
  kids.push(O.tag(wall[0], wall[1] - above, phone ? 'The board' : 'The board: one mutable list'));
  kids.push(O.tag(page[0], page[1] + low, phone ? 'A page: toList()' : 'The printed page: toList()', { tone: 'accent' }));
  kids.push(O.tag(plan[0], plan[1] - up, phone ? 'Planner' : 'The planner'), O.tag(read[0], read[1] - up, phone ? 'Menu' : 'The menu, a reader'));
  var words = [['writes', -1, -1], ['looks', 1, -1], ['prints one time', -1, 1], ['always the same', 1, 1]];
  [s1, s2, s3, s4].forEach(function (sg, i) {
    var p = O.mid(sg, phone ? 0.45 : [0.5, 0.5, 0.42, 0.42][i]), w = words[i];
    kids.push(O.step(p[0], p[1], i + 1, true));
    if (!phone) kids.push(O.note(p[0] + w[1] * 16, p[1] + (w[2] < 0 ? -8 : 24), w[0], { anchor: w[1] < 0 ? 'end' : 'start' }));
  });
  var story = 'A planner, a board on the wall, a printed page and a reader. 1: the planner writes a dish on the board. ' +
    '2: the reader looks at the board and sees each change, but cannot write. 3: the planner prints the list one time. ' +
    '4: the reader of the page sees the same list each time.';
  var legend = ['The planner writes on the board', 'A reader of the board sees each change', 'The planner prints the list one time', 'A reader of the page sees the same list'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
