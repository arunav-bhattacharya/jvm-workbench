## flow-05 Flattening and combining: flatMap, zip and combine

**Changed.** Five parts in place of four. The old section on `zip` and `combine` also had `merge` and
the sentence "one source that fails cancels the others": that is now part 5, with a new demo,
`OneFails`. The video stays at index 1, with the three `flatMap` operators. The opening, the closing
and the aside are gone; the question of the aside ("Do I need a flatMap operator?") is now in "In your
work", with the sentence of the documentation. New: "Before you start", one figure for each part (part
1 is an isometric scene, `brief/gen/iso/flow-05.js`; four flat ones: two time lines with marks, one bar
figure and one flow of three events), the analogy, the mistake, "In your work". New facts: ten dishes
on four burners have a run (old: only in the lab test), 1,000 ms and 300 ms; with the default limit of
16, ten dishes were done at 100 ms; `flatMapMerge(1)` took 1,000 ms; `buffer(10)` and `buffer(3)` after
`combine` are rows of the demo (old: an edit of the file); `merge` of two doors with its times; one
flow that fails in `merge`, `combine` and `flatMapMerge`, with the exception of each side. Changed
facts: Reactor's `concatMap` ended after 631 to 641 ms, and order 2 came at 208 to 218 ms (old: "also
finishes at 600 ms"); Reactor's `combineLatest` gave its last line after 1,096 to 1,108 ms (old: "at
about 1,050 ms"); the Reactor twin of `Burners` ended after 464 to 479 ms and 817 to 838 ms (old:
"about 450" and "about 800"). The takeaway orders of the old `merge` example are now orders by phone.
The worked example now has a demo (`Ticket`) and five steps. The lab has three hints in place of
four. The minutes are 70 (old: 35).

**Lab code** (all in `labs/flows/src/demo/.../l05/`; no file in `main`, `solution` or `test` changed).

- `Burners.kt`: a first block with ten dishes of 100 ms (five rows: `map`, the cooking in the lambda,
  the cooking in the returned flow, the default limit, a limit of 1). `BurnersJava.java`: the same
  block with two rows.
- `FlatMapTrio.kt`: a last block with the flows of the quick check of the video (900, 600 and 400 ms).
- `SlowBoard.kt`: rows for `buffer(10)` and `buffer(3)`, and a block with two flows that never suspend.
  `SlowBoardJava.java`: the block with two sources that never wait.
- New: `OneFails.kt` and `OneFailsJava.java` (`merge` of two doors; then one flow fails in `merge`, in
  `combine` and in `flatMapMerge`; the Java twin with Reactor, in real time).
- New: `Ticket.kt` and `TicketJava.java` (the worked example: `cookAll`, a `catch` in the lane, a
  `catch` after `flatMapMerge`, `mapConcurrentOrdered` for n = 2, 3, 4 and 8; the Java twin with
  `onErrorResume` and `flatMapSequential`).
- The four Java twins: the column "(about N)" is gone, because it gave 450 and 500 for the same event
  in two runs.
- `OvenDial.kt`: no change.
- `:flows:solutionTest` for `l05`: 8 of 8 pass (2 runs). The stubs fail 8 of 8.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21,
kotlinx.coroutines 1.11.0, Reactor 3.8.8; each demo 3 runs through Gradle).

- `BurnersKt`: ten dishes: 1,000 ms and 1 dish on the burners for `map` and for the cooking in the
  lambda; 300 ms and 4 for the cooking in the returned flow; 100 ms and 10 with the default;
  1,000 ms and 1 for `flatMapMerge(1)`; `DEFAULT_CONCURRENCY = 16`. Five dishes on two burners: the
  lambda at 0 ms for soup, salad and roast, the roast on the burner at 100 ms, done at 450 ms with 2;
  with the cooking in the lambda, 800 ms with 1; `mergeLanes(2)` the same lines as the library. The
  same in 3 runs. `BurnersJava`: 1,041 to 1,066 ms and 312 to 322 ms; 464 to 479 ms and 817 to 838 ms.
- `FlatMapTrioKt`: `flatMapConcat` 0, 300, 600, done at 800; `flatMapMerge` 0, 100, 200, done at 400;
  `flatMapLatest` the same, with `ChildCancelledException` at 100 and 200; with `buffer()`, done at
  600; the last block 900, 600 and 400 ms. The same in 3 runs. `FlatMapTrioJava`: `concatMap` order 2
  at 208 to 218 ms, order 3 at 417 to 433 ms, done after 631 to 641 ms; `flatMap` 415 to 431 ms;
  `switchMap` 424 to 428 ms.
- `OvenDialKt`: `zip` 2 lines (250 and 550 ms), reading 152 at 350 ms, `AbortFlowException`;
  `combine` 6 lines from `152 of 180` at 250 ms to `160 of 200` at 600 ms; no line with a dial that
  is never turned. The same in 3 runs. `OvenDialJava`: the same pairs and lines; reading 152 at 208 to
  216 ms with `Flux.zip`.
- `SlowBoardKt`: 1, 3, 5, 7, 9, 10 at 10 to 510 ms; the thermometer emits 5 at 120 ms and 10 at
  330 ms; `conflate()` 1 and 10; `buffer(UNLIMITED)` and `buffer(10)` 10 values at 1,010 ms;
  `buffer(3)` 8 values at 810 ms; `[a0b0, a1b1, a2b2]`. The same in 3 runs. `SlowBoardJava`: 10
  lines, the last after 1,096 to 1,108 ms; `[a2b0, a2b1, a2b2]`.
- `OneFailsKt`: `phone-0` at 70, `table-0` at 100, `phone-1` at 140, done at 300; with a failure at
  210 ms, `table ended: JobCancellationException: Parent job is Cancelling` and `IllegalStateException`
  for the caller, in `merge`, `combine` and `flatMapMerge`. The same in 3 runs. `OneFailsJava`: `table
  ended: cancelled` and the same exception, at 210 to 220 ms.
- `TicketKt`: 10 plates at 300 ms with 4 on the burners; `bread for salad at 100, roast at 200, soup
  at 300`; `bread basket at 100`, with `JobCancellationException` for soup and roast at 100 ms;
  1,000, 700, 500 and 300 ms for n = 2, 3, 4 and 8, with n on the burners. The same in 3 runs.
  `TicketJava`: 320 to 325 ms; `flatMapSequential` 1,050 to 1,065 ms, 535 to 540 ms and 316 to 329 ms.
- Lab, with temporary code in the stub files (the stubs are back in their first state): with a
  correct `cookAll`, 5 of 8 tests fail; with a `catch` after the operator and `zip` in `ovenGaps`, the
  tests show `(?, substitute, 100)` and `[(250, 150/180), (550, 152/200)]`.
- Read in the sources jars: `operators/Merge.kt`, `internal/Merge.kt`, `internal/Combine.kt`,
  `operators/Zip.kt` and `Annotations.kt` of kotlinx.coroutines 1.11.0; `Flux.java` and `Queues.java`
  of reactor-core 3.8.8.

**From a source, and not from a run** (the text says so, or the box "Go deeper" says so).

- The default concurrency of Reactor's `flatMap`, 256 (`Queues.SMALL_BUFFER_SIZE`).
- The message of `flatMapMerge(0)`, the system property `kotlinx.coroutines.flow.defaultConcurrency`,
  the two annotations and their level, "buffered by default", `combineTransform`.
- `flatMapLatest` waits for the cleanup of the cancelled flow (the source of `transformLatest`; the
  run is in the lesson on buffers).

**Removed.**

- "82 outer values had been pulled", 18 with `buffer(0)` and 1 with `flatMapConcat`, and the guess
  of the split. No run.
- The text `ChannelFlowMerge[concurrency=4, capacity=0]`, and the two runs with the system property
  (`=0` and `=4`). No run.
- "Reactor asks its sources for values ahead of time" and "Reactor 3.8's `concatMap` asks for one at
  a time". No run of the demand. The lesson gives the times of the Reactor twins.
- The quiz question with `from: rx-03`. The new question from an earlier lesson is on `emit` and
  `flatMapConcat`.
- The three "Check yourself" questions (the fixed version with two burners is now the first step of
  the box; the dial at 0 ms has no run; `buffer(10)` is now a row).
- The words "slate" and "tray" for `combine`. The lesson says what the source does.
- The failure of `combine` in the box "Go deeper": it is now part 5, with a run.

**Not tested.** The number of failed tests after a correct `cookAllOrSubstitute` and before
`ovenGaps`. "The timer of the Reactor source ran while the first dish cooked": the lesson reads this
from the time of order 2 (208 to 218 ms), with no probe of the timer. The Java code in the text of
part 1 and in the drill is a sketch with a blocking stove. The minutes (70) are an estimate: 13 to
read, 22 for the boxes, 15 for the lab, 5 for the questions, 5 for the drill, 6 for the video, and
time for the worked example.

**Scene.** Part 1 uses `O.things.counter` with a `ticket` on it (the pass), two `stove` objects
(one and its flip), a round `table` with a `dish`, and three persons (a head cook in sky, two helpers
in mint). No plain block. The accent is on the tag of the pass. The two links from the stoves to the
table have no step mark. The shortest link of the phone drawing shows 56.8 units outside its mark.
Missing object: one burner. The scene has one stove for each burner.

**Video `flow05-lanes` (`videos/captions/Flow05Lanes.vtt`), at section index 1: spoken lines that
the lesson no longer gives.**

- "Like the cook from the first lesson ..." and "That's the next lesson." The lesson names those
  lessons by their subjects, and the burnt dish is now in part 5 of this lesson.
- "Put buffer in front, and he leaves orders on a shelf: 600 milliseconds." The 600 is right. The
  lesson on buffers now says a belt, and not a shelf.
- "the default is 16, Reactor's is 256." The 16 has a run. The 256 is now from the source of Reactor.
- No number is wrong: 1,000 and 300; 450 and 800; 300, 800, 600, 400 and 400; 900 and 600 in the
  quick check are the results of the new runs.

### Figures, second pass

The lesson has no isometric scene now, and `brief/gen/iso/flow-05.js` is deleted.

- Part 1: isometric scene -> compare. Reason: the same ten dishes in two versions, on four burners and in time (question 3).
- Part 4: chart -> none. Reason: the table has the same four rows and also gives the readings.
