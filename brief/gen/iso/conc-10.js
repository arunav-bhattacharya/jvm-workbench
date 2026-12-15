// The isometric scene of conc-10. site/isofig.cjs runs this file and writes conc-10.json.

// Part 5: a semaphore with 5 permits in front of the card service of a bank. From the snippet check() and from SemaphoreDemo.
// Layout: an arch. The rack with the 5 permits is at the back on the centre line. The callers and the bank are a mirror pair
// in front of it, at the left and the right. So each call comes to the rack first, and the bank is behind it on the path.
figures.permits = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, h, k, s;
  if (phone) { W = 340; H = 214; ox = 170; oy = 148; h = 4.1; k = 0.72; s = 0.8; } else { W = 700; H = 284; ox = 350; oy = 216; h = 7; k = 0.95; s = 1.15; }
  var rackAt = O.node(ox, oy, -h, h), calls = O.node(ox, oy, -h, -h), bankAt = O.node(ox, oy, h, h);
  var rack = { s: s, n: 5, slots: 5, kind: 'token' }, bank = { s: s * 0.85, len: 3.4, dep: 2 };
  kids.push(O.floor(W, H, ox, oy));
  // Links: the cut at an end is half of the object along the link and 11 px.
  var people = (phone ? 1.5 : 1.75) * STEP + 12;
  var s1 = O.trim(calls, rackAt, people, 0.9 * s * STEP + 10);
  var z = T.size('counter', bank), zr = T.size('hook', rack);
  var gap = phone ? 0 : 6;   // half of the distance between the two links of one arm. A phone has no room for link 3, so its legend says it.
  var arm = O.trim(rackAt, bankAt, 0.9 * s * STEP + 10, (z.u + Math.min(z.v, z.h / 14)) * STEP + 8);
  var s2 = O.shift(arm, -gap), s3 = O.shift([arm[1], arm[0]], -gap);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  if (!phone) kids.push(O.link(s3, 'reply', true));
  kids.push(T.hook(rackAt[0], rackAt[1], rack));
  // Two callers stand for the twenty. A clerk behind a counter is the bank.
  [-1, 1].forEach(function (d) { kids.push(T.person(calls[0] + d * 20 * k, calls[1], 'person', k, { m: 'sky' })); });
  kids.push(T.person(bankAt[0] + 17 * k, bankAt[1] - 12 * k, 'person', k, { face: 'left', m: 'mint' }), T.counter(bankAt[0], bankAt[1], bank));
  var up = zr.h + 7 * (zr.u + zr.v) + 14, low = phone ? 34 : 42;
  kids.push(O.tag(rackAt[0], rackAt[1] - up, phone ? '5 permits' : 'Semaphore: 5 permits', { tone: 'accent' }));
  kids.push(O.tag(calls[0], calls[1] + low, phone ? '20 callers' : '20 callers, some wait'), O.tag(bankAt[0], bankAt[1] + low, phone ? 'The bank' : 'Bank: 5 calls at most'));
  var words = ['acquire(): take a permit', 'the call to the bank', 'release(): give it back'];
  [[s1, 1, 0.45], [s2, 2, phone ? 0.45 : 0.3], [s3, 3, 0.32]].slice(0, phone ? 2 : 3).forEach(function (m) {
    var p = O.mid(m[0], m[2]);
    kids.push(O.step(p[0], p[1], m[1], true));
    if (!phone) kids.push(m[1] === 1 ? O.note(p[0] - 10, p[1] - 22, words[0], { anchor: 'end' }) : m[1] === 2 ? O.note(p[0] + 16, p[1] - 8, words[1]) : O.note(p[0] - 14, p[1] + 20, words[2], { anchor: 'end' }));
  });
  var story = 'A rack with 5 permits stands between twenty callers and a bank. 1: a caller takes a permit with acquire, or it waits in front of the rack while no permit is free. ' +
    '2: the caller with a permit makes its call to the bank. 3: after the call, release gives the permit back to the rack. So the bank gets 5 calls at most at one time.';
  return { svg: O.svg(W, H, story, kids), legend: phone ? [words[0] + ', or wait', 'call the bank, then release() gives it back'].map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
