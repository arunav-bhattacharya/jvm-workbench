## flow-02 Inside flow { }: the three checks, and how operators are built

**Changed.** Six parts in place of four. The old section on `SafeCollector` had two concepts: the
three checks (now part 2, at the same index 1, with the video), and the context check with its five
cases (now part 3). The old section on `take` had two: the stop with an exception (now part 5) and
the `catch` that takes that stop (now part 6, with a new demo, `PoliteLoop`). The opening and the
closing are gone. New: "Before you start", one figure for each part (part 2 is an isometric scene,
`brief/gen/iso/flow-02.js`; five flat ones: a comparison, a list of five cases, two bar figures and
a sequence), the analogy, the mistake, "In your work". The three checks are now in the order of the
source: active, an earlier failure, the context (old: the context was number 2). New facts: one
`emit` that breaks rules 2 and 3 gets the message of check 2; the message of `launch { emit }`; the
class names of `map`, `take(1)` and `cancellable()`; `flow { }.cancellable()` is the same object;
an inner `take(3)` does not keep the exception of an outer `take(1)`; 1,000 `emit` calls and 1,000
warnings with a `catch` around `emit`, and 1 call with `try` and `finally`; Reactor with the same
loop: 0 warnings, 999 `next` calls after the cancel. The worked example now has a demo
(`CatchWhereItFails`). The lab has three hints in place of five. The minutes are 70 (old: 35).

**Lab code** (all in `labs/flows/src/demo/.../l02/`; no file in `main`, `solution` or `test`
changed).

- New: `ThreeChecks.kt` and `ThreeChecksJava.java` (one block for each check, and a block that
  breaks rules 2 and 3 in one `emit`; the Java twin is a checker written by hand, on threads).
- `Invariants.kt`: a fifth row, `launch { emit(1) }`. The old lesson asked the learner to add it.
- `CancelTable.kt`: the argument `yield` makes the collector call `yield()` after each value (old:
  an edit of the file); the class names of `map`, `take(1)` and `cancellable()`; the line `flow {
  }.cancellable() is the same object`. An import that was not used is gone.
- `TakeFirst.kt` and `TakeFirstJava.java`: `single()`, three flows with no value, and a block with
  two `take` calls.
- New: `PoliteLoop.kt` and `PoliteLoopJava.java` (1,000 dishes, `take(1)`, a `catch` around `emit`;
  then `try` and `finally`; the Java twin with `Flux.create`).
- New: `CatchWhereItFails.kt` and `CatchWhereItFailsJava.java` (the worked example).
- `TransparencyTrap.kt` and `Toy.kt`: a heading and a comment name the toy flow by its subject.
- `:flows:solutionTest` for `l02`: 14 of 14 pass (3 runs). The stubs fail 14 of 14 (11 with
  `NotImplementedError`, 2 with an assertion on that error, and `batchIds` with a wrong list).

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21,
kotlinx.coroutines 1.11.0, Reactor 3.8.8; each demo 3 runs through Gradle; the output is in the
scratchpad folder `w/flow-02`).

- `TransparencyTrapKt`: `flow { }` printed two `SORRY` lines and `eaten=[soup]`; the toy flow one
  `SORRY` line and `eaten=[soup, roast]`; the third block `cause=null suppressed=[]`. The Java
  twin: `eaten=[soup, roast]`. The same in 3 runs.
- `ThreeChecksKt`: `JobCancellationException: StandaloneCoroutine was cancelled`; `Flow exception
  transparency is violated`; `Flow invariant is violated` with the thread `main` in the two lines
  before it; the last block printed the transparency message. The Java twin: three refusals of the
  hand-written checker. The same in 3 runs.
- `InvariantsKt`: the raw `Flow` ran its collector on `DefaultDispatcher-worker-1`;
  `withContext(IO)` and `withContext(CoroutineName)` failed; `withContext(Empty)` and
  `coroutineScope` collected 1; `launch` failed with `Emission from another coroutine is detected`.
  `InvariantsJava`: `kitchen-io`. The same in 3 runs (the numbers after `@` change).
- `CancelTableKt`: `[1, 2, 3]` for `flow { }`, `cancellable()` and `transform`; `[1, 2, 3, 4, 5]`
  for `asFlow()`, `flowOf` and `map`; with `yield`, `[1, 2, 3]` in each row. The class names as in
  the lesson. `CancelTableJava`: `[1, 2, 3]` and `[1, 2, 3, 4, 5]`. The same in 3 runs.
- `TakeFirstKt`: after `got 2`, `emit threw ...AbortFlowException`, `finally`, and `onCompletion`
  with that cause; `first()` after `emit 1`; `first { it > 2 }` after `emit 3`; `single()` threw
  `IllegalArgumentException: Flow has more than one element` in `emit 2`; the three messages of
  `NoSuchElementException`; two takes printed `got 1` and no `went on` line. `TakeFirstJava`:
  `finally cancel` in each block, `IndexOutOfBoundsException` for `single()`. The same in 3 runs.
- `PoliteLoopKt`: `got=[1], emit calls=1000, warnings=1000`; warning 1 is `AbortFlowException`,
  warning 2 the transparency error; then `emit calls=1, finally ran 1 time`. `PoliteLoopJava`:
  `next calls=1000, warnings=0`, 999 calls after the cancel. The same in 3 runs.
- `CatchWhereItFailsKt` and its Java twin: `eaten=[soup, roast], sent back=1, skipped=1`, and `no
  plate is lost`. The same in 3 runs.
- Lab, with temporary code in the stub files (the stubs are back in their first state): the
  solution of `Cancellation.kt` makes 7 of 14 tests pass; a `SafeToyCollector` with no check 2
  fails two tests, one with `["soup", "roast"]`.
- Read in the sources jar of kotlinx.coroutines 1.11.0: `Builders.kt` and `Flow.kt` (`SafeFlow`,
  `AbstractFlow.collect` is final), `SafeCollector.kt` (the order of the checks,
  `DownstreamExceptionContext`, `ContinuationImpl`), `SafeCollector.common.kt` (`checkContext`,
  `transitiveCoroutineParent`, `unsafeFlow`), `Transform.kt`, `Limit.kt` and `Builders.kt` (the
  import `unsafeFlow as flow`), `Emitters.kt` (`transform`, `onStart`, `onCompletion`, `onEmpty`),
  `Limit.kt` (`take`, `emitAbort`, `collectWhile`), `Context.kt` (`cancellable`), `Reduce.kt`.

**Removed.**

- "With `while (true)` it never stops" (a `catch` around `emit` under `take`). No run: a demo of it
  does not end.
- "A chain of them costs one nested call per value and no checks" (the operators on `unsafeFlow`).
  No run in this lesson.
- `onEach` in the list of operators on `unsafeFlow`. Read in the source, but the lesson gives only
  the operators that a demo or an import line shows.
- The quiz question with 50,000 cookie ids. Its numbers had no run. The lab keeps `batchIds`.
- The old lab hint on the number of elements in a context. A `SafeToyCollector` with no count of
  the elements passed all 14 tests on the test Mac, so the tests do not need it.
- The try steps that asked for an edit of a demo file (`launch` in `Invariants`, `yield()` in
  `CancelTable`). They are now a row and an argument of the demos.
- "A log line nobody reads" and the closing task (search your flows for `try` with `emit`): the
  task is now in "In your work".

**Not tested.** The cost of the checks: the lesson gives only what the source says (the context
compare runs when the context object changes; "effectively garbage-free"), with no measurement.
The lab check of the element count (see Removed). A `flow { }` that calls `withContext(IO)` around
a query ("In your work"): the demo shows `withContext(IO) { emit(1) }` only. The compare block and
the drill are sketches of the demo code. Class names of the inlined flows with a different Kotlin
or library version. The minutes (70) are an estimate: 14 to read, 27 for the boxes, 15 for the
lab, 5 for the questions, 5 for the drill, 5 for the video.

**Scene.** Part 2 uses `O.things.door` (with `sign: 'bad'`), `stove`, `table` (round), `dish` and
three persons (a cook in mint, an inspector with the sprite `teacher`, a diner). No plain block.
Missing object: a clipboard for the inspector; the sprite `teacher` holds a sheet of paper.

**Video `flow02-inspector` (Manim, `videos/captions/Flow02Inspector.vtt`), at section index 1:
spoken lines that the lesson no longer gives.**

- "Two: is it the same kitchen, and the same cook?" and "Three: did the diner send the last plate
  back?" The lesson gives the order of the source: the earlier failure is check 2, and the context
  is check 3. "three checks: dinner still on, same kitchen, and nothing after a plate came back"
  has the same order.
- "The library's own operators, like map, filter, onEach and take ..." The lesson no longer names
  `onEach`.
- "Lesson 1's toy flow, and the same loop in Java, serve the soup and the roast." and "It's lesson
  1's toy builder, nearly word for word." The lesson names that lesson by its subject.
- No number is wrong: soup only with `flow { }`, soup and roast with the toy, 1,000 warnings for
  1,000 items with `take(1)`, and the quick check with the name `tasting` are the results of the
  new runs.

### Figures, second pass

The lesson has no isometric scene now, and `brief/gen/iso/flow-02.js` is deleted.

- Part 2: isometric scene -> flow. Reason: one value goes through three checks, and the scene had only check 2 (question 5). One sentence of the text spoke about the figure, and it changed.
- Part 3: list of five results -> compare of two contexts. Reason: the reader sees what the check compares; the five results are in the text (question 3).
