// The isometric scene of fp-06. site/isofig.cjs runs this file and writes fp-06.json.

// Part 1: one dish, two cooks, and the pass where the next step of the chain waits. From the lines of ScopeReturns.
// The dish is the value (the recipe for pancakes), each cook runs the same block (servings * 2), and the pass gets
// the value of the full expression: the same dish from apply and also, or only the answer 8 from let, run and with.
// The kit has no kitchen pass: the nearest object is the table. The dish with pancakes is the dish, and the
// answer 8 is the ticket, a slip of paper.
// Layout: a rhombus. The pass is at the back on the centre line, the dish is at the front on the centre line, and the
// two cooks are a mirror pair at the left and the right.
figures.pass = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 254; ox = 170; oy = 132; d = 8; k = 0.8; s = 0.75; } else { W = 700; H = 336; ox = 350; oy = 178; d = 12.5; k = 1.05; s = 1; }
  var h = d / 2;
  var pass = O.node(ox, oy, -h, h), dish = O.node(ox, oy, h, -h), a = O.node(ox, oy, -h, -h), b = O.node(ox, oy, h, h);
  var tb = { s: s, len: 3, dep: 3, m: 'stone' }, pl = { s: s };
  kids.push(O.floor(W, H, ox, oy));
  var zt = T.size('table', tb), zd = T.size('dish', pl), body = 15 * k + 10;
  var out = (zd.u + Math.min(zd.v, zd.h / 14)) * STEP + 10, top = zt.u * STEP + 14;
  var s1 = O.trim(dish, a, out, body), s2 = O.trim(a, pass, body, top), s3 = O.trim(dish, b, out, body), s4 = O.trim(b, pass, body, top);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true), O.link(s3, 'call', true), O.link(s4, 'reply', true));
  // Objects, back to front.
  kids.push(T.table(pass[0], pass[1], tb), T.dish(pass[0] - 17 * s, pass[1] - zt.h, { s: s * 0.55 }), T.ticket(pass[0] + 18 * s, pass[1] - zt.h + 1, { s: s * 0.6 }));
  kids.push(T.person(a[0], a[1], 'person', k, { hat: 'cook', m: 'sky' }), T.person(b[0], b[1], 'person', k, { face: 'left', hat: 'cook', m: 'sky' }));
  kids.push(T.dish(dish[0], dish[1], pl));
  var up = 80 * k + 15, above = zt.h + 7 * (zt.u + zt.v) + (phone ? 21 : 24), low = 7 * (zd.u + zd.v) + 20;
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, a[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  pair(a[1] - up, phone ? 'apply, also' : 'The cook of apply and also', phone ? 'let, run, with' : 'The cook of let, run and with');
  kids.push(O.tag(pass[0], pass[1] - above, phone ? 'What you get' : 'The pass: what you get back', { tone: 'accent' }));
  kids.push(O.tag(dish[0], dish[1] + low, phone ? 'The value' : 'The pancakes: the value'));
  var words = [['does the work', -1], ['the dish', -1], ['does the work', 1], ['the answer', 1]];
  [s1, s2, s3, s4].forEach(function (sg, i) {
    var p = O.mid(sg, 0.42), low = i % 2 === 0;
    kids.push(O.step(p[0], p[1], [1, 2, 1, 3][i], true));
    if (!phone && low) kids.push(O.note(p[0] + words[i][1] * 16, p[1] + 20, words[i][0], { anchor: words[i][1] < 0 ? 'end' : 'start' }));
    if (!phone && !low) kids.push(O.note(p[0] - words[i][1] * 14, p[1] + 22, words[i][0], { anchor: words[i][1] < 0 ? 'start' : 'end' }));
  });
  var story = 'One dish of pancakes goes to a cook. 1: the cook does the work of the block, servings times 2. ' +
    '2: the cook of apply and also brings the same dish to the pass, and the answer is gone. ' +
    '3: the cook of let, run and with brings only the answer, 8, to the pass.';
  var legend = ['The cook does the work of the block', 'The same dish comes back', 'Only the answer comes back: 8'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
