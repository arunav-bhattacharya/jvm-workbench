// The isometric scene of flow-05. site/isofig.cjs runs this file and writes flow-05.json.

// Part 1: where flatMapMerge runs the lambda, and where it collects the flow that the lambda returns.
// From the second block of Burners, with two burners: the lambda ran for soup, salad and roast at 0 ms.
// The picture of the lesson ("Picture it"): the head cook at the pass reads the ticket, one line at a time, and
// gives each dish to a helper at a free burner. The helpers put the plates on one table.
// Layout: a rhombus. The pass with the head cook is at the back on the centre line, the low table is at the front on
// the centre line, and the two burners are a mirror pair at the left and the right: node (u, v) mirrors node (-v, -u).
figures.pass = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 276; ox = 170; oy = 166; d = 9; k = 0.74; s = 0.66; } else { W = 700; H = 352; ox = 350; oy = 212; d = 13; k = 0.95; s = 0.95; }
  var h = d / 2;
  var pass = O.node(ox, oy, -h, h), plates = O.node(ox, oy, h, -h), b1 = O.node(ox, oy, -h, -h), b2 = O.node(ox, oy, h, h);
  var desk = { s: s, len: 1.9, dep: 1.9 }, stove1 = { s: s, flip: true }, stove2 = { s: s }, top = { s: s, round: true }, plate = { s: s * 0.55 };
  // The px from the centre of an object to a point `gap` px outside its outline, along one grid axis.
  // From a back side ('-u', '+v') the object hides the floor behind it, but only as far as its side edge or its top edge.
  function cut(name, opts, side, gap) {
    var z = T.size(name, opts), onU = side.charAt(1) === 'u', along = onU ? z.u : z.v, other = onU ? z.v : z.u;
    var back = side === '-u' || side === '+v';
    return (along + (back ? Math.min(other, z.h / 14) : 0)) * STEP + gap;
  }
  kids.push(O.floor(W, H, ox, oy));
  var s1 = O.trim(pass, b1, cut('counter', desk, '-v', 11), cut('stove', stove1, '+v', 11)), s2 = O.trim(pass, b2, cut('counter', desk, '+u', 11), cut('stove', stove2, '-u', 11));
  var s3 = O.trim(b1, plates, cut('stove', stove1, '+u', 11), cut('table', top, '-u', 11)), s4 = O.trim(b2, plates, cut('stove', stove2, '-v', 11), cut('table', top, '+v', 11));
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true), O.link(s3, 'reply', true), O.link(s4, 'reply', true));
  // Objects, back to front. A person stands one step behind an object.
  var back = 15.4 * s, zd = T.size('counter', desk), zt = T.size('table', top);
  kids.push(T.person(pass[0], pass[1] - back, 'person', k, { hat: 'cook', m: 'sky' }), T.counter(pass[0], pass[1], desk), T.ticket(pass[0], pass[1] - zd.h + 5 * s, { s: 0.7 * s }));
  kids.push(T.person(b1[0], b1[1] - back, 'person', k, { hat: 'cook', m: 'mint' }), T.stove(b1[0], b1[1], stove1));
  kids.push(T.person(b2[0], b2[1] - back, 'person', k, { hat: 'cook', m: 'mint', face: 'left' }), T.stove(b2[0], b2[1], stove2));
  kids.push(T.table(plates[0], plates[1], top), T.dish(plates[0], plates[1] - zt.h, plate));
  // Tags: the pass and the two burners are upper objects, with their tags above the cooks. The table has its tag below.
  // The accent is the tag of the pass: the claim of the figure is about the place of the lambda.
  var up = back + 78 * k + 18, under = 7 * (zt.u + zt.v) + 20;
  function pair(y, left, right) {
    kids.push(O.tag(8, y, left, { anchor: 'start' }), O.tag(W - 8, y, right, { anchor: 'end' }));
  }
  if (phone) {
    kids.push(O.tag(pass[0], pass[1] - up, 'Pass: the lambda, 1 dish', { tone: 'accent' }));
    pair(b1[1] - up, 'Burner 1: soup', 'Burner 2: salad');
    kids.push(O.tag(plates[0], plates[1] + under, 'Table: the plates'));
  } else {
    kids.push(O.tag(pass[0], pass[1] - up, 'Head cook at the pass: runs the lambda, for one dish at a time', { tone: 'accent' }));
    pair(b1[1] - up, 'Burner 1: collects the flow of soup', 'Burner 2: collects the flow of salad');
    kids.push(O.tag(plates[0], plates[1] + under, 'Table: the plates, in the order of completion'));
  }
  // Step marks in the order of the events. A mark is nearer to the start of its link, so that the arrowhead has room.
  // In the wide drawing each mark has its dish below it, on the open floor in the middle.
  var words = ['soup', 'salad'];
  [[s1, 1, 15, 21, 'start'], [s2, 2, -15, 21, 'end']].forEach(function (mk) {
    var p = O.mid(mk[0], 0.42);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + mk[2], p[1] + mk[3], words[mk[1] - 1], { anchor: mk[4] }));
  });
  var story = 'A kitchen with a head cook at the pass, two helpers at two burners, and one table. This is flatMapMerge with a concurrency of 2. ' +
    'The head cook reads the ticket and runs the lambda, for one dish at a time. ' +
    '1: the lambda returns the flow of soup, and the head cook gives it to burner 1. ' +
    '2: the lambda returns the flow of salad, and the head cook gives it to burner 2. ' +
    'Each helper collects one flow, and the plates go to one table in the order of completion. ' +
    'Code in the lambda runs at the pass. Only the returned flow runs on a burner.';
  var legend = ['The lambda returns the flow of soup: burner 1 collects it', 'The lambda returns the flow of salad: burner 2 collects it'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
