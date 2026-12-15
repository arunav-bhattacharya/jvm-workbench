## pat-10 Visitor, Iterator, Mediator and Memento

**Changed.** Seven parts in place of four. Visitor is parts 1 to 3: how a call finds its code, the cost of a new kind or job,
and the `switch` that takes its place. The video stays at part 1 (section index 0). Iterator is parts 4 and 5, because pages and
a walk that stops early are two ideas. Memento (part 6) and Mediator (part 7) each have a part. The opening and the closing are
gone. New: "Before you start" (pat-06, pat-09, pat-08), the analogy, "In your work", the mistake, a box for each part, six figures.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The milk picks the method, and the visitor has the code | Sequence, flat | Question 4: the box, the visitor and the milk talk in turns, and the two calls in that order are the idea. Questions 1 to 3 are "no". |
| 2 | A visitor cuts the table by job, so a new job is one new class | Compare, flat | Question 3: the same table of code with two plans. |
| 3 | (no figure) | None | The part compares code for the same job, and the code block shows it. The table of part 2 shows the cost. |
| 4 | The iterator sees an empty page and asks for one more | Sequence, flat | Question 4: the loop, the iterator and the warehouse talk in turns. |
| 5 | The reader leaves after one item, so the walk never closes the connection | Flow, flat | Question 5: one walk goes through stages. A bar takes the place of the last arrow. |
| 6 | If the photo shares the list, restore gives an empty shelf | Compare, flat | Question 3: the same save and restore with a copy and with one list. |
| 7 | The dispatcher is between the parts, so the bike does not know the van | System, isometric | Question 6: "between" is the idea. The parts have a place around the desk. Questions 1 to 5 are "no": it is about who knows whom, and not about the order of two messages. |

**Scene** (part 7, `brief/gen/iso/pat-10.js`). An X: the dispatcher in the center, the stock room and the counter at the back,
the bike rider and the van at the front. Objects: table, telephone, cabinet, register, parcel, van, two persons. Phone links: 69
to 81 units, and 49 units or more are visible. Missing object in the kit: a bicycle (a person with a parcel takes its place).

**Lab code** (all in `labs/patterns/src/demo/.../l10/`; no file in `main`, `solution` or `test` changed).

- New, with Kotlin twins: `StoppedWalkDemo` (part 5), `DispatcherDemo` (part 7), `GoodsJobsDemo` (part 3 and the worked
  example), `RemoveInWalkDemo` ("If you want more").
- `:patterns:solutionTest` for `l10`: 9 of 9 pass. The stubs fail 9 of 9. In a copy: 4 pass with only `pagedSequence`, and 7
  pass with `save` and `restore` too, as lab steps 2 and 3 say.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with `--offline`). No
output changes from run to run. The changes of the boxes ran in a copy of the lab module.

- `VisitorVsSwitch`: 1060 cents two times. With `Frozen`: javac has three rounds (1, 1 and 2 errors), Kotlin shows 3 at once.
- `PagingDemo`: 1 page for two items, 3 pages for three items. With `if`, Java prints `all: [rye bread, jam]`.
- `StoppedWalkDemo`: 3 pages and then 6; four times `open`, three times `closed`. With `take(3)`, Kotlin still has three.
- `MementoDemo`: `restored: [rye bread] sign=`, and `restored: [] sign=` with no copy in `save`.
- `DispatcherDemo`: the van and the counter. With 5 kg, the bike rides. With one more rule, the counter sends two texts.
- `GoodsJobsDemo`: 450, 120 and 570 cents. With the two cases exchanged: a javac error, and 270 cents in Kotlin 2.4.21, with
  no warning in a full compile with no cache.
- `delay` in `sequence`: a compile error. `RemoveInWalkDemo`: `[jam, milk]`, and `ConcurrentModificationException`.

**Facts that changed.** The worked example and the mediator had no code in the labs; now they run. The text now says that a
sequence also stays open after `take(3)` of three items. The order of the cases is a trap in Kotlin only.

**From a source, and not from a run.** `ElementVisitor.visitUnknown` (Java SE 25 API). The sentence about the Visitor pattern
(design notes of the Amber project). `finally` in `iterator` (Kotlin API; also measured).

**Removed.** ASM as an example of a library with visitors: I did not read its source. The video has it.
`Stream.iterate` for simple cases, and a history that saves a copy now and then and plays the changes again: no run and no
source. The word "originator": the text says "the shelf".

**Not tested.** The page was not built: the figures were checked with `figshot.cjs` (0 problems, light and dark). The minutes
(75) are an estimate.

**Video (`videos/captions/Pat10*.vtt`): spoken lines that are now wrong.** None. All prices and messages are the same.
