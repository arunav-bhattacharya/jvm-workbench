// The isometric scene of io-08. site/isofig.cjs runs this file and writes io-08.json.

// Part 1: two ways from a file to a socket. From ZeroCopyDemo on the test Mac (64 MiB over loopback):
// transferTo: 1 call, 0 bytes through a buffer of the program. Copy: 2,048 calls, 67,108,864 bytes through the buffer.
// The picture is the loading dock of the "Picture it" box. Packed parcels wait on the belt of the dock (the file,
// which the kernel holds). A van waits for them (the socket). The long way goes over the counter, where a clerk
// takes each parcel in the hands (a buffer of your program): read brings it there, and write takes it to the van.
// The short way goes from the dock to the van, and no parcel comes to the counter: transferTo.
figures.dock = function (phone) {
  var kids = [], T = O.things, W, H, ox, oy, a, S, K;
  if (phone) { W = 340; H = 300; ox = 170; oy = 168; a = 4.5; S = 0.7; K = 1; } else { W = 700; H = 430; ox = 350; oy = 236; a = 8.2; S = 1; K = 1.15; }
  // A diamond with an empty front corner. The counter is at the back, on the centre line.
  // The dock is at the left and the van is at the right: node (u, v) mirrors node (-v, -u).
  var desk = O.node(ox, oy, -a, a), dock = O.node(ox, oy, -a, -a), van = O.node(ox, oy, a, a), corner = O.node(ox, oy, a, -a);
  kids.push(O.floor(W, H, ox, oy));
  var bl = { len: 2.6, n: 2, item: 'parcel', s: S }, cr = { van: true, flip: true, s: S }, dk = { len: 2.4, dep: 2, s: S };
  // An arrow stops 8 px before an object. O.things.trim gives the cut: an object hides the floor behind it, so a back side cuts more.
  var up1 = O.trim(dock, desk, T.trim('belt', '+v', bl), T.trim('counter', '-v', dk)), up2 = O.trim(desk, van, T.trim('counter', '+u', dk), T.trim('car', '-u', cr)),
    low1 = O.trim(dock, corner, T.trim('belt', '+u', bl), 0), low2 = O.trim(corner, van, 0, T.trim('car', '-v', cr));
  var NOW = 1;   // the claim of the figure is about the short way: transferTo
  kids.push(O.link(up1, 'call', true), O.link(up2, 'call', true), O.link([low1[0], corner, low2[1]], 'call'));
  // Objects, back to front. The clerk stands behind the counter: one step up the sheet.
  var back = 15.4 * S;
  kids.push(T.person(desk[0], desk[1] - back, 'person', K, { m: 'sky' }), T.counter(desk[0], desk[1], dk));
  kids.push(T.belt(dock[0], dock[1], bl));
  kids.push(T.car(van[0], van[1], cr));
  // Tags: the counter has its tag above. The dock and the van have theirs above too, at one height. A short tag stays clear of the link to the counter.
  var up = back + 64 * K + 16, sideUp = 32 * S + 26;
  if (phone) {
    kids.push(O.tag(desk[0], desk[1] - up, 'Counter: your buffer'));
    kids.push(O.tag(8, dock[1] + 46, 'Dock: file', { anchor: 'start' }), O.tag(W - 8, van[1] + 46, 'Van: socket', { anchor: 'end' }));   // below and short: clear of the three links
  } else {
    kids.push(O.tag(desk[0], desk[1] - up, 'Counter with a clerk: a buffer of your program'));
    kids.push(O.tag(dock[0], dock[1] - sideUp, 'Dock: the file'), O.tag(van[0], van[1] - sideUp, 'Van: the socket'));
  }
  // Step marks. In the wide drawing each mark has its words beside it.
  var words = ['transferTo: no parcel comes to the counter', 'read', 'write'];
  var marks = [[[corner, corner], 1, 0, 30, 'middle'], [up1, 2, -16, -8, 'end'], [up2, 3, 16, -8, 'start']];
  marks.forEach(function (m) {
    var p = O.mid(m[0], 0.5), on = m[1] === NOW;
    kids.push(O.step(p[0], p[1], m[1], !on));
    if (!phone) kids.push(O.note(p[0] + m[2], p[1] + m[3], words[m[1] - 1], { anchor: m[4], strong: on }));
  });
  var story = 'The loading dock of the post office. Parcels wait on the belt of the dock at the left: the file, which the kernel holds. ' +
    'A van waits at the right: the socket. A clerk stands behind a counter at the back: a buffer of your program. ' +
    '1: the short way goes from the dock to the van, and no parcel comes to the counter. This is transferTo. ' +
    '2: read brings each parcel from the dock to the counter. 3: write takes it from the counter to the van.';
  var legend = ['transferTo: from the dock to the van, and no parcel comes to the counter', 'read: from the dock to the counter', 'write: from the counter to the van'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: i + 1 === NOW }; }) : null };
};
