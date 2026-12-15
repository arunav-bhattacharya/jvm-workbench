// The isometric scene of fp-04. site/isofig.cjs runs this file and writes fp-04.json.

// Part 3: a cook takes each cookie of the day, and the scale under the jar shows one number. From the lines of JarFold.
// The number on the scale is the accumulator, the cook is the step (the lambda), and the plate has the list.
// The kit has no jar and no kitchen scale: the nearest object is the register, a small machine with a number on a display.
// The kit has no cookies: the nearest object is the dish, a plate with food.
// Layout: the tall cook is at the back on the centre line, and the plate and the scale are at the two sides.
figures.jar = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 246; ox = 170; oy = 174; d = 8; k = 0.85; s = 0.75; } else { W = 700; H = 302; ox = 350; oy = 214; d = 11; k = 1.05; s = 1; }
  var h = d / 2;
  var cook = O.node(ox, oy, -h, h), plate = O.node(ox, oy, -h, -h), scale = O.node(ox, oy, h, h);
  var pl = { s: s }, sc = { s: s, m: 'mint', accent: true };
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10, zp = T.size('dish', pl), zs = T.size('register', sc);
  var s1 = O.trim(plate, cook, zp.v * STEP + 12, body), s2 = O.trim(cook, scale, body, zs.u * STEP + 25);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front.
  kids.push(T.person(cook[0], cook[1], 'person', k, { hat: 'cook', m: 'sky' }));
  kids.push(T.dish(plate[0], plate[1], pl), T.register(scale[0], scale[1], sc));
  var up = 80 * k + 30, lowP = 7 * (zp.u + zp.v) + 20, lowS = 7 * (zs.u + zs.v) + 20, low = Math.max(lowP, lowS);
  kids.push(O.tag(cook[0], cook[1] - up, phone ? 'The step' : 'The cook: the step'));
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, plate[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end', tone: 'accent' }));
  }
  if (phone) pair(plate[1] + low, 'The cookies', 'One number'); else pair(plate[1] + low, 'Five cookies: the list', 'The scale: one number');
  [[s1, 1], [s2, 2]].forEach(function (mk) { var p = O.mid(mk[0], 0.42); kids.push(O.step(p[0], p[1], mk[1], true)); });
  if (!phone) kids.push(O.note(ox, oy - 2, 'golden: add its grams', { anchor: 'middle' }), O.note(ox, oy + 16, 'raw or burnt: add nothing', { anchor: 'middle' }));
  var story = 'A cook takes the cookies of the day from a plate, one at a time. A jar is on a scale, and the scale shows one number. ' +
    '1: the cook takes the next cookie. 2: a golden cookie goes into the jar, and the number grows. A raw or burnt cookie adds nothing. ' +
    'The number on the scale is the only thing that goes from one cookie to the next.';
  var legend = ['The cook takes the next cookie', 'Golden: add its grams. Raw or burnt: add nothing'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
