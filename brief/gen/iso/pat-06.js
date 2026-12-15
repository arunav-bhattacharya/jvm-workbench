// The isometric scene of pat-06. site/isofig.cjs runs this file and writes pat-06.json.

// Part 6: one shared box, and two orders that point at it. From SharedBoxDemo.
// The box on the table has only what is the same for each order. The name and the address are on the order slips.
// Layout: the table with the box is at the back on the center line. The two order slips are a mirror pair in front of it,
// and each link runs from a slip to the table along one axis of the floor.
figures.shared = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, a, s;
  if (phone) { W = 340; H = 204; ox = 170; oy = 82; a = 8.2; s = 0.78; } else { W = 700; H = 254; ox = 350; oy = 104; a = 11.6; s = 1.15; }
  var box = O.node(ox, oy, 0, 0), ana = O.node(ox, oy, 0, -a), ben = O.node(ox, oy, a, 0);
  var top = { s: s, len: 2.6, dep: 2.6 }, slip = { s: s }, mirror = { s: s, flip: true };
  var zt = T.size('table', top), zp = T.size('parcel', slip), zs = T.size('ticket', slip);
  kids.push(O.floor(W, H, ox, oy + (phone ? 20 : 30)));
  // The card of a slip goes 13 px to the side of its stand, so a link starts about 12 px from the card.
  var start = (13 * s + 12) / 0.894;
  var s1 = O.trim(ana, box, start, zt.v * STEP + 12), s2 = O.trim(ben, box, start, zt.u * STEP + 12);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  kids.push(T.table(box[0], box[1], top), T.parcel(box[0], box[1] - zt.h, { s: s * 0.95, m: 'lilac' }));
  kids.push(T.ticket(ana[0], ana[1], slip), T.ticket(ben[0], ben[1], mirror));
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, ana[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  var up = zt.h + zp.h + 7 * (zp.u + zp.v) + 18, low = 7 * (zs.u + zs.v) + 22;
  kids.push(O.tag(box[0], box[1] - up, phone ? 'One box: bread, jam, tea' : 'One shared box: bread, jam, tea', { tone: 'accent' }));
  pair(ana[1] + low, phone ? 'Ana: 1 box' : 'Ana: 12 Mill Lane, 1 box', phone ? 'Ben: 2 boxes' : 'Ben: 3 Harbour Road, 2 boxes');
  var story = 'One breakfast box is on a table. It has bread, jam and tea. Two order slips are in front of the table, and each slip points at the same box. ' +
    'The slip of Ana has her name, Mill Lane and 1 box. The slip of Ben has his name, Harbour Road and 2 boxes. The box has no name on it.';
  return { svg: O.svg(W, H, story, kids), legend: null };
};
