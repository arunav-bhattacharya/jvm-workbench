// The isometric scene of co-05. site/isofig.cjs runs this file and writes co-05.json.

// Part 1: who sets the cancel mark of a job, and who reads it. The picture of the lesson ("Picture it"): the host
// leaves a note in the kitchen (the job), a kitchen timer can leave the same note, the cook reads the note between
// two steps, and the helper with the sack never looks up. From HearACancel and CancelABusyLoop.
figures.mark = function (phone) {
  var kids = [], T = O.things, W, H, ox, oy, n, A, k, ck;
  if (phone) { W = 340; H = 266; ox = 170; oy = 158; n = 9; A = 1.9; k = 0.9; ck = { s: 0.95 }; } else { W = 700; H = 346; ox = 350; oy = 198; n = 14; A = 2.2; k = 1; ck = { s: 1.1 }; }
  // The note of the job is on the centre line. The four arms have one length, and node (u, v) mirrors node (-v, -u).
  var job = O.node(ox, oy, 0, 0), host = O.node(ox, oy, -n, 0), timer = O.node(ox, oy, 0, n), cook = O.node(ox, oy, 0, -n), helper = O.node(ox, oy, n, 0);
  kids.push(O.floor(W, H, ox, oy));
  // An arrow stops 8 px before an object. A person hides 15 px of an arrow on each side, and the note is a low sheet.
  var note = A / 2 * 15.65 + 8, man = 15 * k + 8;
  var s1 = O.trim(host, job, man, note), s2 = O.trim(timer, job, T.trim('clock', '-v', ck), note), s3 = O.trim(cook, job, man, note), s4 = O.trim(helper, job, man, note);
  var NOW = 3;   // the claim of the figure is about the read at a suspension point
  kids.push(O.link(s1, 'call', true), O.link(s2, 'call', true), O.link(s4, 'ref', true), O.link(s3, 'call'));
  // Objects, back to front.
  kids.push(T.person(host[0], host[1], 'customer', k), T.clock(timer[0], timer[1], ck));
  kids.push(O.doc(job[0], job[1], 'lilac', 3, A));
  kids.push(T.person(cook[0], cook[1], 'person', k, { hat: 'cook' }), T.person(helper[0], helper[1], 'student', k, { face: 'left' }));
  // Tags: the two upper objects have theirs above, at one height. The lower objects have theirs below.
  var head = 64 * k + 16, low = 24;
  if (phone) {
    kids.push(O.tag(8, host[1] - head, 'Your code', { anchor: 'start' }), O.tag(W - 8, timer[1] - head, 'A timer', { anchor: 'end' }));
    kids.push(O.tag(job[0], job[1] + A * 7 + 26, 'The job'));
    kids.push(O.tag(8, cook[1] + low, 'Waits in delay', { anchor: 'start' }), O.tag(W - 8, helper[1] + low, 'Loop, no check', { anchor: 'end' }));
  } else {
    kids.push(O.tag(host[0], host[1] - head, 'Your code'), O.tag(timer[0], timer[1] - head, 'A timer of withTimeout'));
    kids.push(O.tag(job[0], job[1] + A * 7 + 26, 'The job'));
    kids.push(O.tag(cook[0], cook[1] + low, 'A coroutine in delay'), O.tag(helper[0], helper[1] + low, 'A loop with no check'));
  }
  // Step marks. In the wide drawing each mark has its words near it. The words of an upper arm are on its open side.
  // A person stands on that side of a lower arm, so the words of a lower arm are under the arm.
  var words = ['cancel() sets the mark', 'sets the same mark', 'stops in 1 ms', 'runs 911 ms more'];
  [[s1, 1, -16, 4, 'end'], [s2, 2, 16, 4, 'start'], [s3, 3, -34, 32, 'start'], [s4, 4, 34, 32, 'end']].forEach(function (m) {
    var p = O.mid(m[0], 0.5), on = m[1] === NOW;
    kids.push(O.step(p[0], p[1], m[1], !on));
    if (!phone) kids.push(O.note(p[0] + m[2], p[1] + m[3], words[m[1] - 1], { anchor: m[4], strong: on }));
  });
  var story = 'A kitchen. A note in the centre is the job. 1: your code calls cancel, and that sets a mark on the job. 2: a timer of withTimeout sets the same mark. ' +
    '3: a coroutine that waits in delay reads the mark and stops in 1 millisecond. 4: a loop with no check does not read the mark, and it runs 911 milliseconds more, to its end.';
  var legend = ['Your code calls cancel(): a mark on the job', 'A timer of withTimeout sets the same mark', 'A coroutine in delay reads it: stops in 1 ms', 'A loop with no check: 911 ms more'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: i + 1 === NOW }; }) : null };
};
