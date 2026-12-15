## flow-01 A flow from scratch: two interfaces and a function call

**Changed.** Seven parts in place of five. The old section "Cold, one at a time, and slowed by the
diner" had two concepts: the three rules (now part 4, at the same index 3, with the video), and the
stop of a producer with an exception (now part 6, with a new demo, `StopEarly`). The old section
"The real Flow, and operators" had two: operators (now part 5) and the interfaces of the library
(now part 7). The opening and the closing are gone. New: "Before you start", one figure for each
part (part 5 is an isometric scene, `brief/gen/iso/flow-01.js`; six flat ones: two comparisons, an
anatomy, a stack, a time scale and a path in two rows), the analogy, the mistake, "In your work".
New facts: the frames that one `map` adds to the stack; the output of a collector that throws, and
of `take(2)`; a toy flow as a `Flow` of the library; `request(n)` of `java.util.concurrent.Flow`
with a run; the compiler message for `Flow { }`. The worked example now has a demo (`EmitTimer`).
The lab has three hints in place of four. The minutes are 75 (old: 35).

**Lab code** (all in `labs/flows/src/demo/.../l01/`; no file in `main`, `solution` or `test`
changed).

- `ToyFlow.kt` and its Java twin: a third collect, through two `map` calls.
- `Backpressure.kt` and its Java twin: the times of the cook and of the diner, and the number of
  dishes, are arguments (default `100 300 3`).
- New: `OperatorChain.kt` and `OperatorChainJava.java` (the order of events through `map` and
  `filter`; the number of frames below the collector with 0 to 3 `map` calls). The Kotlin file has
  a copy of the toy `filter`, which the lab asks the learner to write.
- New: `StopEarly.kt` and `StopEarlyJava.java` (a collector that throws after dish 2; `take(2)` of
  the library; in Java, a `Stream` with `limit(2)`).
- New: `EmitTimer.kt` and `EmitTimerJava.java` (the worked example: a timer around `emit`, on the
  virtual clock of `runTest`; the Java twin in real time).
- New: `RealFlow.kt` and `RealFlowJava.java` (a `FlowCollector` from a lambda; a toy flow as an
  `object : Flow<T>`; in Java, a publisher of `java.util.concurrent.Flow` with `request(n)`).
- `:flows:solutionTest` for `l01`: 8 of 8 pass (3 runs). The stubs fail 8 of 8 with
  `NotImplementedError`, as lab step 1 says.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21,
kotlinx.coroutines 1.11.0; each demo 3 runs through Gradle; the output is in the scratchpad folder
`w/flow-01`).

- `DinnerOrderKt`: `flow built`, then `cook`, `eat`, `emit(...) returned` for each dish, then
  `collect returned`. The same in 3 runs. The Java twin: the same order with `accept(...) returned`.
- `ToyFlowKt` and `ToyFlowJava`: `built the flow, nothing ran yet` first; three `[producer] start`
  lines for three collects; values 100, 200, 300, then 1, 2, 3, then 4, 6, 8. The same in 3 runs.
- `StackDemoKt`: the toy stack has 8 lines (the old lesson showed 7: the line
  `BaseContinuationImpl.resumeWith` was cut), the stack of `flow { }.map { }` has 15 lines, each on
  the thread `main`. The Java twin: 3 frames. The same in 3 runs.
- `BackpressureKt` (virtual time): `emit` at 100, 500 and 900 ms, total 1,200 ms, for the toy and
  for `flow { }`. With `100 50`: `emit 2` at 250 ms, total 450 ms. With `50 200 4`: total 1,000 ms.
  `BackpressureJava` (real time): `emit 2` at 517, 532, 523 ms, total 1,234, 1,246, 1,230 ms (old:
  1,277 ms "on this busy machine"); with `100 50`: `emit 2` at 270 to 280 ms, total 488 to 508 ms.
- `OperatorChainKt`: `cook emit(1)`, `map 1 -> 100`, `filter 100`, `diner got 100`, `cook emit(1)
  returned`; value 2 does not reach the diner. Frames below the collector: toy 7, 12, 17, 22;
  `flow { }` 12, 14, 16, 18. The Java twin: the same events; 3, 5, 7, 9 frames. The same in 3 runs.
- `StopEarlyKt`: after `eat salad`, the toy prints the `finally` line and `collect threw
  DinerIsFull: no more dishes`; with `take(2)`: `cook emit threw AbortFlowException`, the `finally`
  line, `collect returned`. No `emit(salad) returned` line. The Java twin: the same toy block;
  `limit(2)` cooked two dishes. The same in 3 runs.
- `EmitTimerKt` (virtual time): 300 ms for each dish with the timer above the diner, 350 ms with
  the timer above the helper. `EmitTimerJava` (real time): 300 to 310 ms, and 356 to 367 ms.
- `RealFlowKt`: the order of the dinner, then `[SOUP, SALAD, ROAST]`. `RealFlowJava`: `subscribed,
  and no dish is cooked`, `request(1)` cooks the soup, `request(5)` cooks two dishes. 3 runs each.
- `kotlinc` 2.4.21 with the jar of kotlinx.coroutines 1.11.0, on a scratch file:
  `FlowCollector { println(it) }` compiles; `Flow { it.emit(1) }` fails with `interface 'interface
  Flow<out T> : Any' does not have constructors.`
- Lab, with temporary code in the stub file (the stub is back in its first state): `toyFlow` and
  `toList` make 3 of 8 tests pass; `map` and `filter` make 4 pass; a `take` that catches each
  `ToyAbortException` fails one test with `[1, 99]`.
- Read in the sources jar of kotlinx.coroutines 1.11.0: `Flow.kt` ("not stable for inheritance in
  3rd party libraries", `AbstractFlow` with `@ExperimentalCoroutinesApi`), `FlowCollector.kt` (`fun
  interface`, "not thread-safe"), `Transform.kt` (`map`, `filter`, `onEach`), `Limit.kt` (`take`),
  `Collect.kt` (the hidden extension).

**Removed.**

- "A thousand slow collections need a thousand threads" (the compare note). No run.
- The buffer "pays for it in memory". No run in this lesson; the lesson on `buffer` has the facts.
- "In one run, map's frame pointed at `Emitters.kt:217`" (Go deeper). No run with line numbers.
- "A hand-written `Flow` can call `emit` from another thread ... its collector printed a
  `DefaultDispatcher-worker` thread name" (Go deeper, and the quiz question from co-07). This
  lesson has no run of it. The quiz question from co-07 is now about `take`, with a run.
- The contract rule of `java.util.concurrent.Flow` about `onNext` from two threads. Not read.
- "`java.util.concurrent.Flow`, in the JDK since Java 9". The lesson says "in the JDK".
- The try steps that asked for an edit of a demo file (the move of a `println`, a third collect, a
  second `map`, a different `delay`). They are now rows and arguments of the demos. One optional
  step stays: the line with `Flow { }`, which does not compile.
- The quoted words "should not be invoked concurrently": the text check allows no "should". The
  lesson gives "is not thread-safe" and the rule.

**Not tested.** A collector that waits in `delay` frees its thread: this lesson takes it from the
lesson on suspend functions (co-01), with no run here. The compare block and the drill are
sketches of the demo code. The `request(n)` rule "at most `n` items" is from the documentation of
the JDK; the run shows one publisher written by hand. Frame counts and lambda class names with a
different Kotlin or library version. The minutes (75) are an estimate: 16 to read, 26 for the
boxes, 15 for the lab, 6 for the questions, 5 for the drill, 6 for the video.

**Scene.** Part 5 uses `O.things.stove`, `counter`, `table` (round), `dish` and three persons (a
cook in mint, a helper in sky, a diner). No plain block. No object was missing.

**Video `flow01-inside-emit` (Manim, `videos/captions/Flow01InsideEmit.vtt`), at section index 3:
spoken lines that the lesson no longer gives.**

- "Lesson 4 of this track adds one, called a buffer, and pays for it in memory." The lesson names
  the lesson on `buffer` by its subject, and it no longer gives the cost in memory.
- "Remember the home cook from the coroutines track?" The lesson no longer starts from that track.
- "Java has no Flow, so the cook calls the diner's Consumer": still true for the demo. Part 7 of
  the lesson adds `java.util.concurrent.Flow` of the JDK.
- No number is wrong: 100 and 300 ms, the second emit at 500 ms, the roast at 900 ms, 1,200 ms in
  total, 900 ms for the diner alone, 300 ms on the timer around `emit`, and 1,000 ms for four
  dishes of 50 and 200 ms (`Backpressure` with `50 200 4`) are the numbers of the new runs.

### Figures, second pass

The lesson has no isometric scene now, and `brief/gen/iso/flow-01.js` is deleted.

- Part 5: isometric scene -> sequence. Reason: calls and returns in order, and the scene had no return (question 4). One sentence of the text spoke about the figure, and it changed.

### Figures, third pass: tables in cards

- Part 7: table -> compare. Reason: the value goes to the diner directly, or through the checker; the two interfaces are in the code block (question 3).
