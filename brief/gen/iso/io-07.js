// The isometric scene of io-07. site/isofig.cjs runs this file and writes io-07.json.

// Part 1: the parts of a Jetty 12 server. From JettyThreadsDemo on the test Mac (12 cores, the default pool):
// acceptors=1 selectors=6, threads started=8, leased=7.
// The picture is the busy post office of the "Picture it" box. A customer comes in through the door (the acceptor
// takes a new connection). A wall of boxes with lights shows the connections that are ready, and a watcher looks
// at it (a selector). A ready connection makes a job for the price desk (your handler). Each thread comes from
// one staff room (the thread pool).
// Layout: a rhombus. The tall door is at the back on the centre line, and the low price desk is at the front on the
// centre line. The wall with its watcher and the bench of the staff room are a mirror pair at the left and the right.
// Each link comes to the door from the front, and to the low desk over open floor.
figures.branch = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, a, S, K;
  if (phone) { W = 340; H = 306; ox = 170; oy = 168; a = 4.7; S = 0.7; K = 0.9; } else { W = 700; H = 424; ox = 350; oy = 222; a = 8.2; S = 1; K = 1.1; }
  var door = O.node(ox, oy, -a, a), desk = O.node(ox, oy, a, -a), wall = O.node(ox, oy, -a, -a), room = O.node(ox, oy, a, a);
  kids.push(O.floor(W, H, ox, oy));
  var dr = { open: true, s: phone ? 0.7 : 0.95 }, wl = { cols: 6, rows: 2, lit: [1, 9], s: S }, bn = { len: 2.4, flip: true, s: S }, dk = { len: 2.6, dep: 2.2, m: 'sky', s: S };
  // The px from the centre of an object to a point `gap` px outside its outline, along one grid axis.
  // From a back side ('-u', '+v') the object hides the floor behind it, but only as far as its side edge or its top edge.
  function cut(name, opts, side, gap) {
    var z = T.size(name, opts), onU = side.charAt(1) === 'u', along = onU ? z.u : z.v, other = onU ? z.v : z.u;
    var back = side === '-u' || side === '+v';
    return (along + (back ? Math.min(other, z.h / 14) : 0)) * STEP + gap;
  }
  var G = 12;
  // The open leaf of the door hangs to the front: link 1 starts 29 px further out, clear of the leaf.
  var s1 = O.trim(door, wall, cut('door', dr, '-v', G + 29 * dr.s), cut('lockers', wl, '+v', G)), s2 = O.trim(wall, desk, cut('lockers', wl, '+u', G), cut('counter', dk, '-u', G)),
    r1 = O.trim(room, door, cut('bench', bn, '-u', G), cut('door', dr, '+u', G)), r2 = O.trim(room, desk, cut('bench', bn, '-v', G), cut('counter', dk, '+v', G));
  var NOW = 1;   // the claim of the figure is about the threads that the connector takes: the acceptor and the selectors
  kids.push(O.link(r1, 'ref', true), O.link(r2, 'ref', true), O.link(s2, 'call', true), O.link(s1, 'call'));
  // Objects, back to front. A person stands behind an object: one step up the sheet.
  var back = 15.4 * S;
  kids.push(T.door(door[0], door[1], dr));
  kids.push(T.person(wall[0], wall[1] - back, 'person', K, { m: 'mint' }), T.lockers(wall[0], wall[1], wl));
  kids.push(T.person(room[0], room[1] - back, 'person', K, { m: 'mint', face: 'left' }), T.bench(room[0], room[1], bn));
  kids.push(T.counter(desk[0], desk[1], dk), T.ticket(desk[0], desk[1] - 21 * S, { s: 0.75 * S }));
  // Tags: the door has its tag above, and the desk has its tag below. The wall and the staff room are a mirror pair,
  // with their tags above at one height.
  var zd = T.size('door', dr), top = zd.h + 7 * (zd.u + zd.v) + 16, up = back + 64 * K + 16, low = 7 * 2.4 * S + 22;
  if (phone) {
    kids.push(O.tag(door[0], door[1] - top, 'Door: acceptor'), O.tag(desk[0], desk[1] + low, 'Desk: handler'));
    kids.push(O.tag(8, wall[1] - up, 'Wall: selectors', { anchor: 'start' }), O.tag(W - 8, room[1] - up, 'Staff room: pool', { anchor: 'end' }));
  } else {
    kids.push(O.tag(door[0], door[1] - top, 'Door: 1 acceptor'), O.tag(desk[0], desk[1] + low, 'Price desk: your handler'));
    kids.push(O.tag(wall[0], wall[1] - up, 'Wall of boxes: 6 selectors'), O.tag(room[0], room[1] - up, 'Staff room: 8 to 200 threads'));
  }
  // Step marks. In the wide drawing each mark has its words beside it, on open floor.
  var words = ['a new connection', 'a request to handle'];
  [[s1, 1, 14, 27, 'start'], [s2, 2, -16, 22, 'end']].forEach(function (m) {
    var p = O.mid(m[0], 0.45), on = m[1] === NOW;
    kids.push(O.step(p[0], p[1], m[1], !on));
    if (!phone) kids.push(O.note(p[0] + m[2], p[1] + m[3], words[m[1] - 1], { anchor: m[4], strong: on }));
  });
  var story = 'The busy post office of Jetty 12. A door at the back is the place of 1 acceptor thread. ' +
    '1: a new connection comes in through the door and goes to the wall of boxes at the left. ' +
    'A watcher looks at the wall: 6 selector threads find the connections that are ready. ' +
    '2: a connection that is ready makes a request for the price desk at the front, which is your handler. ' +
    'A staff room at the right is the one thread pool, with 8 to 200 threads. ' +
    'Dotted lines go from the staff room to the door and to the price desk: each thread comes from the pool.';
  var legend = ['The acceptor gives a new connection to a selector', 'A ready connection makes a request for the handler'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: i + 1 === NOW }; }) : null };
};
