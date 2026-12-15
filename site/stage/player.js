/* ---- JVM Workbench · the lesson stage: the lesson in steps, at the top of the page ----
   The player of the stage. It is the stage player of ai-engineer-from-zero/redo/site/app.js ("Stage and guided tour"),
   with the same parts and the same names: draw, setStep, enter, show, frame, loop, play, pause, go, replay, the pace.
   It draws with the same engine: IsoDiagram (bundle.js), the object library (library.js) and things-jvm.js.

   Changed for JVM Workbench:
   - The page is a single-page app, so the player does not read fixed ids. JWStage.mount(el, data, opts) builds the stage
     inside one element, and JWStage.drop() stops it. The step and the play state are kept here, outside the page that
     the app draws again.
   - The scene is data, not code. The model has one scene function for each lesson (redo/site/scenes/<id>.js). Here the
     key "stage" of the lesson record names the things, the links and what each beat shows, marks and moves, and
     sceneOf() below makes the same { links, ents, packets, over, anims } from it. brief/LESSON2.md gives the shape.
   - A beat is one sentence of the step text. There is no voice in this course, so a beat lasts as long as its
     sentence takes to read, and the voice button and the audio are left out.
   - Two drawings: wide (700 units) and phone (340 units), as each figure of this site. A label is 12.6 units.
   - The colours and the fonts come from the Origin tokens (site/stage/stage.css) and from the Style menu (OriginStyle). */
(function () {
  'use strict';
  var D = window.IsoDiagram, G = D.geo;
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
  // text of the record: `code` in backticks becomes a code span
  var fmt = function (t) { return esc(t).replace(/`([^`]+)`/g, '<code>$1</code>'); };
  var bare = function (t) { return String(t).replace(/`/g, ''); };
  var store = {
    get: function (k, d) { try { var v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  var reduced = function () { return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); };

  /* ---------------- labels: the font, the size and the weight of the Style menu ---------------- */
  var mctx = null, LABEL = 12.6;
  function styleVars() {
    var cs = getComputedStyle(document.documentElement);
    return { font: cs.getPropertyValue('--font-diagram').trim() || 'Inter, system-ui, sans-serif', dfs: parseFloat(cs.getPropertyValue('--dfs')) || 1, dtw: parseFloat(cs.getPropertyValue('--dtw')) || 400 };
  }
  function setMeasure() {
    var v = styleVars();
    if (!mctx) mctx = document.createElement('canvas').getContext('2d');
    // IsoDiagram.measure gives the width of a label at 10.5 px; a name label is 200 heavier than a note (stage.css)
    D.measure = function (t) { mctx.font = Math.max(100, Math.min(900, v.dtw + 200)) + ' 10.5px ' + v.font; return mctx.measureText(t).width; };
    D.pillSize = Math.round(LABEL * v.dfs * 10) / 10;
  }

  /* ---------------- the scene of one beat, from the data ---------------- */
  var KINDS = null;
  function kinds() {
    if (KINDS) return KINDS;
    KINDS = { Block: { geo: 'box' } };
    (D.library || []).forEach(function (c) { if (c.geo && c.kind !== 'flat') KINDS[c.name] = c; });
    KINDS.Cylinder = { geo: 'vdb' };   // the catalog names a dot; the drum as drawn has the outline of VectorDB
    return KINDS;
  }
  // a place is [u, v]: cells along U (down-right) and along V (up-right) from the middle of the floor. Each [u, v] is a grid node.
  var XY = function (c) { return [14 * (c[0] + c[1]), 7 * (c[0] - c[1])]; };
  function outlines(data, phone) {
    var O = {}, K = kinds();
    Object.keys(data.things).forEach(function (id) {
      var t = data.things[id], c = phone && t.phone !== undefined ? t.phone : t.at;
      if (!c || !K[t.kind] || !D[t.kind]) return;                       // a thing can be left out of the phone drawing (phone: null)
      var p = XY(c), g = K[t.kind].geo;
      O[id] = g === 'box' ? G.box(p[0], p[1], (t.opts && t.opts.a) || 56, (t.opts && t.opts.t) == null ? 46 : t.opts.t) : G[g](p[0], p[1]);
    });
    return O;
  }
  function sceneOf(data, s, b, phone, moving, uid) {
    var step = data.steps[s], beats = step.beats, k, O = outlines(data, phone);
    if (b == null || b >= beats.length) b = beats.length - 1;
    var show = {}, born = {}, state = {}, lk = {}, hi = {}, dim = {};
    (step.show || []).forEach(function (id) { show[id] = true; });
    var merge = function (set) { Object.keys(set || {}).forEach(function (id) { state[id] = Object.assign(state[id] || {}, set[id]); }); };
    merge(step.set); Object.assign(lk, step.links || {});
    for (k = 0; k <= b; k++) {
      (beats[k].add || []).forEach(function (id) { show[id] = true; born[id] = k; });
      (beats[k].remove || []).forEach(function (id) { show[id] = false; });
      merge(beats[k].set); Object.assign(lk, beats[k].links || {});
    }
    (beats[b].mark || []).forEach(function (id) { hi[id] = true; });
    (beats[b].dim || []).forEach(function (id) { dim[id] = true; });
    var on = function (id) { return show[id] && O[id]; };
    // links: a link is drawn only when its two ends are on the floor
    var links = '', L = {};
    Object.keys(data.links || {}).forEach(function (id) {
      var l = data.links[id], o = l[2] || {};
      if (!on(l[0]) || !on(l[1]) || lk[id] === 'hide') return;
      L[id] = D.Connect(O[l[0]], O[l[1]], { id: uid + '-' + id, heads: o.heads || 'end', variant: lk[id] || o.variant || 'solid', prefer: o.prefer });
      links += L[id].svg;
    });
    // things: the far ones first, so a near thing covers a far thing
    var ids = Object.keys(data.things).filter(on).sort(function (p, q) { return O[p].y - O[q].y || O[p].x - O[q].x; });
    var ents = ids.map(function (id) {
      var t = data.things[id];
      return D[t.kind](Object.assign({ x: O[id].x, y: O[id].y }, t.opts || {}, state[id] || {}, { highlight: !!hi[id], dim: !!dim[id], enter: moving && born[id] === b }));
    }).join('');
    // names under the things; the name of a marked thing takes the accent
    var over = ids.map(function (id) {
      var t = data.things[id], nm = (state[id] && state[id].name) || t.name;
      return nm ? '<g class="jw-name' + (hi[id] ? ' is-on' : '') + (dim[id] ? ' is-dim' : '') + '">' + D.Pill({ x: O[id].x, y: t.tag === 'over' ? O[id].y - (O[id].a || O[id].r) / 2 - 20 : G.under(O[id]), text: bare(nm) }) + '</g>' : '';
    }).join('');
    // notes: a slot shows the notes of the last beat that wrote to it, as a column. A note that is new in this beat pops in.
    var slots = data.slots || {}, vb = data.view[phone ? 'phone' : 'wide'], held = {};
    for (k = 0; k <= b; k++) { var by = {}; (beats[k].notes || []).forEach(function (nt) { (by[nt[0]] = by[nt[0]] || []).push(nt); }); Object.keys(by).forEach(function (sl) { held[sl] = { k: k, list: by[sl] }; }); }
    Object.keys(held).forEach(function (name) {
      var sl = slots[name] || {}, p = (phone ? sl.phone : sl.wide) || [vb[0] + vb[2] / 2, vb[1] + 20];
      held[name].list.forEach(function (nt, i) {
        over += '<g class="jw-note jw-note--' + (nt[2] || 'plain') + (moving && held[name].k === b ? ' ido-enter' : '') + '">' + D.Pill({ x: p[0], y: p[1] + i * (D.pillSize * 1.85 + 7), text: bare(nt[1]), tone: nt[2] || 'plain' }) + '</g>';
      });
    });
    // packets: they move in the beat that names the motion
    var pk = '', anims = [];
    (beats[b].move || []).forEach(function (m, i) {
      if (!L[m[0]]) return;
      var pid = uid + '-p' + i; pk += D.Packet({ id: pid, kind: m[1] || 'req' });
      anims.push([uid + '-' + m[0], pid, { duration: 1100, delay: m[2] || 0, back: m[3] === 'back' }]);
    });
    return { links: links, ents: ents, packets: pk, over: over, anims: anims, label: data.alt || '', viewBox: vb };
  }

  /* ---------------- the player ---------------- */
  var IC = {
    play: '<path d="M8.2 4.8 19.6 12 8.2 19.2z" fill="currentColor"/>',
    pause: '<path d="M9 5.5v13M15 5.5v13" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round"/>'
  };
  var SVG = function (inner, w) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="' + (w || 2.6) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + inner + '</svg>'; };
  var PACES = [0.75, 1, 1.25, 1.5, 1.75];
  // Changed for JVM Workbench: what the app must not lose when it draws the page again: the lesson, the step, play or pause
  var keep = null, live = null, n = 0;
  var words = function (t) { return bare(t).trim().split(/\s+/).length; };

  function mount(el, data, opts) {
    opts = opts || {};
    if (live) live.stop();
    if (!keep || keep.id !== opts.id) keep = { id: opts.id, s: 0, playing: false, started: false, done: false };
    var L = data, N = L.steps.length, uid = 'jw' + (++n), parts = opts.parts || [];
    var pace = store.get('jvmwb-stage-pace', 1); if (PACES.indexOf(pace) < 0) pace = 1;
    el.classList.add('jw-stage', 'ido-stage');
    el.setAttribute('tabindex', '0'); el.setAttribute('role', 'region'); el.setAttribute('aria-label', 'The lesson in ' + N + ' steps');
    el.innerHTML =
      '<div class="ido-stage__top"><div class="ido-stage__title"><span class="ido-stage__no"></span><span class="ido-stage__name"></span></div>' +
      '<div class="ido-stage__ctl" role="group" aria-label="Diagram controls">' +
      '<button type="button" class="ido-ctl" data-k="back" aria-label="Previous step" title="Previous step (left arrow)">' + SVG('<path d="M15 6l-6 6 6 6"/>') + '</button>' +
      '<button type="button" class="ido-ctl ido-ctl--main" data-k="play" aria-label="Play" title="Play or pause (space)"><svg viewBox="0 0 24 24" aria-hidden="true"></svg></button>' +
      '<button type="button" class="ido-ctl" data-k="next" aria-label="Next step" title="Next step (right arrow)">' + SVG('<path d="M9 6l6 6-6 6"/>') + '</button>' +
      '<button type="button" class="ido-ctl" data-k="replay" aria-label="Replay from the start" title="Replay (R)">' + SVG('<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>', 2.4) + '</button>' +
      '<div class="ido-pace" role="group" aria-label="Pace"><button type="button" class="ido-ctl" data-k="slower" aria-label="Slower" title="Slower (-)">' + SVG('<path d="M6 12h12"/>') + '</button>' +
      '<output aria-live="polite">1×</output><button type="button" class="ido-ctl" data-k="faster" aria-label="Faster" title="Faster (+)">' + SVG('<path d="M12 6v12M6 12h12"/>') + '</button></div>' +
      '</div></div>' +
      '<div class="ido-stage__hud"></div><div class="ido-stage__canvas"></div><div class="ido-stage__cap"></div>' +
      '<div class="ido-stage__foot"><div class="ido-dots" role="group" aria-label="Steps"></div><div class="ido-stage__legend"></div></div>';
    var $ = function (q) { return el.querySelector(q); }, B = function (k) { return $('[data-k="' + k + '"]'); };
    var canvas = $('.ido-stage__canvas'), cap = $('.ido-stage__cap');
    var st = { s: Math.min(keep.s, N - 1), b: -1, t: 0, playing: false, done: keep.done, vis: false, phone: false };
    var stops = [], lastChips = {}, raf = 0, last = 0, dead = false;

    // Changed for JVM Workbench: a step's timeline comes from its text. A beat lasts as long as its sentence takes to
    // read (about 150 words a minute, 3 seconds or more), and as long as its packets move.
    function tl(s) {
      var t = 0, beats = L.steps[s].beats.map(function (x) {
        var end = 0; (x.move || []).forEach(function (m) { end = Math.max(end, (m[2] || 0) + 1100); });
        var d = Math.max(3, 1 + words(x.say) * 0.4, end / 1000 + 0.8), r = { t: t, d: d, text: x.say }; t += d; return r;
      });
      return { dur: t, beats: beats };
    }
    var NB = function (s) { return L.steps[s].beats.length; };
    function paceUI() {
      var i = PACES.indexOf(pace);
      el.style.setProperty('--pace', String(pace));
      $('.ido-pace output').textContent = pace + '×';
      B('slower').disabled = i === 0; B('faster').disabled = i === PACES.length - 1;
    }
    function setPace(d) {
      var i = Math.max(0, Math.min(PACES.length - 1, PACES.indexOf(pace) + d));
      if (PACES[i] === pace) return;
      pace = PACES[i]; store.set('jvmwb-stage-pace', pace); paceUI();
    }
    function stopAnims() { stops.forEach(function (f) { f(); }); stops = []; }
    function chips(s) {
      var lv = ['good', 'good', 'warn'];
      return (L.steps[s].chips || []).map(function (c, i) { return Array.isArray(c) ? [L.labels[i], c[0], c[1] || lv[i]] : [L.labels[i], c, lv[i]]; });
    }
    // the words of a beat: the step number, the title, the three facts, the caption
    function text(s, b, moving) {
      $('.ido-stage__no').textContent = 'Step ' + (s + 1) + ' of ' + N;
      $('.ido-stage__name').innerHTML = fmt(L.steps[s].title);
      $('.ido-stage__hud').innerHTML = chips(s).map(function (c) {
        var changed = lastChips[c[0]] != null && lastChips[c[0]] !== c[1]; lastChips[c[0]] = c[1];
        return '<div class="ido-chip' + (changed && moving ? ' is-changed' : '') + '" data-level="' + c[2] + '"><span class="ido-chip__label">' + esc(c[0]) + '</span><span class="ido-chip__value">' + fmt(c[1]) + '</span></div>';
      }).join('');
      caption(s, b);
    }
    function draw(s, b, moving) {
      st.b = b; text(s, b, moving);
      var sc = sceneOf(L, s, b, st.phone, moving && !reduced(), uid);
      stopAnims(); D.Stage(canvas, sc);
      (sc.anims || []).forEach(function (a) {
        var o = Object.assign({}, a[2] || {}), delay = (o.delay || 0) / pace; delete o.delay;
        o.duration = (o.duration || 1300) / pace; o.pause = 450 / pace; o.loop = false;
        // Changed for JVM Workbench: at rest (paused, or reduced motion) a packet is not shown; the model puts it at its end
        if (!moving || reduced()) return;
        var tm = setTimeout(function () { stops.push(D.animate(canvas, a[0], a[1], o)); }, delay);
        stops.push(function () { clearTimeout(tm); });
      });
    }
    // the caption: the sentences of the step, with the sentence of this beat marked; the rule comes with the last beat
    function caption(s, b) {
      var T = tl(s), rule = L.steps[s].callout, part = L.steps[s].part;
      var said = T.beats.map(function (x, i) { return '<span class="' + (i < b ? 'is-said' : i === b ? 'is-now' : '') + '">' + fmt(x.text) + '</span>'; }).join(' ');
      cap.innerHTML = '<p>' + said + '</p>' +
        (rule && b === NB(s) - 1 ? '<div class="ido-rule ido-rule--' + esc(rule[0]) + '"><b>' + esc(rule[1]) + '</b><span>' + fmt(rule[2]) + '</span></div>' : '') +
        // Changed for JVM Workbench: each step links to its part of the lesson (the app scrolls on data-act="scroll")
        (part != null ? '<button type="button" class="jw-part" data-act="scroll" data-id="s' + part + '"><b>Part ' + (part + 1) + '</b><span>' + (parts[part] || '') + '</span>' + SVG('<path d="M12 5v14M6 13l6 6 6-6"/>', 2.2) + '</button>' : '');
    }
    function setStep(s) {
      st.s = keep.s = s; st.b = -1;
      $('.ido-dots').innerHTML = L.steps.map(function (x, i) {
        return '<button type="button" class="' + (i < s ? 'is-done' : i === s ? 'is-now' : '') + '" data-s="' + i + '" aria-label="Step ' + (i + 1) + ': ' + esc(bare(x.title)) + '"' + (i === s ? ' aria-current="step"' : '') + '><i></i></button>';
      }).join('');
      B('back').disabled = s === 0; B('next').disabled = s === N - 1;
    }
    function prog(f) { var p = $('.ido-dots .is-now i'); if (p) p.style.width = Math.max(0, Math.min(100, 100 * f)) + '%'; }
    function icons() {
      B('play').firstChild.innerHTML = st.playing ? IC.pause : IC.play;
      B('play').setAttribute('aria-label', st.playing ? 'Pause' : 'Play');
      // a screen reader hears a new step when the reader asks for it, not each beat of a run
      if (st.playing) cap.removeAttribute('aria-live'); else cap.setAttribute('aria-live', 'polite');
      keep.playing = st.playing; keep.done = st.done;
    }
    // Start step s at its first beat, moving
    function enter(s) { setStep(s); st.t = 0; draw(s, 0, true); prog(0); }
    // Show step s still: its full picture (the last beat)
    function show(s) { setStep(s); st.t = tl(s).dur; draw(s, NB(s) - 1, false); prog(1); }
    function frame(ts) {
      raf = 0; if (!st.playing || dead) return;
      var dt = last ? Math.min(1, (ts - last) / 1000) : 0, T = tl(st.s); last = ts;   // capped, so a long stall does not skip beats
      if (st.vis) st.t += dt * pace;                                                  // the run holds while the stage is off screen
      var b = 0; T.beats.forEach(function (x, i) { if (st.t >= x.t - 0.08) b = i; });
      if (b !== st.b) draw(st.s, b, true);
      prog(st.t / T.dur);
      if (st.t >= T.dur) {
        if (st.s < N - 1) enter(st.s + 1);
        else { st.playing = false; st.done = true; stopAnims(); icons(); return; }
      }
      raf = requestAnimationFrame(frame);
    }
    function loop() { if (!raf) { last = 0; raf = requestAnimationFrame(frame); } }
    function play() {
      if (st.playing) return;
      st.playing = true; keep.started = true; icons();
      if (st.done || st.t >= tl(st.s).dur - 0.05) { var s0 = st.done ? 0 : st.s; st.done = false; if (s0 === 0) lastChips = {}; enter(s0); }
      else draw(st.s, Math.max(0, st.b), true);
      loop();
    }
    function pause() { st.playing = false; if (raf) cancelAnimationFrame(raf); raf = 0; stopAnims(); icons(); }
    function go(s) { s = Math.max(0, Math.min(N - 1, s)); st.done = false; keep.started = true; if (st.playing) enter(s); else show(s); icons(); }
    function replay() { lastChips = {}; st.done = false; keep.started = true; if (!st.playing) { st.playing = true; icons(); } enter(0); loop(); }
    // Changed for JVM Workbench: the stage keeps the height of its tallest step, so the page under it does not move
    // when the step changes. The canvas has one height; only the title, the facts and the caption change.
    function aspect() { var vb = L.view[st.phone ? 'phone' : 'wide']; canvas.style.aspectRatio = vb[2] + ' / ' + vb[3]; }
    function fit() {
      if (dead) return;
      var chipsNow = Object.assign({}, lastChips), al = cap.getAttribute('aria-live'), h = 0;
      cap.removeAttribute('aria-live'); el.style.minHeight = '';
      for (var i = 0; i < N; i++) { text(i, NB(i) - 1, false); h = Math.max(h, el.offsetHeight); }
      lastChips = chipsNow; text(st.s, st.b < 0 ? NB(st.s) - 1 : st.b, false);
      el.style.minHeight = h + 'px';
      if (al) cap.setAttribute('aria-live', al);
    }
    function redraw() { if (!dead && st.b >= 0) { setMeasure(); aspect(); draw(st.s, st.b, false); fit(); } }

    el.addEventListener('click', function (e) {
      var d = e.target.closest('[data-s]'); if (d) { go(+d.dataset.s); return; }
      var c = e.target.closest('[data-k]'); if (!c) return;
      var k = c.dataset.k;
      if (k === 'play') { if (st.playing) pause(); else play(); }
      else if (k === 'back') go(st.s - 1);
      else if (k === 'next') go(st.s + 1);
      else if (k === 'replay') replay();
      else if (k === 'slower') setPace(-1);
      else if (k === 'faster') setPace(1);
    });
    // Changed for JVM Workbench: the keys work only when the stage has the focus, so the page keeps its own keys
    el.addEventListener('keydown', function (e) {
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      var k = e.key;
      if (k === 'ArrowRight') { e.preventDefault(); go(st.s + 1); }
      else if (k === 'ArrowLeft') { e.preventDefault(); go(st.s - 1); }
      else if (k === 'r' || k === 'R') replay();
      else if (k === '-' || k === '_') setPace(-1);
      else if (k === '+' || k === '=') setPace(1);
      // Space on a button presses that button; anywhere else on the stage it plays or pauses
      else if (k === ' ' && !e.target.closest('button,a,summary')) { e.preventDefault(); if (st.playing) pause(); else play(); }
    });
    $('.ido-stage__legend').innerHTML = (L.legend || []).map(function (g) {
      return '<span><svg class="ido-stage-svg jw-key" viewBox="-7 -7 14 14" aria-hidden="true">' + D.Packet({ kind: g[1], x: 0, y: 0 }) + '</svg>' + esc(g[0]) + '</span>';
    }).join('');

    // the drawing: wide, or the phone drawing when the stage is narrow. The page can zoom the column (the text size of
    // the Style menu), so the width is the width on the screen.
    function narrow() { var w = canvas.getBoundingClientRect().width; return window.innerWidth <= 560 || (w > 0 && w < 600); }
    var ro = null, io = null;
    var wide0 = 0;
    if ('ResizeObserver' in window) {
      ro = new ResizeObserver(function () {
        var p = narrow(), w = el.offsetWidth;
        if (p !== st.phone) { st.phone = p; el.classList.toggle('is-phone', p); wide0 = w; redraw(); }
        else if (w !== wide0) { wide0 = w; fit(); }
      });
      ro.observe(el);
    }
    st.phone = narrow(); el.classList.toggle('is-phone', st.phone); wide0 = el.offsetWidth;

    setMeasure(); paceUI(); aspect();
    if (keep.playing) { st.playing = true; icons(); enter(st.s); loop(); } else { show(st.s); icons(); }
    fit();
    // The run starts the first time the stage comes into view, and holds while the stage is off screen.
    if ('IntersectionObserver' in window) {
      io = new IntersectionObserver(function (es) {
        es.forEach(function (en) { st.vis = en.isIntersecting; if (st.vis && !keep.started && !reduced() && !dead) play(); });
      }, { threshold: 0.35 });
      io.observe(el);
    } else st.vis = true;

    live = {
      redraw: redraw,
      stop: function () { dead = true; if (raf) cancelAnimationFrame(raf); raf = 0; stopAnims(); if (ro) ro.disconnect(); if (io) io.disconnect(); if (live === this) live = null; }
    };
    return live;
  }

  // After a style change (a font, a size, a theme) the labels are measured and drawn again.
  function hook() {
    var S = window.OriginStyle; if (!S || hook.done) return; hook.done = true;
    if (S.on) S.on(function () { if (live) live.redraw(); });
    if (S.ready && S.ready.then) S.ready.then(function () { if (live) live.redraw(); });
  }

  // A label is measured with the label font. If the browser has not loaded that font yet, load it and draw again.
  function fonts() {
    var f = document.fonts, v = styleVars(); if (!f || !f.load) return;
    var w = Math.max(100, Math.min(900, v.dtw + 200)) + ' 12px ' + v.font;
    try { if (f.check(w)) return; } catch (e) { return; }
    f.load(w).then(function () { if (live) live.redraw(); }, function () {});
  }

  window.JWStage = {
    mount: function (el, data, opts) { hook(); var m = mount(el, data, opts); fonts(); return m; },
    // the page shows no stage now: stop the run and forget the step, so the next visit starts at step 1
    drop: function () { if (live) live.stop(); keep = null; },
    scene: sceneOf, kinds: kinds
  };
})();
