// The isometric scene of flow-08. site/isofig.cjs runs this file and writes flow-08.json.

// Part 1: the way of one reading through a callbackFlow.
// From ProbeBridge: with no registration the reading went nowhere, and after `awaitRegistered()` the collector got it.
// The picture of the lesson ("Picture it"): a wireless probe is in the roast, in the oven. A waiter opens a hatch with
// a shelf. The probe puts each reading on the shelf, and the diary keeper takes the readings at her own pace.
// Layout: a V. The oven and the diary keeper are a mirror pair at the back, at the left and the right. The hatch is in
// front of them on the centre line, because each reading goes through it: node (u, v) mirrors node (-v, -u).
figures.hatch = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 244; ox = 170; oy = 110; d = 9; k = 0.74; s = 0.66; } else { W = 700; H = 300; ox = 350; oy = 132; d = 14; k = 0.95; s = 0.95; }
  var h = d / 2;
  var oven = O.node(ox, oy, -h, -h), hatch = O.node(ox, oy, h, -h), diary = O.node(ox, oy, h, h);
  var desk = { s: s, len: 1.9, dep: 1.9 }, shelf = { s: s * 1.1, len: 2.2, dep: 2.2 }, heat = { s: s * 0.95, lit: true };
  // The px from the centre of an object to a point `gap` px outside its outline, along one grid axis.
  // From a back side ('-u', '+v') the object hides the floor behind it, but only as far as its side edge or its top edge.
  function cut(name, opts, side, gap) {
    var z = T.size(name, opts), onU = side.charAt(1) === 'u', along = onU ? z.u : z.v, other = onU ? z.v : z.u;
    var back = side === '-u' || side === '+v';
    return (along + (back ? Math.min(other, z.h / 14) : 0)) * STEP + gap;
  }
  kids.push(O.floor(W, H, ox, oy));
  var s1 = O.trim(oven, hatch, cut('oven', heat, '+u', 10), cut('counter', shelf, '-u', 12));
  var s2 = O.trim(hatch, diary, cut('counter', shelf, '+v', 12), cut('counter', desk, '-v', 10));
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front. A person stands one step behind an object.
  var back = 15.4 * s, zd = T.size('counter', desk), zs = T.size('counter', shelf), zo = T.size('oven', heat);
  kids.push(T.oven(oven[0], oven[1], heat));
  kids.push(T.person(diary[0], diary[1] - back, 'person', k, { m: 'lilac', face: 'left' }), T.counter(diary[0], diary[1], desk), T.book(diary[0], diary[1] - zd.h, { s: s * 0.7 }));
  kids.push(T.person(hatch[0], hatch[1] - back * 1.15, 'person', k, { m: 'sky' }), T.counter(hatch[0], hatch[1], shelf), T.tray(hatch[0], hatch[1] - zs.h, { s: s * 0.62 }));
  // Tags: above the oven and the diary keeper, and below the hatch. The accent is the tag of the shelf.
  var upO = zo.h + 7 * (zo.u + zo.v) / 2 + 26, upD = back + 64 * k + 22, up = Math.max(upO, upD), under = 7 * (zs.u + zs.v) + 22;
  if (phone) {
    kids.push(O.tag(8, oven[1] - up, 'Probe: calls', { anchor: 'start' }), O.tag(W - 8, diary[1] - up, 'Diary: collects', { anchor: 'end' }));
    kids.push(O.tag(hatch[0], hatch[1] + under, 'The hatch: 64 places', { tone: 'accent' }));
  } else {
    kids.push(O.tag(oven[0], oven[1] - up, 'The probe: calls the listener'), O.tag(diary[0], diary[1] - up, 'The diary keeper: collects'));
    kids.push(O.tag(hatch[0], hatch[1] + under, 'The hatch: a listener, and a shelf with 64 places', { tone: 'accent' }));
  }
  var words = ['trySend', 'receive'];
  [[s1, 1, -14, 22, 'end', 0.47], [s2, 2, 14, 22, 'start', 0.53]].forEach(function (mk) {
    var p = O.mid(mk[0], mk[5]);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + mk[2], p[1] + mk[3], words[mk[1] - 1], { anchor: mk[4] }));
  });
  var story = 'A probe in an oven, a hatch with a waiter, and a diary keeper. This is a callbackFlow. ' +
    'The hatch is the listener and the channel, a shelf with 64 places. ' +
    '1: the probe puts each reading on the shelf with trySend, and does not wait. 2: the diary keeper takes each reading from the shelf at her own pace. ' +
    'The waiter opens the hatch only when the coroutine of the callbackFlow runs. A reading before that time goes nowhere.';
  var legend = ['The probe puts a reading on the shelf with trySend, and does not wait', 'The diary keeper takes each reading at her own pace'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
