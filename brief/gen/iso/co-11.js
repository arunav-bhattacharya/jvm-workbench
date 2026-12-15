// The isometric scene of co-11. site/isofig.cjs runs this file and writes co-11.json.

// Part 2: a Java caller and a Kotlin coroutine, with the door of future { } between them. From case 3 of FutureBridge.
// The picture of the lesson: the neighbour comes to the door of our kitchen, and gets a ticket for her dish.
// Layout: a rhombus. The tall door is at the back on the centre line, the low ticket is at the front on the centre
// line, and the caller and the cook are a mirror pair at the left and the right. Each link comes to its object from
// the open floor, so the cut at each end is short.
figures.door = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 246; ox = 170; oy = 143; d = 8; k = 0.8; s = 0.7; } else { W = 700; H = 312; ox = 350; oy = 186; d = 11; k = 1; s = 1; }
  var h = d / 2;
  var door = O.node(ox, oy, -h, h), slip = O.node(ox, oy, h, -h), caller = O.node(ox, oy, -h, -h), cook = O.node(ox, oy, h, h);
  var wall = { s: s, open: true }, small = { s: s * 0.9 };
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10;
  // The open leaf of the door comes 1.97 grid steps out of the wall, to the side of the caller.
  // The card of the ticket is 11 px to the side of its stand. Each cut ends about 10 px from the outline.
  var s1 = O.trim(caller, door, body, 1.97 * s * STEP + 12), s2 = O.trim(slip, cook, 13 * s + 9, body);
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true));
  // Objects, back to front.
  kids.push(T.door(door[0], door[1], wall));
  kids.push(T.person(caller[0], caller[1], 'customer', k, { m: 'sky' }), T.person(cook[0], cook[1], 'person', k, { face: 'left', hat: 'cook', m: 'mint' }));
  kids.push(T.ticket(slip[0], slip[1], small));
  // Tags: each tag is at its object. The accent is the tag of the ticket.
  // The tags of the two people are a mirror pair: the outer edges are at the same distance from the centre line.
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, caller[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  var z = T.size('ticket', small), zd = T.size('door', wall), up = 80 * k + 22, above = zd.h + 7 * (zd.u + zd.v) + 17, low = 7 * (z.u + z.v) + 20;
  if (phone) {
    pair(caller[1] - up, 'Java caller', 'Kotlin cook');
    kids.push(O.tag(door[0], door[1] - above, 'Door: cookAsync()'), O.tag(slip[0], slip[1] + low, 'Ticket: the future', { tone: 'accent' }));
  } else {
    pair(caller[1] - up, 'Java caller: the neighbour', 'Kotlin cook: the coroutine');
    kids.push(O.tag(door[0], door[1] - above, 'Door: cookAsync() with future { }'), O.tag(slip[0], slip[1] + low, 'Ticket: the CompletableFuture', { tone: 'accent' }));
  }
  // Step marks in the order of the events. A mark is nearer to the start of its link, so that the arrowhead has room.
  var words = ['asks, and gets a ticket', 'cancel of the ticket'];
  [[s1, 1], [s2, 2]].forEach(function (mk) {
    var p = O.mid(mk[0], 0.42);
    kids.push(O.step(p[0], p[1], mk[1], true));
    if (!phone) kids.push(O.note(p[0] + 15, p[1] + 19, words[mk[1] - 1], { anchor: 'start' }));
  });
  var story = 'A Java caller comes to the door of a Kotlin kitchen. ' +
    '1: the caller asks for leek soup with cookAsync, and gets a ticket at once: a CompletableFuture. Behind the door, a coroutine cooks the soup for 200 milliseconds. ' +
    '2: after 50 milliseconds the caller cancels the ticket. The cancel goes from the ticket to the cook, and the coroutine stops.';
  var legend = ['The caller asks at the door, and gets a ticket at once', 'A cancel of the ticket stops the cook'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
