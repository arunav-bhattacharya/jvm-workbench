// The isometric scene of fp-05. site/isofig.cjs runs this file and writes fp-05.json.

// Part 2: two helpers, one plate of cookies and one lunchbox. From the lines of OrderDemo.
// Each helper is one step of the chain (your lambda), the plate has the list, and the lunchbox is take(2).
// The dashed link is the request: the lunchbox asks for the next cookie only when it is not full.
// The kit has no lunchbox: the nearest object is the parcel, a box with tape. The plate with cookies is the dish.
// Layout: a rhombus. Helper 1 is at the back on the centre line, the lunchbox is at the front on the centre line,
// and the plate and helper 2 are at the two sides.
figures.line = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 284; ox = 170; oy = 152; d = 8.6; k = 0.8; s = 0.72; } else { W = 700; H = 358; ox = 350; oy = 206; d = 13; k = 1.05; s = 1; }
  var h = d / 2;
  var plate = O.node(ox, oy, -h, -h), one = O.node(ox, oy, -h, h), two = O.node(ox, oy, h, h), box = O.node(ox, oy, h, -h);
  var pl = { s: s }, bx = { s: s * (phone ? 1 : 1.25), m: 'stone' };
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10, zp = T.size('dish', pl), zb = T.size('parcel', bx);
  var back = (zb.v + Math.min(zb.u, zb.h / 14)) * STEP + 11;
  var s1 = O.trim(plate, one, zp.v * STEP + 12, body), s2 = O.trim(one, two, body, body),
    s3 = O.trim(two, box, body, back), s4 = O.trim(box, plate, back, zp.u * STEP + 12);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true), O.link(s3, 'call', true), O.link(s4, 'reply', true));
  // Objects, back to front.
  kids.push(T.person(one[0], one[1], 'person', k, { hat: 'cook', m: 'sky' }));
  kids.push(T.dish(plate[0], plate[1], pl), T.person(two[0], two[1], 'person', k, { face: 'left', hat: 'cook', m: 'sky' }));
  kids.push(T.parcel(box[0], box[1], bx));
  var up = 80 * k + 15, low = 7 * (zp.u + zp.v) + (phone ? 31 : 24), lowB = 7 * (zb.u + zb.v) + 20;
  kids.push(O.tag(one[0], one[1] - up, phone ? 'Helper 1: filter' : 'Helper 1, the filter: is it golden?'));
  kids.push(O.tag(box[0], box[1] + lowB, phone ? 'Lunchbox: take(2)' : 'The lunchbox for two: take(2)', { tone: 'accent' }));
  // The tags of the plate and of helper 2 are a mirror pair, on the outer side of the two lower links.
  var inner = phone ? 38 : 40;
  kids.push(O.tag(plate[0] + inner, plate[1] + low, phone ? '5 cookies' : 'Five cookies: the list', { anchor: 'end' }),
    O.tag(two[0] - inner, two[1] + low, phone ? '2: map' : 'Helper 2, the map: grams', { anchor: 'start' }));
  var words = [['the next cookie', -1, -1], ['if it is golden', 1, -1], ['its grams go in', 1, 1], ['not full: ask for one more', -1, 1]];
  [s1, s2, s3, s4].forEach(function (sg, i) {
    var p = O.mid(sg, phone ? [0.5, 0.42, 0.48, 0.42][i] : [0.68, 0.28, 0.62, 0.36][i]), w = words[i];
    kids.push(O.step(p[0], p[1], i + 1, true));
    if (!phone) kids.push(O.note(p[0] + w[1] * 16, p[1] + (w[2] < 0 ? -8 : 24), w[0], { anchor: w[1] < 0 ? 'end' : 'start' }));
  });
  var story = 'Two helpers fill a lunchbox for two cookies from a plate with five. 1: helper 1 takes the next cookie and looks at its colour. ' +
    '2: only a golden cookie goes on to helper 2. 3: helper 2 weighs it, and it goes into the lunchbox. ' +
    '4: the lunchbox is not full, so it asks for one more cookie. When the lunchbox has two, it asks no more, and the other cookies stay on the plate.';
  var legend = ['Helper 1 takes the next cookie', 'Only a golden cookie goes to helper 2', 'Its grams go into the lunchbox', 'Not full: ask for one more cookie'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
