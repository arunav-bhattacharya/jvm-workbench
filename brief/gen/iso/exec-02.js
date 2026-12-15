// The isometric scenes of exec-02. site/isofig.cjs runs this file and writes exec-02.json.

// Part 1: where the pool puts each of seven tasks (core 2, maximum 4, queue of 2). From PoolPuzzleDemo.
figures.rules = function (phone) {
  var kids = [], W, H, ox, oy, n, A, h;
  if (phone) { W = 340; H = 278; ox = 170; oy = 150; n = 9; A = 2.5; h = 28; } else { W = 700; H = 356; ox = 350; oy = 192; n = 14; A = 3; h = 34; }
  // Your code is on the centre line. The four arms have one length, and node (u, v) mirrors node (-v, -u).
  var you = O.node(ox, oy, 0, 0), core = O.node(ox, oy, -n, 0), queue = O.node(ox, oy, 0, n), more = O.node(ox, oy, n, 0), reject = O.node(ox, oy, 0, -n);
  kids.push(O.floor(W, H, ox, oy));
  // An arrow stops 8 px before the block. A block hides the floor behind it, so the trim on that side is the full size.
  var front = A / 2 * 15.65 + 8, back = A * 15.65 + 8;
  var s1 = O.trim(you, core, back, front), s2 = O.trim(you, queue, back, front), s3 = O.trim(you, more, front, back), s4 = O.trim(you, reject, front, back);
  var NOW = 2;   // the claim of the figure is about the queue
  kids.push(O.link(s1, 'call', true), O.link(s3, 'call', true), O.link(s4, 'call', true), O.link(s2, 'call'));
  // Objects, back to front.
  kids.push(O.box(core[0], core[1], A, h, 'mint', O.glyphs.gear), O.box(queue[0], queue[1], A, phone ? 14 : 16, 'lilac', O.glyphs.queue));
  kids.push(O.box(you[0], you[1], A, h, 'sky', O.glyphs.code));
  kids.push(O.box(reject[0], reject[1], A, phone ? 14 : 16, 'stone'), O.box(more[0], more[1], A, h, 'mint', O.glyphs.gear));
  // Tags: the two upper objects have theirs above, at one height. The lower objects have theirs below.
  var up = h + A * 7 + 18, down = A * 7 + 20;
  if (phone) {
    kids.push(O.tag(8, 20, '2 core threads', { anchor: 'start' }), O.tag(W - 8, 20, 'Queue of 2', { anchor: 'end' }));
    kids.push(O.tag(you[0], you[1] + down, 'Your code'));
    kids.push(O.tag(8, reject[1] + down, 'Rejection handler', { anchor: 'start', tone: 'bad' }), O.tag(W - 8, more[1] + down, '2 new threads', { anchor: 'end' }));
  } else {
    kids.push(O.tag(core[0], core[1] - up, '2 core threads'), O.tag(queue[0], queue[1] - up, 'Queue, room for 2'));
    kids.push(O.tag(you[0], you[1] + down, 'Your code'));
    kids.push(O.tag(reject[0], reject[1] + down, 'Rejection handler', { tone: 'bad' }), O.tag(more[0], more[1] + down, '2 new threads'));
  }
  // Step marks in the order of the rules. In the wide drawing each mark has its tasks beside it, on the open side of the arm.
  var words = ['tasks 1, 2', 'tasks 3, 4', 'tasks 5, 6', 'task 7'];
  [[s1, 1, 16, -12, 'start'], [s2, 2, -16, -12, 'end'], [s3, 3, 16, -10, 'start'], [s4, 4, -16, -10, 'end']].forEach(function (m) {
    var p = O.mid(m[0], 0.5), on = m[1] === NOW;
    kids.push(O.step(p[0], p[1], m[1], !on));
    if (!phone) kids.push(O.note(p[0] + m[2], p[1] + m[3], words[m[1] - 1], { anchor: m[4], strong: on }));
  });
  var story = 'Your code gives seven tasks to a pool. 1: tasks 1 and 2 start the two core threads. 2: tasks 3 and 4 go into the queue, which has room for two. ' +
    '3: only then, tasks 5 and 6 get two new threads. 4: task 7 goes to the rejection handler.';
  var legend = ['Tasks 1 and 2 start the core threads', 'Tasks 3 and 4 go into the queue', 'Tasks 5 and 6 get new threads', 'Task 7 goes to the rejection handler'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: i + 1 === NOW }; }) : null };
};
