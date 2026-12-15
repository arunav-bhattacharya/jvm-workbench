// The isometric scene of mem-07. site/isofig.cjs runs this file and writes mem-07.json.

// Part 2: what one map keeps alive. From LeakDemo and LeakPathDemo.
// The picture of the lesson: a noticeboard in the warehouse has two lists. One list leads to a cabinet with 20,000 notes,
// and each note leads to a box. The other list leads to one small box, and the 20,000 boxes have a note to it too.
// Layout: a rhombus. The tall board is at the back on the center line. The cabinet and the small box are at the left and
// the right. The pile of boxes is at the front on the center line. Take the cabinet away: the pile goes, the small box stays.
figures.holder = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, h, s;
  if (phone) { W = 340; H = 278; ox = 170; oy = 152; h = 4.3; s = 0.74; } else { W = 700; H = 348; ox = 350; oy = 196; h = 6; s = 1.05; }
  var board = O.node(ox, oy, -h, h), map = O.node(ox, oy, -h, -h), str = O.node(ox, oy, h, h), pile = O.node(ox, oy, h, -h);
  var bd = { s: s, kind: 'slips', n: 3, m: 'butter' }, cb = { s: s * 0.85, m: 'lilac' }, px = { s: s * 0.8 }, small = { s: s * 0.62, m: 'stone' };
  var zb = T.size('board', bd), zc = T.size('cabinet', cb), zp = T.size('parcel', px), zs = T.size('parcel', small);
  kids.push(O.floor(W, H, ox, oy));
  // The pile is three boxes: two on the floor and one on top. Its half-size along each side is about 2 boxes.
  var side = zp.u * 2.1 * STEP + 8, hide = function (z) { return (z.v + z.h / 28) * STEP + 10; };
  var s1 = O.trim(board, map, zb.v * STEP + 12, hide(zc));
  var s2 = O.trim(map, pile, zc.u * STEP + 10, side + zp.h * 0.7);
  var s3 = O.trim(board, str, zb.u * STEP + 10, hide(zs));
  var s4 = O.trim(pile, str, side + zp.h * 0.7, zs.v * STEP + 10);
  kids.push(O.link(s1, 'call', false), O.link(s2, 'call', false), O.link(s3, 'call', false), O.link(s4, 'call', false));
  kids.push(T.board(board[0], board[1], bd), T.cabinet(map[0], map[1], cb), T.parcel(str[0], str[1], small));
  var dx = 14 * zp.u * 1.06;
  kids.push(T.parcel(pile[0] - dx, pile[1], px), T.parcel(pile[0] + dx, pile[1], px), T.parcel(pile[0], pile[1] - zp.h + 1, px));
  var above = zb.h + 7 * (zb.u + zb.v) + 17, under = 7 * (zc.u + zc.v) + 18;
  kids.push(O.tag(board[0], board[1] - above, phone ? 'Board: static fields' : 'Noticeboard: two static fields'));
  // The names of the pair are at the outer sides, so no name is on a link.
  if (phone) kids.push(O.tag(map[0] - 8, map[1] + under, 'Map'), O.tag(str[0] + 8, str[1] + under, 'String'));
  else kids.push(O.tag(map[0] - 46, map[1] - 14, 'The map', { anchor: 'end' }), O.tag(str[0] + 46, str[1] - 4, 'Shared string', { anchor: 'start' }));
  kids.push(O.tag(pile[0], pile[1] + 7 * 2 * zp.u + 24, phone ? 'Goes with the map: 44.6 MB' : '20,000 thumbnails: 44.6 MB go with the map', { tone: 'accent' }));
  var story = 'A noticeboard with two static fields is at the back. One field has an arrow to the map at the left, and the map has an arrow to a pile of 20,000 thumbnails at the front. ' +
    'The other field has an arrow to one shared string at the right, and the thumbnails have an arrow to it too. ' +
    'If the map goes away, the thumbnails go with it: 44.6 MB. The string stays, because the second field still leads to it.';
  return { svg: O.svg(W, H, story, kids), legend: null };
};
