// The isometric scenes of exec-02. site/isofig.cjs runs this file and writes exec-02.json.

// Part 1: where the pool puts each of seven tasks (core 2, maximum 4, queue of 2). From PoolPuzzleDemo.
// The picture is the kitchen of the "Picture it" box: the order desk is your code, the two cooks with a permanent
// job are the core threads, the rail with room for two orders is the queue, the temporary cooks are the new
// threads, and the closed door is the rejection handler.
figures.rules = function (phone) {
  var kids = [], T = O.things, W, H, ox, oy, n, S, K = 1.15;
  // S is the size of the objects. The people keep their size on a phone.
  if (phone) { W = 340; H = 318; ox = 170; oy = 206; n = 9; S = 0.85; } else { W = 700; H = 392; ox = 350; oy = 242; n = 14; S = 1; }
  // The order desk is on the centre line. The four arms have one length, and node (u, v) mirrors node (-v, -u).
  // The two cooks are a mirror pair at the back. The rail and the door are a mirror pair at the front.
  var you = O.node(ox, oy, 0, 0), core = O.node(ox, oy, -n, 0), more = O.node(ox, oy, 0, n), queue = O.node(ox, oy, 0, -n), reject = O.node(ox, oy, n, 0);
  kids.push(O.floor(W, H, ox, oy));
  var desk = { len: 2.4, dep: 2.4, m: 'sky', s: S }, stoveL = { flip: true, s: S }, stoveR = { s: S }, rail = { slots: 2, s: S }, door = { flip: true, sign: 'bad', s: phone ? 0.75 : 1 };
  // An arrow stops 8 px before an object. O.things.trim gives the cut: an object hides the floor behind it, so a back side cuts more.
  var s1 = O.trim(you, core, T.trim('counter', '-u', desk), T.trim('stove', '+u', stoveL)), s2 = O.trim(you, queue, T.trim('counter', '-v', desk), T.trim('rail', '+v', rail)),
    s3 = O.trim(you, more, T.trim('counter', '+v', desk), T.trim('stove', '-v', stoveR)), s4 = O.trim(you, reject, T.trim('counter', '+u', desk), T.trim('door', '-u', door));
  var NOW = 2;   // the claim of the figure is about the queue
  kids.push(O.link(s1, 'call', true), O.link(s3, 'call', true), O.link(s4, 'call', true), O.link(s2, 'call'));
  // Objects, back to front. A person stands behind an object: one step up the sheet.
  var back = 15.4 * S, cook = { hat: 'cook', m: 'mint' }, cookR = { hat: 'cook', m: 'mint', face: 'left' };
  kids.push(T.person(core[0], core[1] - back, 'person', K, cook), T.stove(core[0], core[1], stoveL));
  kids.push(T.person(more[0], more[1] - back, 'person', K, cookR), T.stove(more[0], more[1], stoveR));
  kids.push(T.person(you[0], you[1] - back, 'customer', K, { m: 'sky' }), T.counter(you[0], you[1], desk), T.ticket(you[0], you[1] - 21 * S, { s: 0.75 * S }));   // one order slip on the desk: a task
  kids.push(T.rail(queue[0], queue[1], rail), T.door(reject[0], reject[1], door));
  // Tags: the two cooks have theirs above, at one height. The rail and the door have theirs below. The tag of the
  // desk is above the customer, because the two front links run below the desk.
  var up = back + 77 * K + 18, mid = back + 64 * K + 17, down = 15 * S + 19;
  if (phone) {
    kids.push(O.tag(8, 20, '2 cooks: core', { anchor: 'start' }), O.tag(W - 8, 20, '2 temps: new', { anchor: 'end' }));
    kids.push(O.tag(you[0], you[1] - mid, 'Your code'));
    kids.push(O.tag(8, queue[1] + down, 'Rail of 2: queue', { anchor: 'start' }), O.tag(W - 8, reject[1] + down, 'Door: rejected', { anchor: 'end', tone: 'bad' }));
  } else {
    kids.push(O.tag(core[0], core[1] - up, '2 permanent cooks: core threads'), O.tag(more[0], more[1] - up, '2 temporary cooks: new threads'));
    kids.push(O.tag(you[0], you[1] - mid, 'Orders: your code'));
    kids.push(O.tag(queue[0], queue[1] + down, 'Rail for 2 orders: work queue'), O.tag(reject[0], reject[1] + down, 'Closed door: rejection handler', { tone: 'bad' }));
  }
  // Step marks in the order of the rules: down the left side, then down the right side. In the wide drawing each
  // mark has its tasks beside it, on the open side of the arm.
  var words = ['tasks 1, 2', 'tasks 3, 4', 'tasks 5, 6', 'task 7'];
  [[s1, 1, 16, -12, 'start'], [s2, 2, -16, -10, 'end'], [s3, 3, -16, -12, 'end'], [s4, 4, 16, -10, 'start']].forEach(function (m) {
    var p = O.mid(m[0], 0.5), on = m[1] === NOW;
    kids.push(O.step(p[0], p[1], m[1], !on));
    if (!phone) kids.push(O.note(p[0] + m[2], p[1] + m[3], words[m[1] - 1], { anchor: m[4], strong: on }));
  });
  var story = 'The pool as a kitchen. Your code is the order desk in the middle, and it gives seven tasks to the pool. 1: tasks 1 and 2 start the two core threads, ' +
    'the two cooks with a permanent job. 2: tasks 3 and 4 go into the queue, a rail with room for two orders. ' +
    '3: only then, tasks 5 and 6 get two new threads, the temporary cooks. 4: task 7 goes to the rejection handler, the closed door.';
  var legend = ['Tasks 1 and 2 start the core threads', 'Tasks 3 and 4 go into the queue', 'Tasks 5 and 6 get new threads', 'Task 7 goes to the rejection handler'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: i + 1 === NOW }; }) : null };
};
