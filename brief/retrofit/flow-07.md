## flow-07 Hot flows in depth: SharedFlow, StateFlow and sharing

**Changed.** Five parts in place of four. The old section on sharing also had the read of `.value`, the
failure of the upstream and the share in each call: they are now part 5, with a new demo,
`SharingTraps`. The video stays at index 0, with one buffer for all subscribers. The opening and the
closing are gone. New: "Before you start", one figure for each part (part 1 is an isometric scene,
`brief/gen/iso/flow-07.js`; four flat ones: bars, two rows of cards, one time line and one flow of
events), the analogy, the mistake, "In your work". The facts of part 5 and of the worked example had
no demo, and now have a run: the handler gets the failure and the screen waits; `retry` above
`shareIn`; 50 callers (50 coroutines and 500 reads, against 1 and 10); the order rail with three
strategies; 65 calls of `emit` ahead of a station that stays on its first order; the pace of two
stations (464 and 399 orders in 20 s); the suspending `stateIn(scope)` at 300 ms. Changed facts: the
lambda of `update` ran 950,198 to 1,019,285 times (old: 807,072 and 1,405,098); the dessert station
now starts at 520 ms (old: 500 ms, the same instant as an order, and the result of that depends on the
scheduler); Reactor's `updateAndGet` count (3,674,799 to 4,469,291) is new. The quiz question from
flow-04 now asks for `shareIn` (65). The lab has three hints in place of four. The minutes are 70 (old:
40).

**Lab code** (all in `labs/flows/src/demo/.../l07/`; no file in `main`, `solution` or `test` changed).

- `FastAndSlow.kt`: two more blocks with 3 places (old: an edit of the file). `OneTape.kt`: a block
  with five values and no subscriber.
- `SharingTimeline.kt`: the block on `.value` is now in `SharingTraps`.
- New: `SharingTraps.kt` and `SharingTrapsJava.java`; `OrderRail.kt` and `OrderRailJava.java` (the
  worked example).
- `NoticeBoard.kt` and the four old Java twins: no change.
- `:flows:solutionTest` for `l07`: 25 of 25 pass (2 runs). The stubs fail 24 of 25. With the code of
  step 2, 5 fail; with step 3, 3 fail; with only `WhileSubscribed(5_000)` in `screenFeed`, 1 fails. The
  stubs are back in their first state.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21,
kotlinx.coroutines 1.11.0, Reactor 3.8.8; each demo 3 runs through Gradle). The Kotlin demos gave the
same output in 3 runs, but not block D of `NoticeBoard`.

- `FastAndSlowKt`: the table of part 1; `SUSPEND`: `emit(4)`, `(5)`, `(6)` at 1,000, 2,000, 3,000 ms; with
  `buffer(64)` all values and the last `emit` at 50 ms; 3 places: `[1, 2, 3, 4]` and `emit(5)` at
  1,000 ms. `FastAndSlowJava`: `[1]` and `[1]`; `[1, 2]` and `[1, 2]`; all six and `[1]`; all six and all
  six.
- `OneTapeKt`: the table of part 2; `emit` returned at 0, 100 and 200 ms; `[5]` for the late subscriber;
  `replayCache = [4, 5]`. `OneTapeJava`: `OK` and then `FAIL_OVERFLOW`; `FAIL_ZERO_SUBSCRIBER`;
  `onBackpressureBuffer(2)` and `replay().limit(2)` took six values.
- `NoticeBoardKt`: `[4.50, 4.500]`; `[t=0 tomato]`; `true`, `false`, `true`; 800,000 with 950,198,
  1,003,304 and 1,019,285 calls; `[0, 1, 0]` and `[0]`. `NoticeBoardJava`: 4,469,291, 3,755,397 and
  3,674,799 calls.
- `SharingTimelineKt`: the table of part 4; with `expire`, -1 in place of 111; with `stop0`, 3 starts
  (3 runs each, the same). `SharingTimelineJava`: 104 at 432 to 437 ms, the
  stop 510 ms after A left, 200 with no old value.
- `SharingTrapsKt`, `SharingTrapsJava`, `OrderRailKt`, `OrderRailJava`: the numbers of part 5 and of the
  worked example, the same in 3 runs, also for the two Java twins in real time.
- Read in the sources jar of kotlinx.coroutines 1.11.0: `SharedFlow.kt`, `StateFlow.kt`,
  `operators/Share.kt`.

**From a source, and not from a run** (the box "Go deeper" says so): `emit` calls `tryEmit` first; the
index of each subscriber; the cost of an `emit`; the places of `shareIn` and `buffer(b)` above it;
`resetReplayCache` on a `MutableStateFlow`; the `NoSuchElementException` of `stateIn(scope)`.

**Removed.**

- The size of the array of slots (2, 4, 8), the ring of the buffer, the lock, the four states of a
  `StateFlow` slot and its sequence number. They are private details with no run and no task.
- `SharedFlow.asFlow()` "new in 1.11.0", and `resetReplayCache()` "existing ones keep what they had". No
  run.
- "An upstream that fails before its first value ... also cancels the scope you passed". No run.
- "If nobody reads the failure the program stops" and the other lines on the scope: they are in the
  lesson on exceptions.
- The three "Check yourself" questions and the self-check of the worked example (it is now step 4, with
  a run).

**Not tested.** The Java class `OvenBoard` in "Compare" and the drill have no run; they are sketches. A
`SharedFlow` with three subscribers and 3 places (quiz question 1): the demo has three subscribers only
for the flow with no place, and the answer says so. The minutes (70) are an estimate: 13 to read, 23
for the boxes, 15 for the lab, 5 for the questions, 5 for the drill, 6 for the video, and the worked
example.

**Scene.** Part 1 uses `O.things.board` with two slips (the slate) and a cook in mint behind it, and two
`counter` objects with a waiter in sky (with a `dish`) and a diary keeper in lilac (with a `book`).
Three persons. The accent is on the tag of the slate. The shortest link of the phone drawing shows 57.4
units outside its mark. Missing object: a slate with written lines next to a house bell. The kit has a
counter bell, and it is not in the scene.

**Video `flow07-pump` (`videos/captions/Flow07Pump.vtt`), at section index 0: spoken lines that the
lesson no longer gives.**

- "give the diary keeper a shelf of his own": the lesson says a buffer. The 64 and the 50 ms are right.
- "So the lab's OvenBoard, which people only read, starts its hall board Eagerly." It is right only for
  the solution. The lab starts with `WhileSubscribed`, and the learner corrects it.
- "A goes off again at 6, and the stop comes at 11 ... it first gets the stale 111". The numbers are
  right. The lesson calls it the old value.
- No number is wrong: 1, 2, 3; 1, 5, 6; 1 second; 2.5, 4, 6, 11 and 14 seconds; 104, 111 and 200 are the
  results of the new runs.

### Figures, second pass

- Part 1: isometric scene, fixed. Reason: announcement 4 of the title was not in the drawing, and it has a tag now.
- Part 2: chart -> none. Reason: the table of seven rows has the same counts and also the values.
