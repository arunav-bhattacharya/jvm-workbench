// The isometric scene of fp-07. site/isofig.cjs runs this file and writes fp-07.json.

// Part 2: the kitchen line of OutcomeDemo, with a side door for a failed dough. From the lines of Outcome.
// The cook is the step `mix`, the oven is the step `bake`, the slip of paper is Err, and the table is the end of the
// chain, where the caller reads the result.
// The kit has no side door in a line and no bowl of dough: the way past the oven is a dashed link.
// Layout: a rhombus. The oven is at the back on the centre line, the note is at the front on the centre line,
// and the cook and the table are at the two sides.
figures.line = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 284; ox = 170; oy = 156; d = 8.6; k = 0.8; s = 0.72; } else { W = 700; H = 358; ox = 350; oy = 204; d = 13; k = 1.05; s = 1; }
  var h = d / 2;
  var cook = O.node(ox, oy, -h, -h), oven = O.node(ox, oy, -h, h), end = O.node(ox, oy, h, h), note = O.node(ox, oy, h, -h);
  var ov = { s: s }, tb = { s: s, len: 2.6, dep: 2.6, m: 'stone' }, tk = { s: s * (phone ? 1.05 : 1.2) };
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10, zo = T.size('oven', ov), zt = T.size('table', tb), zn = T.size('ticket', tk);
  var s1 = O.trim(cook, oven, body, zo.u * STEP + 12), s2 = O.trim(oven, end, zo.v * STEP + 12, zt.u * STEP + (phone ? 24 : 32)),
    s3 = O.trim(cook, note, body, zn.u * STEP + 14), s4 = O.trim(note, end, zn.v * STEP + 14, zt.v * STEP + 14);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true), O.link(s3, 'reply', true), O.link(s4, 'reply', true));
  // Objects, back to front.
  kids.push(T.oven(oven[0], oven[1], ov));
  kids.push(T.person(cook[0], cook[1], 'person', k, { hat: 'cook', m: 'sky' }), T.table(end[0], end[1], tb));
  kids.push(T.loaf(end[0], end[1] - zt.h, { s: s * 0.8 }));
  kids.push(T.ticket(note[0], note[1], tk));
  var above = zo.h + 7 * (zo.u + zo.v) + (phone ? 16 : 18), low = 7 * (zn.u + zn.v) + 22;
  kids.push(O.tag(oven[0], oven[1] - above, phone ? 'bake' : 'The oven: bake'));
  kids.push(O.tag(note[0], note[1] + low, phone ? 'The note: Err' : 'The note: Err(BowlTooSmall)', { tone: 'accent' }));
  kids.push(O.tag(cook[0], cook[1] - 80 * k - 15, phone ? 'mix' : 'The cook: mix'));
  kids.push(O.tag(end[0], cook[1] - 80 * k - 15, phone ? 'The end' : 'The end: you read it'));
  var words = [['dough', -1, -1], ['loaf', 1, -1], ['too much flour', -1, 1], ['past the oven', 1, 1]];
  [s1, s2, s3, s4].forEach(function (sg, i) {
    var p = O.mid(sg, phone ? 0.45 : [0.5, 0.42, 0.42, 0.5][i]), w = words[i];
    kids.push(O.step(p[0], p[1], i + 1, true));
    if (!phone) kids.push(O.note(p[0] + w[1] * 16, p[1] + (w[2] < 0 ? -8 : 24), w[0], { anchor: w[1] < 0 ? 'end' : 'start' }));
  });
  var story = 'A kitchen line with two ways. 1: a good dough goes from the cook to the oven. 2: the loaf goes to the table at the end. ' +
    '3: for too much flour, the cook writes a note and no dough goes on. 4: the note goes past the oven to the same table.';
  var legend = ['A good dough goes to the oven', 'The loaf goes to the end', 'Too much flour: the cook writes a note', 'The note goes past the oven'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
