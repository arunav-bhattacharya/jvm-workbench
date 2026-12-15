// The isometric scene of flow-07. site/isofig.cjs runs this file and writes flow-07.json.

// Part 1: one buffer for all subscribers, with the positions of a fast one and a slow one.
// From FastAndSlow with DROP_LATEST and 2 places: the waiter and the diary keeper each got [1, 2, 3].
// The picture of the lesson ("Picture it"): the cook rings the house bell and writes each announcement on one slate
// with two lines. The waiter reads each line at once. The diary keeper copies line 1 into a book and still needs 2 and 3.
// Layout: a triangle. The slate with the cook behind it is at the back on the centre line, and the two listeners are
// a mirror pair in front of it at the left and the right: node (u, v) mirrors node (-v, -u).
figures.slate = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 246; ox = 170; oy = 184; d = 9; k = 0.74; s = 0.66; } else { W = 700; H = 312; ox = 350; oy = 238; d = 14; k = 0.95; s = 0.95; }
  var h = d / 2;
  var slate = O.node(ox, oy, -h, h), left = O.node(ox, oy, -h, -h), right = O.node(ox, oy, h, h);
  var desk = { s: s, len: 1.9, dep: 1.9 }, wall = { s: s * 1.15, kind: 'slips', n: 2 };
  // The px from the centre of an object to a point `gap` px outside its outline, along one grid axis.
  // From a back side ('-u', '+v') the object hides the floor behind it, but only as far as its side edge or its top edge.
  function cut(name, opts, side, gap) {
    var z = T.size(name, opts), onU = side.charAt(1) === 'u', along = onU ? z.u : z.v, other = onU ? z.v : z.u;
    var back = side === '-u' || side === '+v';
    return (along + (back ? Math.min(other, z.h / 14) : 0)) * STEP + gap;
  }
  kids.push(O.floor(W, H, ox, oy));
  var s1 = O.trim(slate, left, cut('board', wall, '-v', 12), cut('counter', desk, '+v', 11));
  var s2 = O.trim(slate, right, cut('board', wall, '+u', 9), cut('counter', desk, '-u', 11));
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front. A person stands one step behind an object.
  var back = 15.4 * s, zd = T.size('counter', desk);
  kids.push(T.person(slate[0], slate[1] - back * 1.9, 'person', k, { hat: 'cook', m: 'mint' }), T.board(slate[0], slate[1], wall));
  kids.push(T.person(left[0], left[1] - back, 'person', k, { m: 'sky' }), T.counter(left[0], left[1], desk), T.dish(left[0], left[1] - zd.h, { s: s * 0.5 }));
  kids.push(T.person(right[0], right[1] - back, 'person', k, { m: 'lilac', face: 'left' }), T.counter(right[0], right[1], desk), T.book(right[0], right[1] - zd.h, { s: s * 0.7 }));
  // Tags: above the slate, and below the two listeners. The accent is the tag of the slate, the one shared buffer.
  var up = back * 1.9 + 78 * k + 18, under = 7 * (zd.u + zd.v) + 22;
  kids.push(O.tag(slate[0], slate[1] - up, phone ? 'One slate: 2 and 3' : 'One slate with 2 lines for all listeners: 2 and 3', { tone: 'accent' }));
  // Announcement 4 is beside the cook, with no line on the slate for it.
  kids.push(O.tag(slate[0] + (phone ? 44 : 62), slate[1] - back * 1.9 - (phone ? 34 : 44), phone ? '4: no place' : 'Announcement 4: no place', { anchor: 'start' }));
  if (phone) {
    kids.push(O.tag(8, left[1] + under, 'Waiter: fast', { anchor: 'start' }), O.tag(W - 8, right[1] + under, 'Diary: slow', { anchor: 'end' }));
  } else {
    kids.push(O.tag(left[0], left[1] + under, 'Waiter: fast, has read 1, 2, 3'), O.tag(right[0], right[1] + under, 'Diary keeper: slow, copies 1'));
  }
  var words = ['has read', 'still needs'];
  [[s1, 1, 14, 20, 'start'], [s2, 2, -14, 20, 'end']].forEach(function (mk) {
    var p = O.mid(mk[0], 0.42);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + mk[2], p[1] + mk[3], words[mk[1] - 1], { anchor: mk[4] }));
  });
  var story = 'One slate with two lines, and two listeners. This is a MutableSharedFlow with two places in its buffer. ' +
    'The cook writes each announcement on the slate. The lines now hold announcements 2 and 3. ' +
    '1: the waiter is fast, and has read 2 and 3. 2: the diary keeper is slow: the diary keeper copies announcement 1 into a book, and still needs 2 and 3. ' +
    'So the two lines are full for all listeners, and announcement 4 has no place.';
  var legend = ['The waiter has read 2 and 3, but the lines stay', 'The diary keeper still needs 2 and 3: announcement 4 has no place'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
