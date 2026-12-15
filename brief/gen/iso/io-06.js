// The isometric scene of io-06. site/isofig.cjs runs this file and writes io-06.json.

// Part 1: where Quarkus REST runs the body of an endpoint. From the Quarkus REST guide (3.40.1) and DispatchDemo.
// The picture is the post office of the "Picture it" box: each job comes in through the door to the counter clerk
// (the IO thread). The rule board reads only the label of the job. A job with a plain label goes to the worker at
// the telephone in the back office (a worker thread). A job with the label "helper" gets a temporary helper
// (a new virtual thread). Each other job stays with the counter clerk.
// Layout: a cross with the counter on the centre line. The two tall objects, the door and the rule board, are a mirror
// pair at the back, so each link reaches them from the front. The two low tables are a mirror pair at the front.
figures.dispatch = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, n, S, K;
  if (phone) { W = 340; H = 312; ox = 170; oy = 172; n = 9; S = 0.72; K = 0.9; } else { W = 700; H = 372; ox = 350; oy = 202; n = 13.5; S = 1; K = 1.1; }
  var desk = O.node(ox, oy, 0, 0), door = O.node(ox, oy, -n, 0), rule = O.node(ox, oy, 0, n), work = O.node(ox, oy, 0, -n), help = O.node(ox, oy, n, 0);
  kids.push(O.floor(W, H, ox, oy));
  var dk = { len: 2.6, dep: 2.2, m: 'sky', s: S }, tb = { len: 2.6, dep: 2.2, flip: true, s: S }, rt = { round: true, s: S },
    dr = { open: true, flip: true, s: phone ? 0.7 : 0.95 }, bd = { kind: 'lines', s: S };
  // The px from the centre of an object to a point `gap` px outside its outline, along one grid axis.
  // From a back side ('-u', '+v') the object hides the floor behind it, but only as far as its side edge or its top edge.
  function cut(name, opts, side, gap) {
    var z = T.size(name, opts), onU = side.charAt(1) === 'u', along = onU ? z.u : z.v, other = onU ? z.v : z.u;
    var back = side === '-u' || side === '+v';
    return (along + (back ? Math.min(other, z.h / 14) : 0)) * STEP + gap;
  }
  var G = 12;
  // The open leaf of the door hangs to the front: the link starts 28 px further out, clear of the leaf. The round top is 8 px smaller than its size says.
  var s1 = O.trim(door, desk, cut('door', dr, '+u', G + 28 * dr.s), cut('counter', dk, '-u', G)), s4 = O.trim(desk, rule, cut('counter', dk, '+v', G), cut('board', bd, '-v', G)),
    s2 = O.trim(desk, work, cut('counter', dk, '-v', G), cut('table', tb, '+v', G)), s3 = O.trim(desk, help, cut('counter', dk, '+u', G), cut('table', rt, '-u', G - 8));
  var NOW = 1;   // the claim of the figure is about the place where each request arrives
  kids.push(O.link(s4, 'ref', true), O.link(s1, 'call'), O.link(s2, 'call', true), O.link(s3, 'call', true));
  // Objects, back to front. A person stands behind an object: one step up the sheet.
  var back = 15.4 * S;
  kids.push(T.door(door[0], door[1], dr), T.board(rule[0], rule[1], bd));
  kids.push(T.person(desk[0], desk[1] - back, 'person', K, { m: 'sky' }), T.counter(desk[0], desk[1], dk), T.ticket(desk[0], desk[1] - 21 * S, { s: 0.75 * S }));
  kids.push(T.person(work[0], work[1] - back, 'person', K, { m: 'mint' }), T.table(work[0], work[1], tb), T.phone(work[0], work[1] - 24 * S, { s: 0.8 * S }));
  kids.push(T.person(help[0], help[1] - back, 'person', K, { m: 'mint', face: 'left' }), T.table(help[0], help[1], rt));
  // Tags: the door and the board have theirs above, at one height. The two tables have theirs below.
  // The tag of the counter is above the clerk, between the two tall objects.
  var zd = T.size('door', dr), up = back + 64 * K + 16, top = zd.h + 7 * (zd.u + zd.v) + 16, down = 7 * 2.4 * S + 22;
  if (phone) {
    kids.push(O.tag(8, door[1] - top, 'Door: requests', { anchor: 'start' }), O.tag(W - 8, rule[1] - top, 'Board: the rules', { anchor: 'end' }));
    kids.push(O.tag(desk[0], desk[1] - up, 'Clerk: IO thread'));
    kids.push(O.tag(8, work[1] + down, 'Worker thread', { anchor: 'start' }), O.tag(W - 8, help[1] + down, 'Virtual thread', { anchor: 'end' }));
  } else {
    kids.push(O.tag(door[0], door[1] - top, 'Door: each request comes in'), O.tag(rule[0], rule[1] - top, 'Rule board: reads the label'));
    kids.push(O.tag(desk[0], desk[1] - up, 'Counter clerk: IO thread'));
    kids.push(O.tag(work[0], work[1] + down, 'Back office: worker thread'), O.tag(help[0], help[1] + down, 'Helper: new virtual thread'));
  }
  // Step marks. In the wide drawing each mark has its words beside it, on the open side of the arm.
  var words = ['each request', 'a plain value', '@RunOnVirtualThread'];
  // The words of mark 3 are below its link: the helper stands above it.
  [[s1, 1, -14, 24, 'end', 0.42], [s2, 2, -15, -9, 'end', 0.36], [s3, 3, -14, 40, 'end', 0.36]].forEach(function (m) {
    var p = O.mid(m[0], m[5]), on = m[1] === NOW;
    kids.push(O.step(p[0], p[1], m[1], !on));
    if (!phone) kids.push(O.note(p[0] + m[2], p[1] + m[3], words[m[1] - 1], { anchor: m[4], strong: on }));
  });
  var story = 'The post office of Quarkus REST. 1: each request comes in through the door to the counter clerk, the IO thread. ' +
    'The rule board reads only the label of the job, which is the signature of the endpoint. A job with the label Uni stays with the counter clerk. ' +
    '2: a job that returns a plain value goes to the worker in the back office, a worker thread. ' +
    '3: a job with the label RunOnVirtualThread gets a temporary helper, a new virtual thread.';
  var legend = ['Each request arrives at the IO thread', 'A plain value goes to a worker thread', 'RunOnVirtualThread gets a new virtual thread'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: i + 1 === NOW }; }) : null };
};
