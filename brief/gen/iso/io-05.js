// The isometric scene of io-05. site/isofig.cjs runs this file and writes io-05.json.

// Part 6: executeBlocking with its default. From ExecuteBlockingDemo: four jobs from one context ran on one worker
// thread, one after the other, and the pool has 20 threads.
// The picture is the post office of the "Picture it" box: the price desk with its one clerk is the context, the rail
// of job slips is the ordered queue of that context, the worker at the telephone is the one worker thread that took
// each job, and the bench is the place of the 19 workers with no job.
figures.backoffice = function (phone) {
  var kids = [], T = O.things, W, H, ox, oy, n, S, K;
  if (phone) { W = 340; H = 296; ox = 170; oy = 238; n = 9; S = 0.72; K = 1; } else { W = 700; H = 386; ox = 350; oy = 314; n = 13; S = 1; K = 1.15; }
  // The desk and the worker are on the centre line. Node (u, v) mirrors node (-v, -u): the rail mirrors the bench.
  var desk = O.node(ox, oy, 0, 0), rail = O.node(ox, oy, -n, 0), bench = O.node(ox, oy, 0, n), work = O.node(ox, oy, -n, n);
  kids.push(O.floor(W, H, ox, oy));
  var dk = { len: 2.6, dep: 2.2, m: 'sky', s: S }, rl = { slots: 4, n: 4, s: S }, bn = { flip: true, s: S }, tb = { len: 2.6, dep: 2.2, s: S };
  // An arrow stops 8 px before an object. O.things.trim gives the cut: an object hides the floor behind it, so a back side cuts more.
  var s1 = O.trim(desk, rail, T.trim('counter', '-u', dk), T.trim('rail', '+u', rl));
  var s2 = O.trim(rail, work, T.trim('rail', '+v', rl), T.trim('table', '-v', tb));
  var s3 = O.trim(work, bench, T.trim('table', '+u', tb), T.trim('bench', '-u', bn));
  var NOW = 2;   // the claim of the figure is about the one worker that takes the jobs in turn
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call'), O.link(s3, 'ref', true));
  // Objects, back to front. A person stands behind an object: one step up the sheet.
  var back = 15.4 * S;
  kids.push(T.person(work[0], work[1] - back, 'person', K, { m: 'mint' }), T.table(work[0], work[1], tb), T.phone(work[0], work[1] - 24 * S, { s: 0.8 * S }));
  kids.push(T.rail(rail[0], rail[1], rl));
  kids.push(T.person(bench[0], bench[1] - back, 'person', K, { m: 'mint', face: 'left' }), T.bench(bench[0], bench[1], bn));
  kids.push(T.person(desk[0], desk[1] - back, 'person', K, { m: 'sky' }), T.counter(desk[0], desk[1], dk), T.ticket(desk[0], desk[1] - 21 * S, { s: 0.75 * S }));
  // Tags: the worker, the rail and the bench are the upper objects, with their tags above them. The desk has its tag below.
  var up = back + 64 * K + 16, railUp = 70 * S + 17, down = 20 * S + 22;
  if (phone) {
    kids.push(O.tag(work[0], work[1] - up, 'Worker 0: each job'));
    kids.push(O.tag(8, rail[1] - railUp, 'Rail: queue', { anchor: 'start' }), O.tag(W - 8, bench[1] - up, '19 with no job', { anchor: 'end' }));
    kids.push(O.tag(desk[0], desk[1] + down, 'Desk, 1 clerk: context'));
  } else {
    kids.push(O.tag(work[0], work[1] - up, 'Worker at the telephone: worker-thread-0'));
    kids.push(O.tag(rail[0], rail[1] - railUp, 'Rail of 4 jobs: ordered queue'), O.tag(bench[0], bench[1] - up, 'Bench: 19 workers, no job'));
    kids.push(O.tag(desk[0], desk[1] + down, 'Price desk with 1 clerk: the context'));
  }
  // Step marks. In the wide drawing each mark has its words beside it, on the open side of the link.
  var words = ['4 jobs at one moment', '1 job at a time'];
  [[s1, 1, -16, 16, 'end'], [s2, 2, 16, 18, 'start']].forEach(function (m) {
    var p = O.mid(m[0], 0.5), on = m[1] === NOW;
    kids.push(O.step(p[0], p[1], m[1], !on));
    if (!phone) kids.push(O.note(p[0] + m[2], p[1] + m[3], words[m[1] - 1], { anchor: m[4], strong: on }));
  });
  var story = 'The back office of the post office. The price desk with its one clerk is the context. 1: the desk gives four jobs to the back office ' +
    'at the same moment, and with the default they go on one rail, the ordered queue of the context. 2: one worker at the telephone, ' +
    'vert.x-worker-thread-0, takes one job at a time. The other 19 workers of the pool sit on a bench with no job.';
  var legend = ['Four jobs go on one rail', 'One worker takes one job'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: i + 1 === NOW }; }) : null };
};
