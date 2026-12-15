## flow-04 Buffering: buffer, conflate, collectLatest and fusion

**Changed.** Six parts in place of four. The old section on the overflow policy had two concepts:
the three policies (now part 2) and the buffer with one place, `conflate()` and its trap (now part
3, with a new demo, `Conflate`). The old section on `collectLatest` had two: the wait for the
cleanup (now part 5) and the cancel behind a buffer (now part 6, with a new demo,
`CancelBehindBuffer`). The video stays with `buffer(n)`, at the same index 0. The opening and the
closing are gone. New: "Before you start", one figure for each part (part 2 is an isometric scene,
`brief/gen/iso/flow-04.js`; five flat ones: four bar figures and a time line), the analogy, the
mistake, "In your work". The picture of the lesson is now a belt with places (old: a shelf in a
hatch), because the scenes of two coroutine lessons have a shelf and a counter. New facts:
`buffer(10).conflate()` and `conflate().buffer(10)` let the producer emit all 200 values (old: no
count); `buffer(64, DROP_OLDEST)` showed 65 readings, 1 and 137 to 200; a `map` between two
buffers gives two channels, 32 ahead; two buffers by hand gave 8; a collector with `yield()` got 0
values after its cancel; Reactor got 0 values after a cancel, with and with no buffer; a cleanup
of 0 ms gives `emit 3` at 300 ms. Changed facts: Reactor's `switchMap` emitted reading 3 at 317 to
333 ms and ended at 619 to 643 ms (old: "at 100, 200 and 300" and "ends at 600"). The Reactor twin
of `conflate().map { draw(it) }` needs `concatMap(draw, 0)`: with a prefetch of 1, as the old
worked example had it, Reactor showed all three readings after about 1,020 ms. The worked example
now has a demo (`Pipelines`) and five steps. The lab has three hints in place of four. The minutes
are 70 (old: 35).

**Lab code** (all in `labs/flows/src/demo/.../l04/`; no file in `main`, `solution` or `test`
changed).

- `AheadProbe.kt`: a last block with `handMadeBuffer(3)` and two of them in sequence; two comments.
- New: `Conflate.kt` and `ConflateJava.java` (four rows on a stuck screen with the text of
  `toString()`; `conflate()` with a drawing of 300 ms and of 50 ms in virtual time; the Java twin is
  a queue with one place between two threads, in real time).
- `Fusion.kt`: four more rows (`flowOn(IO).buffer(5)`, `buffer(10).buffer()`, `buffer(10).buffer(5,
  DROP_LATEST)`, and `buffer(10).map { it }.buffer(20)`). The old lesson asked the learner to add
  one of them. It has no Java twin, as before: Java has no fusion of queues.
- `LatestJoin.kt`: the time of the cleanup is an argument (`-Pargs=150`; old: an edit of the
  file); the block on the cancel moved out. `LatestJoinJava.java`: the rounded time ("about 650")
  is gone, because it gave 300 and 350 for the same event in two runs.
- New: `CancelBehindBuffer.kt` and `CancelBehindBufferJava.java` (the old second block of
  `LatestJoin`, with the count in all and a row with `yield()`; the Java twin with Reactor).
- New: `Pipelines.kt` and `PipelinesJava.java` (the worked example: five chains in virtual time;
  four Reactor chains in real time).
- `DropPolicies.kt`, `DropPoliciesJava.java` and `AheadProbeJava.java`: no change.
- `:flows:solutionTest` for `l04`: 11 of 11 pass (3 runs). The stubs fail 11 of 11.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21,
kotlinx.coroutines 1.11.0, Reactor 3.8.8; each demo 3 runs through Gradle; the output is in the
scratchpad folder `w/flow-04`).

- `AheadProbeKt`: 0, 1, 2, 11, 11, 65 and 200, each with `eaten: 200`; 4 and 8 for the buffers by
  hand; with `-Pargs=8`, `buffer()` gave 9. `AheadProbeJava`: 1, 2, 11, 65. The same in 3 runs.
- `DropPoliciesKt`: 200 readings; `[1, 191 ... 200]`; `[1 ... 11]`; `[1, 200]` two times; `[1, 2]`.
  `DropPoliciesJava`: the same two lists, `[1, 200]`, `[1]`, and 11 readings with `ERROR The
  receiver is overrun by more signals than expected (bounded queue...)`. The same in 3 runs.
- `ConflateKt`: `[1, 200]` for `conflate()`, `buffer(Channel.CONFLATED)` and
  `buffer(onBufferOverflow = DROP_OLDEST)` (`capacity=0`, `capacity=0`, `capacity=-2`); 65 readings
  for `buffer(64, DROP_OLDEST)`; `[1, 3]` at 700 ms and `[1, 2, 3]` at 350 ms. The same in 3 runs.
  `ConflateJava`: `[1, 200]`; `[1, 3]` after 713 to 726 ms; `[1, 2, 3]` after 372 to 393 ms.
- `FusionKt`: `capacity=-2` and 65 two times; `capacity=30` and 31; `capacity=0, DROP_OLDEST`, 200
  ahead, 2 received; `capacity=10, DROP_OLDEST`, 200 ahead, 11 received; `context=Dispatchers.IO,
  capacity=5` and 6 two times; `capacity=10` and 11; `capacity=5, DROP_LATEST`, 6 received;
  with a `map` between, `capacity=20` and 32. The same in 3 runs.
- `LatestJoinKt`: `emit 3` at 350 and `done 3` at 700; with `-Pargs=150`, 450 and 900; with
  `-Pargs=0`, 300 and 600. The same in 3 runs. `LatestJoinJava`: `emit 3` at 317, 333 and 319 ms,
  `done 3` at 627, 643 and 619 ms.
- `CancelBehindBufferKt`: 0, 9, 63 and 0 values after the cancel; 0 with `yield()`.
  `CancelBehindBufferJava`: 0 in each of three rows. The same in 3 runs.
- `PipelinesKt`: `[1, 2, 3]` at 1,200 ms with `map`; at 1,000 ms with `buffer(0)` and with
  `buffer()`; `[1, 3]` at 700 ms with `conflate()`; `[3]` at 600 ms with `mapLatest`. The same in
  3 runs. `PipelinesJava`: `concatMap`, `[1, 2, 3]` after 1,018 to 1,030 ms; `onBackpressureLatest`
  with a prefetch of 1, `[1, 2, 3]` after 1,017 to 1,022 ms; with a prefetch of 0, `[1, 3]` after
  719 to 725 ms; `switchMap`, `[3]` after 626 to 638 ms.
- Lab, with temporary code in the stub files (the stubs are back in their first state): with the
  solution of `Shelf.kt`, 6 of 11 tests fail; with the three functions for readings too, 2 fail,
  with `[1, 200]` and `expected: 65 but was: 200`.
- Read in the sources jar of kotlinx.coroutines 1.11.0: `Context.kt` (the documentation of
  `buffer` with its sketch, its `require` calls, the documentation of `conflate`),
  `ChannelFlow.kt` (`fuse`), `Channel.kt` (the factory function, the default of 64, the property),
  `Merge.kt` (`ChannelFlowTransformLatest`, `mapLatest`), `Collect.kt` (`collectLatest`),
  `Channels.kt` (`emitAllImpl`).

**Removed.**

- Reactor's `limitRate(10)` ("the source got 10 ahead", "asks for 8 more at 75%"). No run.
- The texts `ChannelFlowBuilder[capacity=-2]`, `ChannelFlowTransformLatest[capacity=-2]` and
  `ChannelFlowMerge[concurrency=16, capacity=-2]`. No run. The lesson keeps what the source of
  `mapLatest` says.
- The message of `buffer(-5)` as a quote, and `@DelicateCoroutinesApi` for the system property.
  The first has no run and is now given in the words of the lesson. The second is not in the lesson.
- The quote of the documentation of `Channel` on `BUFFERED` with a different policy. The lesson
  gives the branch of the factory function, and the run with `[1, 200]`.
- "A cancelled block may have written half a line" (a log with `collectLatest`). No run: the
  lesson says only that a cancelled block does not complete its line.
- The lab hints "if `shelf(10)` reports 0 emits" and "if a `shelf` test hangs and then times out".
  No run of the two wrong versions. The hints now give the structure.
- The quiz question with `from: rx-07` (Reactor's bounded buffer). The fact stays in part 2, in the
  compare block and in a card. The new question from an earlier lesson is on `flowOn` and `buffer`.
- The try steps that asked for an edit of a demo file (a row in `Fusion`, `delay(150)` in
  `LatestJoin`). They are now a row and an argument.

**Not tested.** The memory of `buffer(Channel.UNLIMITED)`: the lesson says only that it has no
limit. A write into a log from `collectLatest`. "A source can ignore `request(n)`" in the compare
block is from the Reactor model, with no run in this lesson. The two `require` messages of
`buffer`. `conflate()` on a `StateFlow` (from the documentation). The Java code of the worked
example for the plates and for the scale is a sketch. Why the counts after a cancel are 9 and 63,
and not 10 and 64: the lesson gives the counts and the source of the loop, and no more. The
minutes (70) are an estimate: 14 to read, 23 for the boxes, 14 for the lab, 5 for the questions, 5
for the drill, 5 for the video, and time for the worked example.

**Scene.** Part 2 uses `O.things.belt` (five loaves on it), `stove`, `table` (round), `dish`,
`bin` and two persons (a cook in mint, a diner). No plain block. The accent is on the tag of the
bin. The link from the belt to the bin has no step mark: the two marks are on the other links. Missing objects:
a dumpling (the belt carries loaves), and a phone in the hand of the diner.

**Video `flow04-belt` (`videos/captions/Flow04Belt.vtt`), at section index 0: spoken lines that
the lesson no longer gives.**

- "It's the wall with a hatch from lesson 3." and "buffer(0) turns lesson 1's dinner, 1,200
  milliseconds, into 1,000." The lesson names those lessons by their subjects. The numbers 1,200
  and 1,000 are now from three readings in `Pipelines`, in the worked example.
- "Put a shelf in the hatch ..." and each line with "shelf" and "spots". The lesson says a belt
  with places.
- "In Java ... Reactor's onBackpressureLatest keeps only the newest reading." This is right for a
  stuck subscriber (`[1, 200]`). In front of `concatMap(draw, 1)`, Reactor showed all three
  readings; the lesson uses a prefetch of 0.
- No number is wrong: 0, 1, 11 and 65; 200, 1 with 191 to 200, 1 to 11, 1 and 200; 31; 350, and
  700 in place of 600 are the results of the new runs.

### Figures, second pass

The lesson has no isometric scene now, and `brief/gen/iso/flow-04.js` is deleted.

- Part 2: isometric scene -> compare. Reason: the same full buffer with three policies, and the scene had one (question 3).
