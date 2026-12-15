# Redo a lesson in format 2

Each lesson is redone with the `lesson-writer` skill. The skill gives the method and the text rules. This
file says how the method fits this repository. The model is `content/lessons/conc-03.json` and its
generator `brief/gen/conc03.py`. Read the two files before you start.

This file replaces `brief/REWRITE.md` and `brief/VOICE.md` for a redone lesson. `brief/BRIEF.md` still
gives the lesson contract (the quiz "from" rule, the sources, the lab layout).

## Read first

1. The skill: load `lesson-writer` with the Skill tool. Read its `references/text.md`,
   `references/structure.md` and `references/figures.md`.
2. `brief/gen/conc03.py`, `content/lessons/conc-03.json` and `brief/gen/fig2.py` (the figure kit).
3. Your lesson, its generator in `brief/gen/`, its lab in `labs/<lab>/src/`, and the lessons before and
   after it in the track.
4. `content/videos/part*.json`: the section index of each video of your lesson. Keep that section at
   the same index, with the same subject.

## The rules of the owner, in this repository

1. **Measure first.** Run each demo, each lab test and each command of the lesson on this computer.
   Run a demo three times when its result changes between runs. The lesson gives the numbers of your
   runs and names the computer ("on the test Mac"). A number that you did not measure goes out of the
   lesson. A fact from documentation gets a link to its source.
2. **No key and no cost.** Each lab runs with the JDK and Gradle only. This course has no model call,
   so the "local model" rule of the skill means: no lab needs a network service or a key.
3. **Text rules.** `site/lessoncheck.py` is the check. It runs inside `site/validate.py`.
4. **One figure with a reason for each part.** A `sim` counts as the figure of its part.
5. **No calendar.** No week, no day, no "the previous lesson". Name a lesson by its title or its
   subject ("the lesson on `synchronized`").
6. **Estimate the minutes:** read time of the parts at 130 words a minute, the minutes of each try
   box, 3 minutes for each lab step, 1 minute for each question, the drill, and each video. Round to 5.

## The record (what changes from format 1)

| Field | Format 2 |
|---|---|
| `format` | `2` |
| `opening`, `closing`, `aside` | Not used. The first part starts with the action or the answer. |
| `before` | New. 1 to 3 items: `{"id": <an earlier lesson>, "idea": <one sentence>}`. Not for the first lesson of the course. |
| `warmup` | The guess: a question about a real, measured result. Four choices. |
| `sections` | 4 to 8 parts, one concept each, 150 to 400 words of prose. Each ends with one `Next action: ...` line. |
| `sections[].figure` | `{title, lead, svg, phone, caption}` from `fig2.figure(...)`. The title is the claim. |
| `sections[].try` | One box for each part (one part can skip it). 3 or 4 steps. `expect` gives the measured result. |
| `analogy`, `in_your_world`, `mistake` | Required again: one picture and where it breaks; where the learner meets the idea in real work; the usual mistake and its fix. |
| `lab` | The task: 5 steps or fewer, up to 3 hints, one `done_when`. |
| `quiz` | 5 questions (the review deck and mixed practice use them). Four choices each; the right one is not the longest; one has `from`. |
| `compare`, `worked`, `drill`, `recap`, `flashcards`, `terms`, `explain_back`, `deeper`, `sources` | Same fields as format 1, with the text rules of the skill. The recap has one sentence for each part (4 to 6). |

Keep the lesson id and the title (they are in `content/course.json`). Keep each Java fence next to its
Kotlin twin, as the validator asks.

## Steps

1. Read and measure. Keep the real output in your scratch folder.
2. Plan the parts: for each part, the question of the learner, the answer, the figure and the question
   that it answers, and the box to do. If an old section has two concepts, make two parts.
3. Write the generator again, over the old file and with its old name (`conc04.py` in some tracks,
   `exec-04.py` in others; one generator for each lesson), in the form of `brief/gen/conc03.py` (`ROOT` from
   `__file__`, code from the lab files with `jv()` and `kt()`), and run it.
4. Draw each figure with `fig2.py`: `bars(...)` for numbers on one scale, `Svg` cards and lines for a
   flow, a sequence, an anatomy or a comparison. Each figure has a wide drawing (700 units) and a
   phone drawing (340 units), with one accent on the thing that the text talks about. The kit stops
   on a text that is out of the frame or on a second text.
5. Check, and fix each line:

       python3 site/validate.py content/lessons/<id>.json
       NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs <id> <scratch folder>

   Then look at the two PNG files (light and dark) with the Read tool.
6. If you changed lab or demo code, run the Gradle checks of `brief/outlines/_common.md` for the
   lesson: the solution tests pass, the stubs fail as the lab steps say, the demos run.
7. Write `brief/retrofit/<id>.md` in the form of the conc-03 entry of `brief/RETROFIT.md`: what
   changed, what you measured, what you did not test. Also list each spoken line of the lesson's
   Manim video (`videos/captions/`, `content/videos/part*.json`) that gives a number or a fact that
   the new lesson no longer gives. Do not edit `brief/RETROFIT.md`; the coordinator joins the files.

## The look: the Origin design system

The pages and the figures follow the Origin design system (the skill `origin-design-system`). The
stylesheet `site/style.css` holds its tokens. A writer does not change the look, and keeps these rules
in each figure:

- **One hue, one role.** `sky` is your code, `mint` is a worker or the good path, `peach` is input,
  `lilac` is stored data, `butter` is cache and memory, `stone` is ground or a neutral thing.
- **One accent.** `acc` (marigold) is on exactly one thing: the thing that the text talks about.
- **One font.** Each word in a figure is set in Inter, also quoted code. A label is 13.5 units and a
  small text is 12.6 units, and the wide drawing is shown at 95% of its size, so make no text smaller.
- **Lines.** `ln` (solid) is a call, `ln-r` (dashed) is a reply, `ln-b` (dotted) is "belongs to".
  No line has two heads. No line runs under or over a card, and no arrowhead touches a card.
- **Symmetry.** Put the main object on the centre line, and give pairs the same distance from it.
- **Dark theme.** An object keeps its light tint, so a text on a tint stays dark and a text on the
  sheet turns light. `site/figtint.js` marks the texts on a tint for you. It reads the rects before a
  text in drawing order, so draw a card before the text that sits on it (`Svg.card` does this).
- **The title is a claim**, and the page shows it above the sheet with the number of the figure.
- **Labels can grow.** The reader can set the labels to 115% and pick another font in the Style menu.
  The page does not draw a figure again, so leave 15% spare room next to each long label.

`node site/figshot.cjs <id>` draws each figure with these styles, light and dark. Look at both pictures.

## Isometric scenes

A concept with things that have a place is an isometric scene: a queue between threads, a pool, the regions of
a heap, a cache next to a store. Numbers, steps in time and code stay flat. The pilot is part 1 of exec-02.

1. Write the scene in `brief/gen/iso/<id>.js`: one function for each scene, `figures.<name> = function (phone) {...}`.
   `O` is the diagram kit of Origin (`site/kit/origin.js`), with the objects of `site/kit/things.js`. Its guide is
   `references/diagram-kit.md` of the skill `origin-design-system`. Copy the form of `brief/gen/iso/exec-02.js`.
2. Draw it: `NODE_PATH=~/.cache/explainer-video/node_modules node site/isofig.cjs <id> <scratch folder>`. It writes
   `brief/gen/iso/<id>.json` and two pictures, light and dark. Look at both.
3. In the generator: `s = iso("<id>", "<name>")`, then `figure(title, lead, s["svg"], s["phone"], caption, legend=s["legend"])`.

Rules of a scene:

- The wide drawing is 700 units and the phone drawing is 340 units. The scene fills its sheet.
- The main object is on the centre line. The arms have one length. Node `(u, v)` mirrors node `(-v, -u)`.
- An arrow stops 8 px before a block: trim `a / 2 * 15.65 + 8`. A tall block hides the floor behind it, so on that
  side the trim is `a * 15.65 + 8`.
- An upper object has its tag above it, and a lower object has its tag below it. No tag is on a link.
- One step mark has the accent. In the wide drawing each mark has its words. In the phone drawing the words are
  the `legend`.
- The page does not draw a scene again, so leave 15% spare room next to each long label.

### Objects from real life

A scene shows the picture of the `analogy` of the lesson ("Picture it"). A cook at a stove is a worker thread. A rail
of order tickets is the queue. A closed door with a red sign is the rejection. A plain block (`O.box`) is the last choice.

- The objects are in `site/kit/things.js`: `O.things.<name>(cx, cy, opts)`. The table at the top of that file gives
  each size and each option. `build/origin/things-light.png` shows each object.
- `opts.s` is the size. Use 1 in the wide drawing and 0.75 to 0.85 in the phone drawing.
- `opts.flip` gives the mirror image. A mirror pair of a scene is one object and its flip.
- `opts.m` is the material. Keep one hue for one role in all figures of the lesson.
- `O.things.trim(name, side, opts)` gives the px to cut from an arrow. The side is `'+u'`, `'-u'`, `'+v'` or `'-v'`.
  A back side (`'-u'`, `'+v'`) cuts more, because the object hides the floor behind it.
- A person is `O.things.person(cx, cy, role, k, opts)`, not `O.character`: its colours pass `site/validate.py`.
  Put the person one step behind an object: a person behind a stove is a cook, behind a counter a clerk.
  `hat: 'cook'` adds the hat, and `m: 'mint'` makes the clothes mint. Use three people at most.
- A tag names the thing and its meaning: "Rail for 2 orders: work queue". On a phone it is shorter: "Rail of 2: queue".
- Give the two tags of a mirror pair almost the same length. If not, `figshot.cjs` reports `OFFCENTRE`.

The layout decides if the links read well. `figshot.cjs` does not see a link that ends on empty floor, so look.

- Put a tall object (`door`, `board`, `rail`, `cabinet`, `lockers`) at the back, on the centre line. Put the people
  and the low objects in front of it, as a mirror pair. Then each link reaches the tall object from the front.
- Each link ends 8 to 14 px from the outline of its object, at both ends, in the wide and in the phone drawing.
- In the phone drawing each link shows 36 units of line or more outside its step mark. No arrowhead touches a mark.
  If there is no room, move the objects, make them smaller, or leave the link out and let the legend say it.
- The accent is on a thing of the scene: the tag of an object, or one step mark. No tag is without an object.
- Each word in a note names a thing that the scene shows.
- `brief/gen/iso/co-10.js` and `co-11.js` are models of this layout.

| Object | It stands for | Material |
|---|---|---|
| `person` with `hat: 'cook'`, `stove`, `oven` | a worker thread at its work | mint |
| `person`, `counter`, `register`, `phone` | your code, a caller, a blocking call | sky, stone |
| `rail`, `ticket`, `board` with `kind: 'slips'` | a queue, one task, the tasks that wait | lilac, peach |
| `door`, `sign`, `gate` | a rejection, a limit, a `volatile` flag, permits | stone, red or green sign |
| `padlock`, `hook` | a lock, the key of a monitor, the tokens of a semaphore | butter |
| `book`, `board`, `cabinet`, `lockers`, `tray` | shared data, the heap, a map with bins, a buffer | lilac, butter, stone |
| `bench`, `table` | the wait set, a place where work waits | stone |
| `bell`, `clock` | `notify`, a timer, a schedule | butter, stone |
| `belt`, `loaf`, `parcel`, `dish`, `bin`, `car` | a stream, an item, a message, a result, a dropped item, a carrier | stone, peach, sky |

## The stage: the lesson in steps, at the top of the page

The stage is one isometric scene with controls. It is the first thing under the head of the lesson, before
"Before you start". It gives the full lesson in steps: one step for each part. The learner goes through the steps
with previous, next, replay and play, or with the keys left, right and space. Each step has a link to its part.
The pilot is conc-03: `brief/gen/conc03_stage.py`. Copy its form.

The stage is the optional key `stage` of the record. A lesson with no `stage` has no stage, and nothing else changes.
The engine is in `site/stage/`: `bundle.js` and `library.js` are copies from the course "AI Engineer from Zero",
`things-jvm.js` has the objects of this course, and `player.js` reads the data. Do not change `bundle.js` or `library.js`.
The stage has no voice.

### The shape of `stage`

Write the data in a file next to the generator (`brief/gen/<id>_stage.py`, with `STAGE = {...}`) and add
`L["stage"] = STAGE` in the generator before it writes the record.

```python
STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],   # the 3 questions of the fact chips
    "alt": "An isometric floor with two cashiers and one paper tally.",  # for a screen reader
    "legend": [["a write", "req"], ["a read", "back"]],                # the dots that move: [words, packet kind]
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},   # [x, y, width, height]
    "slots": {"top": {"wide": [0, -154], "phone": [0, -196]}},         # the places of the notes
    "things": {
        "tally": {"kind": "Tally", "at": [-4, 4], "phone": [-7, 7], "name": "Paper tally", "tag": "over"},
        "a": {"kind": "Person", "at": [-4, -7], "phone": [-7, -1], "name": "Cashier A", "opts": {"face": "right"}},
    },
    "links": {"at": ["a", "tally", {"heads": "both"}]},                # [from, to, options]
    "steps": [
        {"part": 0,                                                    # the index of the part in `sections`
         "title": "Two cashiers add to one tally, and the total is too low",
         "chips": ["`count++` on two threads", "Each thread adds 1,000,000", "395,729 lost, with no error"],
         "callout": ["next", "Rule", "Make the code correct first."],   # optional, on one or two steps
         "show": ["tally", "a"],                                       # the things of this step
         "set": {"tally": {"total": "41"}},                            # options of a thing for this step
         "beats": [
             {"say": "Two cashiers share one paper tally, as two threads share one counter.",
              "mark": ["tally"],                                       # the thing that the sentence is about
              "move": [["at", "req", 0], ["at", "back", 900, "back"]], # [link, packet kind, delay in ms, "back"]
              "notes": [["top", "the tally is the shared counter", "sand"]]},   # [slot, words, tone]
         ]},
    ],
}
```

- A place is `[u, v]`: cells along the two axes from the middle of the floor. One cell is 14 units to the side.
  Node `(u, v)` mirrors node `(-v, -u)`. Two things with a link have the same `u` or the same `v`.
- `phone` is the place in the phone drawing. `None` leaves the thing out of the phone drawing.
- `"tag": "over"` puts the name above the thing. Use it for the upper object.
- A beat is one sentence of the step. A step has one or two beats. A beat can also have `add` and `remove`
  (things), `set`, `links` (`{"id": "off"}`, or `solid`, `dashed`, `hide`) and `dim`.
- A slot shows the notes of the last beat that wrote to it. Put two notes at most in one slot. A note has 44
  characters at most.
- The tones of a note are `plain`, `sand` (a name from the analogy), `mint` (correct) and `danger` (wrong).
- The packet kinds are in `STAGE_PACKETS` of `site/validate.py`. Give one kind one meaning in the full stage.

### The objects

Use an object from real life, from the `analogy` of the lesson. `site/stage/library.js` has the catalog at its end
(`D.library`): each name, its options and its meaning in the first course. In this course the objects stand for these:

| Object | In this course |
|---|---|
| `Person` | a thread, or a person who uses the program (a cashier, a cook, a clerk) |
| `Tally` | one shared variable: a counter, a balance, a list of records (`total` shows its value, 5 characters at most) |
| `Pen` | a lock: one pen in a holder (`state`: `in` or `out`) |
| `Till` | the own work of one thread, next to its person |
| `Conveyor` | a queue between threads, a pipeline |
| `Ledger` | a log, a journal, a file that only grows |
| `Gate` | a check before an action, a barrier (`state`: `closed` or `open`) |
| `Bucket` | a number of permits: a semaphore, a rate limit |
| `Trays` | the buckets of a hash table, partitions |
| `Shelf` | stored objects: the heap, a cache |
| `Stack` | layers, where each layer uses the layer below |
| `Table`, `Cylinder` | a table of a database, a database |
| `Server`, `Device` | a machine or a JVM process, a client |
| `Container` | a jar, an image, a package |
| `Form`, `Receipt` | a class file or a schema, a result with its parts |
| `Stopwatch`, `Hourglass` | a measured time, a wait |
| `Gauge`, `Scales`, `Coins` | a value against a limit, a comparison, a cost |
| `Dice` | a result that changes from run to run |
| `Signpost`, `Funnel` | a dispatcher, many in and few out |
| `Vault`, `Key` | secrets, a permit or a token |
| `Lens` | a close look: a profiler, a debugger |
| `Block` | a plain block: the last choice |

If the analogy needs an object that is not there, add it to `site/stage/things-jvm.js` in the same way as `Tally`:
a function that draws it, an outline in `G`, and an entry in the catalog. Then add a row to this table.

### Rules of a stage

- One step for each part, in the order of the parts. `part` is the index of the part.
- The title of a step is a claim, not a topic: "Each cashier reads 41 and writes 42, so one sale is gone".
  It is not the title of the part. It has 64 characters at most.
- One scene for the full stage. The things stay in their places. A step shows, marks and moves them.
- That which moves is that which the part teaches. A read moves from the store to the thread. A write moves back.
- Each number in the stage is a number of the lesson text. The stage adds no new fact.
- Each step has the same three questions (`labels`) and three short answers (`chips`). The third answer is the risk.
- One or two steps have a callout with the rule. Not each step.
- Mark one thing in a beat, or the two things of a mirror pair.
- The main object is on the centre line. The wide drawing is 700 units and the phone drawing is 340 units.
- The words follow the text rules of the lesson. `site/validate.py` reads them.

### Checks of a stage

1. `python3 site/validate.py content/lessons/<id>.json` checks the shape, the objects, the numbers and the words.
2. `NODE_PATH=~/.cache/explainer-video/node_modules node site/stageshot.cjs <id> <scratch folder>` draws each step and
   each beat, wide and phone, light and dark. It must print `0 problems`. It does not build the site.
3. Look at the two sheets. No label is cut. No label is on a link or on a label. The scene is balanced about its
   centre line. The marked thing is clear in each beat. Each object and each label is clear in the dark sheet.

## Other writers work at the same time

Up to five writers use this checkout and this computer together.

- Touch only the files of your lessons: `brief/gen/<id>.py`, `content/lessons/<id>.json`,
  `brief/retrofit/<id>.md`, and the lab folders of your lessons (`labs/<lab>/src/*/.../lNN/`).
- A Gradle run can wait for a lock of another writer. Wait, or run it again. Do not stop a Gradle
  daemon, and do not delete a `build` or `.gradle` folder.
- A time that you measure includes the load of the other writers. Run a timed demo three times, give
  the range, and say in the lesson that the times change with the load of the computer. Do not
  build a claim on a small difference between two times.
- Keep scratch files in your own folder under the scratchpad that your task names.

## Do not

- Do not run `site/build.py`, and do not run a git command. The coordinator builds, commits and deploys.
- Do not edit `site/`, `brief/gen/fig2.py`, a lesson of another writer, or a file in `web/` or `videos/`.
  If the kit lacks something, put a helper in your generator and say so in your report.
- Do not copy a number from the old lesson. Measure it again or remove it.

## Report (under 250 words)

For each lesson: the parts and their figure titles, the measured facts that changed from the old
lesson, the minutes estimate, the validator result, lab code changes with test results, and what you
did not test.
