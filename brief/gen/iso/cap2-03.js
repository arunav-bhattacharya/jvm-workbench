// The isometric scene of cap2-03. site/isofig.cjs runs this file and writes cap2-03.json.

// Part 1: a gate in front of each courier. Each gate lets a fixed number of calls through: the number of the contract.
// The person in the middle is one request with three calls. The van at the end of an arm is a courier.
// Layout: a star with four arms of one length. Northline and Eastgate are a mirror pair at the back. The client and
// Fjord are a mirror pair at the front. The gate of each arm is at the same distance from the centre and near its
// van, so one arrow for each call is sufficient.
figures.gates = function (phone) {
  var kids = [], T = O.things, W, H, ox, oy, n, S, k, g;
  if (phone) { W = 340; H = 322; ox = 170; oy = 178; n = 9.5; S = 0.7; k = 0.85; g = n * 0.74; } else { W = 700; H = 388; ox = 350; oy = 206; n = 14; S = 1; k = 1.1; g = n * 0.7; }
  var req = O.node(ox, oy, 0, 0), north = O.node(ox, oy, -n, 0), east = O.node(ox, oy, 0, n), client = O.node(ox, oy, 0, -n), fjord = O.node(ox, oy, n, 0);
  var gn = O.node(ox, oy, -g, 0), ge = O.node(ox, oy, 0, g), gf = O.node(ox, oy, g, 0);
  kids.push(O.floor(W, H, ox, oy));
  // The bar of a gate lies across its arm: across u for Northline and Fjord, across v for Eastgate.
  var bu = { flip: true, s: S }, bv = { flip: false, s: S }, vu = { van: true, s: S, m: 'mint' }, vv = { van: true, s: S, m: 'mint', flip: true };
  var body = 15 * k + 10;
  var s0 = O.trim(client, req, body, body + 4);
  var a1 = O.trim(req, gn, body + 4, T.trim('gate', '+u', bu)), a2 = O.trim(req, ge, body + 4, T.trim('gate', '-v', bv)), a3 = O.trim(req, gf, phone ? body : body + 4, T.trim('gate', '-u', bu) - (phone ? 7 : 0));
  kids.push(O.link(s0, 'call', true), O.link(a1, 'call', true), O.link(a2, 'call', true), O.link(a3, 'call', true));
  kids.push(T.car(north[0], north[1], vu), T.car(east[0], east[1], vv), T.gate(gn[0], gn[1], bu), T.gate(ge[0], ge[1], bv));
  kids.push(T.person(req[0], req[1], 'person', k, { m: 'sky' }), T.person(client[0], client[1], 'customer', k, { m: 'peach' }));
  kids.push(T.gate(gf[0], gf[1], bu), T.car(fjord[0], fjord[1], vu));
  function pair(y, left, tl, right, tr) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(6, north[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start', tone: tl }), O.tag(W - x0, y, right, { anchor: 'end', tone: tr }));
  }
  var top = north[1] - 56 * S - 14, low = client[1] + 34 * S + (phone ? 16 : 10);
  if (phone) {
    pair(top, 'Northline: 10', 'accent', 'Eastgate: 40');
    pair(low, 'A client', undefined, 'Fjord: 5');
    kids.push(O.tag(req[0], req[1] + 68, 'One request'));
  } else {
    pair(top, 'Northline: 10 at once', 'accent', 'Eastgate: 40 at once');
    pair(low, 'Client: one request', undefined, 'Fjord: 5 at once');
    kids.push(O.tag(req[0], req[1] + 70, 'Request: three calls'));
  }
  [[s0, 1], [a1, 2], [a2, 2], [a3, 2]].forEach(function (m) {
    var p = O.mid(m[0], 0.42);
    kids.push(O.step(p[0], p[1], m[1], true));
  });
  var story = 'A request and its three couriers, as vans. 1: a client sends a request. 2: the request starts three calls. In front of each courier is a gate. ' +
    'The gate of Northline lets 10 calls through at once, the gate of Eastgate 40, and the gate of Fjord 5. A call waits at its gate until a place is free.';
  var legend = ['A client sends a request', 'Three calls, and each one waits at the gate of its courier'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
