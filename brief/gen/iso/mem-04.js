// The isometric scene of mem-04. site/isofig.cjs runs this file and writes mem-04.json.

// Part 4: the heap of G1 as a floor with 16 equal regions, and a photo of 3 MiB that takes four of them. From the text
// of part 4 and HumongousDemo.
// Layout: the region (i, j) is i steps down-right and j steps up-right. Eden is on the left and old on the right, as a
// mirror pair. The survivors are on the centre line. The photo has the full front left side: regions in a row.
// Three regions of the photo are full blocks. The last one is almost empty: 16 bytes.
figures.regions = function (phone) {
  var kids = [], W, H, ox, oy, p, low, tall;
  if (phone) { W = 340; H = 234; ox = 170; oy = 126; p = 2.65; low = 4; tall = 15; } else { W = 700; H = 318; ox = 350; oy = 176; p = 4; low = 6; tall = 22; }
  var gap = phone ? 0.32 : 0.36;
  var map = { '0,3': 'butter', '1,2': 'butter', '0,1': 'mint', '0,2': 'mint', '1,1': 'mint', '2,3': 'lilac', '1,3': 'lilac', '2,2': 'lilac', '0,0': 'photo', '1,0': 'photo', '2,0': 'photo', '3,0': 'last' };
  kids.push(O.floor(W, H, ox, oy));
  var cells = [];
  for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) cells.push([i, j]);
  cells.sort(function (a, b) { return (a[0] - a[1]) - (b[0] - b[1]); });      // back to front
  cells.forEach(function (c) {
    var n = O.node(ox, oy, (c[0] - 1.5) * p, (c[1] - 1.5) * p), m = map[c[0] + ',' + c[1]] || 'stone', photo = m === 'photo' || m === 'last';
    kids.push(O.box(n[0], n[1], p - gap, m === 'photo' ? tall : low, photo ? 'peach' : m));
  });
  var hw = 14 * 4 * p, hh = 7 * 4 * p;                                        // half of the width and of the height of the floor
  function pair(y, l, r, tone) {
    var w = Math.max(+O.tag(0, 0, l).firstChild.getAttribute('width'), +O.tag(0, 0, r).firstChild.getAttribute('width'));
    var x = phone ? w / 2 + 8 : ox - hw * 0.5 - w / 2 - 34;
    kids.push(O.tag(x, y, l, { tone: tone }), O.tag(W - x, y, r));
  }
  kids.push(O.tag(ox, oy - hh - low - 18, phone ? 'Survivor' : 'Survivor: 2 regions'));
  pair(oy - hh * 0.62 - 12, phone ? 'Eden' : 'Eden: 3 regions', phone ? 'Old' : 'Old: 3 regions');
  pair(oy + hh * 0.62 + (phone ? 26 : 26), phone ? 'Photo: 4' : 'Photo: 4 regions', phone ? 'Free: 4' : 'Free: 4 regions', 'accent');
  var story = 'The heap is a floor with 16 equal regions. Three are eden, two are survivor, three are old, and four are free. A photo of 3 MiB takes four regions in a row: ' +
    'three are full, and the last one is almost empty.';
  return { svg: O.svg(W, H, story, kids), legend: null };
};
