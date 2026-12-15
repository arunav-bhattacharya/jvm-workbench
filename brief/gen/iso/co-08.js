// The isometric scene of co-08. site/isofig.cjs runs this file and writes co-08.json.

// Part 3: a SharedFlow gives a value to the listeners of that moment. From LateListener with no argument.
// The picture of the lesson ("Picture it"): the cook rings the bell in the kitchen. The helper with the kitchen log
// hears each ring. A person who comes through the door after ring e2 hears ring e3 only.
figures.bell = function (phone) {
  var kids = [], T = O.things, W, H, ox, oy, n, m, c, k, bl, bk, dr;
  if (phone) { W = 340; H = 232; ox = 170; oy = 126; n = 7; m = 2.6; c = 2; k = 0.8; bl = { s: 0.85, ring: true }; bk = { s: 0.7 }; dr = { s: 0.62, open: true, flip: true }; }
  else { W = 700; H = 296; ox = 350; oy = 152; n = 12.5; m = 5.5; c = 2.6; k = 1; bl = { s: 1.1, ring: true }; bk = { s: 1 }; dr = { s: 0.9, open: true, flip: true }; }
  // The bell and the cook are on the centre line. Node (u, v) mirrors node (-v, -u): the two listeners mirror each
  // other, and the kitchen log mirrors the door.
  var bell = O.node(ox, oy, 0, 0), cook = O.node(ox, oy, -c, c);
  var early = O.node(ox, oy, 0, -n), late = O.node(ox, oy, n, 0);
  var log = O.node(ox, oy, -m, -n), door = O.node(ox, oy, n, m);
  kids.push(O.floor(W, H, ox, oy));
  // An arrow stops 8 px before an object. A person hides 15 px of an arrow on each side.
  var man = 15 * k + 8;
  var s1 = O.trim(bell, early, T.trim('bell', '-v', bl), man), s2 = O.trim(bell, late, T.trim('bell', '+u', bl), man);
  var NOW = 2;   // the claim of the figure is about the listener who came late
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call'));
  // Objects, back to front.
  kids.push(T.person(cook[0], cook[1], 'person', k, { hat: 'cook' }), T.bell(bell[0], bell[1], bl));
  kids.push(T.book(log[0], log[1], bk), T.door(door[0], door[1], dr));
  kids.push(T.person(early[0], early[1], 'librarian', k), T.person(late[0], late[1], 'customer', k, { face: 'left' }));
  // Tags: the cook, the log and the door are the upper objects, with their tags above them. The two listeners have their tags below.
  var top = cook[1] - 64 * k - 20 * k - 16, low = phone ? 24 : 28, d = T.size('door', dr), dtop = door[1] - d.h - d.v * 7 - 16;
  if (phone) {
    kids.push(O.tag(cook[0], top, 'Bell: replay = 0'));
    kids.push(O.tag(8, log[1] - 26, 'Log', { anchor: 'start' }), O.tag(W - 8, dtop, 'Door', { anchor: 'end' }));
    kids.push(O.tag(8, early[1] + low, 'From ring e1', { anchor: 'start' }), O.tag(W - 8, late[1] + low, 'Came after e2', { anchor: 'end' }));
  } else {
    kids.push(O.tag(cook[0], top, 'Bell: replay = 0'));
    kids.push(O.tag(log[0], log[1] - 30, 'Kitchen log'), O.tag(door[0], dtop, 'Door'));
    kids.push(O.tag(early[0], early[1] + low, 'Listener from ring e1'), O.tag(late[0], late[1] + low, 'Listener who came after e2'));
  }
  // Step marks. In the wide drawing each mark has its words beside it, on the open side of the link.
  var words = ['e1, e2, e3', 'e3 only'];
  [[s1, 1, 0.36, -16, -6, 'end'], [s2, 2, 0.36, 16, -6, 'start']].forEach(function (mk) {
    var p = O.mid(mk[0], phone ? 0.5 : mk[2]), on = mk[1] === NOW;
    kids.push(O.step(p[0], p[1], mk[1], !on));
    if (!phone) kids.push(O.note(p[0] + mk[3], p[1] + mk[4], words[mk[1] - 1], { anchor: mk[5], strong: on }));
  });
  var story = 'A cook rings a bell three times: e1, e2 and e3. The bell is a SharedFlow with replay 0. 1: the listener with the kitchen log ' +
    'was there from ring e1, and got e1, e2 and e3. 2: the listener who came through the door after ring e2 got e3 only.';
  var legend = ['The listener from ring e1 got e1, e2 and e3', 'The listener who came after e2 got e3 only'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: i + 1 === NOW }; }) : null };
};
