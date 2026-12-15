// The isometric scene of co-09. site/isofig.cjs runs this file and writes co-09.json.

// Part 1: a channel with a capacity of 2 between a sender and a receiver. From the line "capacity 2" of ChannelCapacities.
// The picture of the lesson: a cook puts plates on the shelf of a hatch, and a helper carries each plate to the table.
figures.hatch = function (phone) {
  var kids = [], T = O.things, W, H, ox, oy, n, m, k, s;
  if (phone) { W = 340; H = 262; ox = 170; oy = 172; n = 8; m = 3; k = 0.8; s = 0.62; } else { W = 700; H = 312; ox = 350; oy = 232; n = 12; m = 7; k = 1; s = 1; }
  // The hatch is on the centre line. Node (u, v) mirrors node (-v, -u): the cook mirrors the helper, and the two small tables mirror each other.
  var hatch = O.node(ox, oy, 0, 0), cook = O.node(ox, oy, -n, 0), helper = O.node(ox, oy, 0, n);
  // Phone: the two tables are nearer to the centre line and lower, so that the links have room.
  var side = phone ? O.node(ox, oy, -6.2, -3.8) : O.node(ox, oy, -n, -m), table = phone ? O.node(ox, oy, 3.8, 6.2) : O.node(ox, oy, m, n);
  var shelf = { s: s, m: 'lilac', len: phone ? 4 : 4.4, dep: 2 }, desk = { s: s * 0.9, len: 3.4, dep: 2 }, plate = { s: s * 0.5 };
  kids.push(O.floor(W, H, ox, oy));
  // An arrow stops 8 px before an object. A person hides 15 * k px, and a tall object hides the floor behind it.
  var body = 15 * k + 8;
  // The cut is the px to a point 12 px outside the outline of the hatch, on the line of the link. The hatch hides the floor
  // behind it only as far as its side edge or its top edge. The outline is at an angle to the link, so the nearest point is 10 px away.
  var zs = T.size('counter', shelf), STEP = 15.65;
  var endU = (zs.u + Math.min(zs.v, zs.h / 14)) * STEP + 12, endV = (zs.v + Math.min(zs.u, zs.h / 14)) * STEP + 12;
  var s1 = O.trim(cook, hatch, body, endU), s2 = O.trim(hatch, helper, endV, body);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front. Plates 2 and 3 wait on the shelf of the hatch. Plates 4 and 5 wait with the cook. Plate 1 is on the table.
  kids.push(T.person(cook[0], cook[1], 'person', k, { hat: 'cook', m: 'mint' }), T.person(helper[0], helper[1], 'person', k, { face: 'left', m: 'mint' }));
  kids.push(T.table(side[0], side[1], desk), T.table(table[0], table[1], { s: desk.s, len: desk.len, dep: desk.dep, flip: true }));
  var top = 24 * desk.s, d = 11.5 * desk.s;
  kids.push(T.dish(side[0] - d, side[1] - d / 2 - top, plate), T.dish(side[0] + d, side[1] + d / 2 - top, plate), T.dish(table[0], table[1] - top, plate));
  kids.push(T.counter(hatch[0], hatch[1], shelf));
  [-1, 1].forEach(function (i) { kids.push(T.dish(hatch[0] + 14 * s * i, hatch[1] + 7 * s * i - 26 * s, plate)); });
  // Tags: the two persons are the upper objects, with their tags above them. The three lower objects have their tags below.
  var up = 80 * k + 14, low = 32 * s + 10, lowest = 7 * s * 3.5 + 18;
  if (phone) {
    kids.push(O.tag(8, cook[1] - up, 'Cook: sender', { anchor: 'start' }), O.tag(W - 8, helper[1] - up, 'Helper: receiver', { anchor: 'end' }));
    kids.push(O.tag(8, side[1] + low, 'Plates 4, 5 wait', { anchor: 'start', tone: 'accent' }), O.tag(W - 8, table[1] + low, 'Plate 1', { anchor: 'end' }));
    kids.push(O.tag(hatch[0], hatch[1] + lowest + 22, 'Hatch, 2 places: Channel(2)'));
  } else {
    kids.push(O.tag(cook[0], cook[1] - up, 'Cook: the sender'), O.tag(helper[0], helper[1] - up, 'Helper: the receiver'));
    kids.push(O.tag(8, side[1] + low, 'Plates 4 and 5: the cook waits', { anchor: 'start', tone: 'accent' }), O.tag(W - 8, table[1] + low, 'Plate 1: on the table', { anchor: 'end' }));
    kids.push(O.tag(hatch[0], hatch[1] + lowest, 'Hatch with 2 places: Channel(2)'));
  }
  // Step marks in the order of the events. In the wide drawing each mark has its words beside it, on the open side of the link.
  var words = ['3 sends at 0 ms', '100 ms a plate'];
  [[s1, 1, -15, 19, 'end'], [s2, 2, 15, 19, 'start']].forEach(function (mk) {
    var p = O.mid(mk[0], phone ? 0.42 : 0.5);   // phone: a mark is nearer to the start of its link, so that the arrowhead has room
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + mk[2], p[1] + mk[3], words[mk[1] - 1], { anchor: mk[4] }));
  });
  var story = 'A cook puts five plates through a hatch with two places, and a helper carries each plate to the table in 100 milliseconds. ' +
    '1: the first three sends return at 0 milliseconds: plate 1 goes to the helper, and plates 2 and 3 wait on the shelf of the hatch. ' +
    '2: the helper takes one plate each 100 milliseconds. Plates 4 and 5 wait with the cook: these two sends return at 110 and 220 milliseconds.';
  var legend = ['Sends 1 to 3 return at 0 ms', 'The helper takes one plate each 100 ms'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
