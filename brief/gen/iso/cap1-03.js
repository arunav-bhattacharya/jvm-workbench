// The isometric scene of cap1-03. site/isofig.cjs runs this file and writes cap1-03.json.

// Part 1: the path of one request, and the limit in front of each resource.
// The picture is the clinic of the "Picture it" box: the person in the middle is the thread of the request. The gate
// lets 20 callers through to the laboratory (the safety service). The clock is the one deadline of the two checks.
// The rail with three slots is the bounded queue of the ledger pool.
// Layout: a star with four arms of one length. The two checks are a mirror pair at the back, with the clock between
// them on the centre line. The client and the pool are a mirror pair at the front.
figures.limits = function (phone) {
  var kids = [], T = O.things, W, H, ox, oy, n, S, k, STEP = 15.65;
  if (phone) { W = 340; H = 336; ox = 170; oy = 206; n = 9.4; S = 0.74; k = 0.85; } else { W = 700; H = 400; ox = 350; oy = 234; n = 14; S = 1; k = 1.1; }
  var req = O.node(ox, oy, 0, 0), safety = O.node(ox, oy, -n, 0), limits = O.node(ox, oy, 0, n), client = O.node(ox, oy, 0, -n), pool = O.node(ox, oy, n, 0);
  var g = n * (phone ? 0.64 : 0.57),   // on a phone the gate is close to the laboratory, so one arrow is sufficient
     gate = O.node(ox, oy, -g, 0), clock = O.node(ox, oy, -n * 0.62, n * 0.62);
  kids.push(O.floor(W, H, ox, oy));
  var lab = { flip: true, len: 3, dep: 1.8, m: 'stone', s: S }, board = { kind: 'lines', flip: false, s: S, m: 'stone' }, rail = { flip: true, slots: 3, s: S, m: 'mint' }, bar = { flip: true, s: S };
  var body = 15 * k + 10;
  var s1 = O.trim(client, req, body, body + 4);
  var s2 = O.trim(req, gate, body + 4, T.trim('gate', '+u', bar)), s2b = O.trim(gate, safety, T.trim('gate', '-u', bar) - 8, T.trim('counter', '+u', lab));
  var s3 = O.trim(req, limits, body + 4, T.trim('board', '-v', board)), s4 = O.trim(req, pool, body + 4, T.trim('rail', '-u', rail));
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call'), phone ? null : O.link(s2b, 'call'), O.link(s3, 'call', true), O.link(s4, 'call', true));
  kids.push(T.clock(clock[0], clock[1], { s: S, m: 'butter' }));
  kids.push(T.counter(safety[0], safety[1], lab), T.board(limits[0], limits[1], board), T.gate(gate[0], gate[1], bar));
  kids.push(T.person(req[0], req[1], 'person', k, { m: 'sky' }), T.person(client[0], client[1], 'customer', k, { m: 'peach' }));
  kids.push(T.rail(pool[0], pool[1], rail));
  function pair(y1, left, tl, y2, right, tr) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(6, safety[0] - w / 2);
    kids.push(O.tag(x0, y1, left, { anchor: 'start', tone: tl }), O.tag(W - x0, y2, right, { anchor: 'end', tone: tr }));
  }
  var top = safety[1] - 74 * S - 14, low = client[1] + 34 * S + (phone ? 16 : 6);
  if (phone) {
    kids.push(O.tag(ox, 20, 'Deadline: 300 ms'));
    pair(top, 'Safety: 20 permits', 'accent', top, 'Limits check');
    pair(low, 'Client', undefined, low, 'Pool: queue');
    kids.push(O.tag(req[0], req[1] + 62, 'Request: no limit'));
  } else {
    kids.push(O.tag(ox, clock[1] - 66, 'One deadline: 300 ms'));
    pair(top, 'Safety service', undefined, top, 'Limits check');
    pair(low, 'Client: a transfer', undefined, low, 'Ledger pool: bounded queue');
    kids.push(O.tag(gate[0] - 44, gate[1] + 26, 'Gate: 20 permits', { anchor: 'end', tone: 'accent' }));
    kids.push(O.tag(req[0], req[1] + 64, 'Request: no limit'));
  }
  [[s1, 1], [s2, 2], [s3, 2], [s4, 3]].forEach(function (m, i) {
    var p = O.mid(m[0], phone && i === 1 ? 0.36 : 0.46);
    kids.push(O.step(p[0], p[1], m[1], true));
  });
  var story = 'The path of one request, as a clinic. 1: a client sends a transfer, and the request gets a new virtual thread, with no limit. ' +
    '2: the request starts two checks together. The safety service is behind a gate with 20 permits, and the limits check is on the other side. ' +
    'A clock between them is the one deadline of 300 milliseconds. 3: the request submits the transfer to the ledger pool, which has a bounded queue.';
  var legend = ['A client sends a transfer', 'Two checks together: the safety service behind 20 permits, and the limits check', 'Submit to the ledger pool, with a bounded queue'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
