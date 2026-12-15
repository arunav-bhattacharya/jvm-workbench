// The isometric scene of co-07. site/isofig.cjs runs this file and writes co-07.json.

// Part 5: flowOn puts a buffer between two coroutines. From FlowOnBuffer with the argument flowOn.
// The picture of the lesson ("Picture it"): a helper reads the delivery note at the front door, a shelf has 64 places,
// and the cook takes the lines from the shelf and fills the pantry.
figures.buffer = function (phone) {
  var kids = [], T = O.things, W, H, ox, oy, n, m, k, sh, cab, da;
  if (phone) { W = 340; H = 206; ox = 170; oy = 104; n = 7; m = 2.5; k = 0.8; sh = { cols: 8, rows: 8, s: 0.5, m: 'butter' }; cab = { s: 0.55 }; da = 1.2; }
  else { W = 700; H = 272; ox = 350; oy = 132; n = 13; m = 6; k = 1; sh = { cols: 8, rows: 8, s: 0.7, m: 'butter' }; cab = { s: 0.85 }; da = 1.9; }
  // The shelf is on the centre line. Node (u, v) mirrors node (-v, -u): the reader mirrors the collector, and the note mirrors the pantry.
  var shelf = O.node(ox, oy, 0, 0), reader = O.node(ox, oy, 0, -n), cook = O.node(ox, oy, n, 0);
  var paper = O.node(ox, oy, -m, -n), pantry = O.node(ox, oy, n, phone ? 3 : m);
  kids.push(O.floor(W, H, ox, oy));
  // An arrow stops 8 px before an object. A person hides 15 px of an arrow on each side.
  var man = 15 * k + 8, sheet = da / 2 * 15.65 + 8;
  var s0 = O.trim(paper, reader, sheet, man), s1 = O.trim(reader, shelf, man, T.trim('lockers', '-v', sh));
  var s2 = O.trim(shelf, cook, T.trim('lockers', '+u', sh), man), s3 = O.trim(cook, pantry, man, T.trim('cabinet', '-v', cab));
  var NOW = 1;   // the claim of the figure is about the lines that the reader read ahead
  // In the phone drawing the note lies next to the reader and the pantry stands next to the collector, with no arrow between them.
  if (!phone) kids.push(O.link(s0, 'call', true), O.link(s3, 'call', true));
  kids.push(O.link(s2, 'call', true), O.link(s1, 'call'));
  // Objects, back to front.
  kids.push(T.lockers(shelf[0], shelf[1], sh));
  kids.push(O.doc(paper[0], paper[1], 'peach', 3, da), T.cabinet(pantry[0], pantry[1], cab));
  kids.push(T.person(reader[0], reader[1], 'customer', k), T.person(cook[0], cook[1], 'person', k, { face: 'left', hat: 'cook' }));
  // Tags: the shelf, the note and the pantry are the upper objects, with their tags above them. The two persons have their tags below.
  var z = T.size('lockers', sh), top = shelf[1] - z.u * 7 - z.h - 18, low = phone ? 24 : 28, c = T.size('cabinet', cab), ctop = pantry[1] - c.h - c.u * 14 - 16;
  if (phone) {
    kids.push(O.tag(shelf[0], top, 'Buffer: 64 lines'));
    kids.push(O.tag(8, paper[1] - 32, 'Note', { anchor: 'start' }), O.tag(W - 8, ctop, 'Pantry', { anchor: 'end' }));
    kids.push(O.tag(8, reader[1] + low, 'Reader, on IO', { anchor: 'start' }), O.tag(W - 8, cook[1] + low, 'Collector, on main', { anchor: 'end' }));
  } else {
    kids.push(O.tag(shelf[0], top, 'Buffer: 64 lines'));
    kids.push(O.tag(paper[0], paper[1] - 30, 'Delivery note'), O.tag(pantry[0], ctop, 'Pantry'));
    kids.push(O.tag(reader[0], reader[1] + low, 'Reader, on Dispatchers.IO'), O.tag(cook[0], cook[1] + low, 'Collector, on main'));
  }
  // Step marks. In the wide drawing each mark has its words beside it, on the open side of the link.
  var words = ['66 lines read', 'line 1 saved'];
  [[s1, 1, 0.3, 15, 17, 'start'], [s2, 2, 0.7, -15, 17, 'end']].forEach(function (mk) {
    var p = O.mid(mk[0], phone ? 0.45 : mk[2]), on = mk[1] === NOW;
    kids.push(O.step(p[0], p[1], mk[1], !on));
    if (!phone) kids.push(O.note(p[0] + mk[3], p[1] + mk[4], words[mk[1] - 1], { anchor: mk[5], strong: on }));
  });
  var story = 'A reader on Dispatchers.IO reads the lines of a delivery note. 1: the reader read 66 lines, and 64 of them wait in the buffer of flowOn, ' +
    'a shelf with 64 places. 2: the collector on the thread main saved line 1 in that time, and puts it in the pantry.';
  var legend = ['The reader read 66 lines, and 64 wait in the buffer', 'The collector saved line 1 in that time'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: i + 1 === NOW }; }) : null };
};
