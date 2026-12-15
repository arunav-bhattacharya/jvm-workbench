// The isometric scene of co-06. site/isofig.cjs runs this file and writes co-06.json.

// Part 3: a supervisor lets one child fail alone. The picture of the lesson ("Picture it"): the cook has three
// plates for the bake sale in the oven. The scones burn, the cook writes that in the notebook next to the oven,
// and the muffins and the cookies stay in. From SupervisorDemo with the argument supervisor.
figures.trays = function (phone) {
  var kids = [], T = O.things, W, H, ox, oy, n, k, d, b;
  if (phone) { W = 340; H = 250; ox = 170; oy = 132; n = 9; k = 0.9; d = { s: 0.8 }; b = { s: 0.8 }; }
  else { W = 700; H = 322; ox = 350; oy = 168; n = 14; k = 1; d = { s: 1 }; b = { s: 1 }; }
  // The cook is on the centre line. The four arms have one length, and node (u, v) mirrors node (-v, -u).
  var cook = O.node(ox, oy, 0, 0), cookies = O.node(ox, oy, -n, 0), muffins = O.node(ox, oy, 0, n), scones = O.node(ox, oy, 0, -n), book = O.node(ox, oy, n, 0);
  kids.push(O.floor(W, H, ox, oy));
  // An arrow stops 8 px before an object. A person hides 15 px of an arrow on each side.
  var man = 15 * k + 8;
  var burnt = { s: d.s, m: 'stone' };
  // A plate is low and hides no floor behind it, so the arrow of the scones starts as near as an arrow at a front side.
  var s1 = O.trim(scones, cook, T.trim('dish', '-v', burnt), man), s2 = O.trim(cook, book, man, T.trim('book', '-u', b));
  var s3 = O.trim(cook, muffins, man, T.trim('dish', '-v', d)), s4 = O.trim(cook, cookies, man, T.trim('dish', '+u', d));
  var NOW = 1;   // the claim of the figure is about the failure that stays with one child
  kids.push(O.link(s4, 'call', true), O.link(s3, 'call', true), O.link(s2, 'call', true), O.link(s1, 'call'));
  // Objects, back to front. A grey plate is the burned one.
  kids.push(T.dish(cookies[0], cookies[1], { s: d.s, m: 'butter' }), T.dish(muffins[0], muffins[1], { s: d.s, m: 'peach' }));
  kids.push(T.person(cook[0], cook[1], 'person', k, { hat: 'cook' }));
  kids.push(T.dish(scones[0], scones[1], burnt), T.book(book[0], book[1], b));
  // Tags: the cook and the two upper plates have theirs above. The two lower objects have theirs below.
  var up = 26 * d.s + 18, head = 64 * k + 30, low = 30;
  if (phone) {
    kids.push(O.tag(8, cookies[1] - up, 'Cookies', { anchor: 'start' }), O.tag(W - 8, muffins[1] - up, 'Muffins', { anchor: 'end' }));
    kids.push(O.tag(cook[0], cook[1] - head, 'supervisorScope'));
    kids.push(O.tag(8, scones[1] + low, 'Scones', { anchor: 'start' }), O.tag(W - 8, book[1] + low, 'Handler', { anchor: 'end' }));
  } else {
    kids.push(O.tag(cookies[0], cookies[1] - up, 'A launch: cookies'), O.tag(muffins[0], muffins[1] - up, 'A launch: muffins'));
    kids.push(O.tag(cook[0], cook[1] - head, 'supervisorScope'));
    kids.push(O.tag(scones[0], scones[1] + low, 'A launch: scones'), O.tag(book[0], book[1] + low, 'CoroutineExceptionHandler'));
  }
  // Step marks. In the wide drawing each mark has its words near it. The words of an upper arm are on its open side,
  // and the words of a lower arm are under the arm.
  var words = ['the scones burn', 'gets it at 76 ms', 'baked at 122 ms', 'baked at 322 ms'];
  [[s1, 1, -34, 32, 'start'], [s2, 2, 34, 32, 'end'], [s3, 3, 16, 4, 'start'], [s4, 4, -16, 4, 'end']].forEach(function (m) {
    var p = O.mid(m[0], 0.5), on = m[1] === NOW;
    kids.push(O.step(p[0], p[1], m[1], !on));
    if (!phone) kids.push(O.note(p[0] + m[2], p[1] + m[3], words[m[1] - 1], { anchor: m[4], strong: on }));
  });
  var story = 'A kitchen. The cook in the centre is the supervisorScope, with three plates as its children. 1: the scones burn, and the failure does not cancel the scope. ' +
    '2: the CoroutineExceptionHandler, a notebook, gets the failure at 76 milliseconds. 3: the muffins are baked at 122 milliseconds. 4: the cookies are baked at 322 milliseconds.';
  var legend = ['The scones burn: the scope is not cancelled', 'The handler gets the failure at 76 ms', 'The muffins are baked at 122 ms', 'The cookies are baked at 322 ms'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: i + 1 === NOW }; }) : null };
};
