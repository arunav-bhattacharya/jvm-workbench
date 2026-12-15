## flow-03 Context and threads: flowOn, the invariant, and channelFlow

**Changed.** Six parts in place of four. The old section on two `flowOn` calls had two concepts:
the rooms (now part 3) and the cases with no channel, which were in "Going deeper" (now part 4,
with a new demo, `FlowOnCases`). The old section on `channelFlow` had two: the builder (now part
5) and `produceIn` (now part 6, with a new demo, `ProduceIn`). The video stays with "What `flowOn`
builds", at the same index 1. The opening and the closing are gone. New: "Before you start", one
figure for each part (part 3 is an isometric scene, `brief/gen/iso/flow-03.js`; five flat ones: a
comparison of two orders, two bar figures, a sequence and two rows), the analogy, the mistake, "In
your work". New facts: `take(1)` after `flowOn(io)` runs the `finally` of the reader on
`io-thread`, and the Java reader thread stays in `WAITING` after 65 `put` calls; a chain with
`flowOn(io)` at its end stores on `io-thread`; a collector on `io` with `flowOn(io)` gives a count
of 0; `flowOn(CoroutineName)` gives the same coroutine number with a different name; two `flowOn`
calls with a `map` between them give 130; `flowOn(Job())` throws at the call; a scope with
`produceIn` and no `cancel()` did not end in 300 ms. The stack of the collector is now the stack
that prints (the old text had frames of `ChannelFlow.collect` that are not in the output). The
times are from this Mac (old: "on a busy machine", t=37 and t=133 ms, and 3,533 ms). The lab has
three hints in place of four. The minutes are 70 (old: 35).

**Lab code** (all in `labs/flows/src/demo/.../l03/`; no file in `main`, `solution` or `test`
changed).

- `FlowOnOrder.kt`: the heading of the first block.
- `HandMadeFlowOn.kt`: `myFlowOn(dispatcher, capacity = 64)` and an argument for the capacity
  (`-Pargs=10`; old: an edit of the file); the row labels; a new block with `take(1)`.
  `HandMadeFlowOnJava.java`: a new block where the consumer stops after one value.
- `FlowOnThreads.kt`: two new blocks (a chain with `flowOn` at its end, and the corrected chain).
  `FlowOnThreadsJava.java`: the same two blocks with `subscribeOn` and `publishOn`.
- New: `FlowOnCases.kt` and `FlowOnCasesJava.java` (`CoroutineName`, the same and a different
  dispatcher, two calls in sequence and with a `map` between them, `toString()`, a `Job`; the Java
  twin has two `subscribeOn` calls and two `publishOn` calls).
- `ChannelFlowDemo.kt`: the `produceIn` block moved out. New: `ProduceIn.kt` and
  `ProduceInJava.java` (with `cancel()`, and with no `cancel()` in a timeout of 300 ms; the Java
  twin is a thread that fills a `BlockingQueue` with one place).
- `TestTime.kt`, `ChannelFlowDemoJava.java` and `FlowOnOrderJava.java`: no change.
- `:flows:solutionTest` for `l03`: 5 of 5 pass (3 runs). The stubs fail 3 of 5: the two `bothCooks`
  tests with `Emission from another coroutine is detected`, and the thread test of
  `importDelivery` with a list of three `test-io`.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21,
kotlinx.coroutines 1.11.0, Reactor 3.8.8; each demo 3 runs through Gradle; the output is in the
scratchpad folder `w/flow-03`).

- `FlowOnOrderKt`: plain, `read` and `stored` in turns on `main`; with `flowOn(io)`, three `read`
  lines on `io-thread` and then three `stored` lines on `main`. `FlowOnOrderJava`: the same six
  lines. The same in 3 runs.
- `HandMadeFlowOnKt`: counts 0, 65 and 65, each with `received 200`; with `-Pargs=10`, 11 for
  `myFlowOn(io, 10)` and 65 for `flowOn(io)`; a stack of six lines (the lambda two times, three
  frames of `emitAllImpl`, `BaseContinuationImpl.resumeWith`); `take(1)`: `reader: the finally
  block ran on io-thread`. `HandMadeFlowOnJava`: a stack of four frames; `after 200 ms: 65 put
  calls returned, and the reader thread is WAITING`. The same in 3 runs.
- `FlowOnThreadsKt`: `emit` and `map1` on `io-thread @coroutine#3`, `map2` on `cpu-thread
  @coroutine#2`, `collect` on `main @coroutine#1`; `flowOn` at the end: read, parse and store on
  `io-thread @coroutine#4`; corrected: read and parse on `io-thread @coroutine#5`, store on `main
  @coroutine#1`. The threads are the same in 3 runs; in the third block, the line `store flour`
  came before `parse eggs` in one run and after it in two. `FlowOnThreadsJava`: `io-thread-2`,
  `cpu-thread-1`, `main`; with only `subscribeOn(io)`, store on `io-thread-2`; with `publishOn`
  before the store, store on `cpu-thread-1`.
- `FlowOnCasesKt`: `emit` on `main @renamed#1` and `collect` on `main @coroutine#1` in turns;
  counts 65, 0, 65, 65 and 130; `emit 1` on `io-thread @coroutine#12`;
  `ChannelFlowOperatorImpl[context=Dispatchers.IO]`; `IllegalArgumentException: Flow context
  cannot contain job in it.` The three outputs are equal. `FlowOnCasesJava`: two `subscribeOn`
  calls, `emit` on `io-thread-2`; two `publishOn` calls, `emit` on `main` and `after` on
  `cpu-thread-1`.
- `ChannelFlowDemoKt`: the `flow { }` with two `launch` calls failed with `Emission from another
  coroutine is detected`; `channelFlow`: the block returned at 9 to 10 ms, the sends on
  `DefaultDispatcher-worker-1`, each `collect` on `main`, completed at 105 to 114 ms.
  `ChannelFlowDemoJava`: `collect` on `grill-cook` and `oven-cook`, completed at 174 to 179 ms.
- `ProduceInKt`: `produceIn returned` at 7 to 8 ms, `upstream started`, `emitted 1` at 26 to 27 ms,
  `receive: 1` at 125 to 129 ms, `the scope ended` at 127 to 132 ms; with no `cancel()`, `the scope
  did not end: the timeout cancelled it` at 305 to 313 ms. `ProduceInJava`: `put 1` before `take:
  1`, `the producer thread is WAITING`, `producer interrupted`.
- `TestTimeKt`: `flowOn(Dispatchers.Default)`: `virtual=0 ms`, real time 3,107, 3,095 and 3,101
  ms; `flowOn(StandardTestDispatcher(testScheduler))`: `virtual=3000 ms`, real time 2, 2 and 3 ms.
- Lab, with a temporary edit of the stub file (the stub is back in its first state): with
  `.flowOn(io)` above the `onEach` of the store, 2 of 5 tests fail, the two `bothCooks` tests.
- Read in the sources jar of kotlinx.coroutines 1.11.0: `ChannelFlow.kt` (`ChannelFlow.collect`,
  `produceImpl`, `ChannelFlowOperator.collect` with its two cases with no channel, `fuse`),
  `SendingCollector.kt`, `Context.kt` (the documentation of `flowOn`), `Channel.kt` (the default
  capacity of 64), `Builders.kt` (`channelFlow`, the check of `callbackFlow`), `Channels.kt`
  (`produceIn`).

**Removed.**

- "Without `cancel()` the program never ends", and the try step that asked to delete
  `hatch.cancel()` and stop the program with Ctrl+C. A run of it does not end. The demo now has a
  block with no `cancel()` in a timeout: the scope did not end in 300 ms.
- The stack with frames of `ChannelFlow.collect`. They are not in the output: the stack that prints
  has `emitAllImpl` and the lambda.
- The times "on a busy machine" (t=37 ms, t=133 ms, `wall=3533 ms`). The lesson has the times of
  the three runs on the test Mac.
- "The collecting starts at the caller's next suspension" (`produceIn`). The demo shows only that
  `upstream started` printed after `produceIn returned` and before the first `receive`.
- The second sentence of the warning in the documentation of `flowOn` ("ensures that downstream
  flow does not resume on cancellation ..."), and the words of the first as a quote. No demo of a
  lost element; the lesson gives the warning in its own words, with the link.
- "The two dispatchers share threads" (`Dispatchers.Default` and `Dispatchers.IO`). No run. The
  lesson keeps the measured part: the two are different objects, and the count was 65.
- The lab hint that `awaitClose` is not necessary. Three hints are the limit; the other three stay.
- The try steps that asked for an edit of a demo file (`capacity = 10`): now an argument.

**Not tested.** A lost element when a chain with `flowOn` is cancelled: the lesson gives the
warning of the documentation, and the demo with `take(1)` shows only that the reader is cancelled.
The size of the channel with the system property `kotlinx.coroutines.channels.defaultBuffer` set.
A repository with a blocking driver ("In your work"). The Java code of the worked example is a
sketch and has no demo. The compare block and the drill are shortened copies of the demo code. A
`callbackFlow` with no `awaitClose` (read in the source only). The coroutine numbers (`#3`, `#12`)
with a different library version. The minutes (70) are an estimate: 14 to read, 26 for the boxes,
12 for the lab, 5 for the questions, 5 for the drill, 5 for the video, and time for the worked
example.

**Scene.** Part 3 uses `O.things.door` two times (in lilac, as the two walls), `table` (round),
`book` and three persons (a reader in mint, a helper in sky, a person at the table). No plain
block. Missing object: a wall with a hatch; the door is the nearest object.

**Video `flow03-wall` (`videos/captions/Flow03Wall.vtt`), at section index 1: spoken lines that
the lesson no longer gives.**

- "... the inspector from lesson 2 refuses it" and "In lesson 1, emit couldn't return before the
  collector did". The lesson names those lessons by their subjects.
- No number is wrong: 30 ms for the collector, 0 for a plain flow, 65 with `flowOn`, 11 with a
  shelf of 10 places, and 64 places are the results of the new runs.

### Figures, second pass

The lesson has no isometric scene now, and `brief/gen/iso/flow-03.js` is deleted.

- Part 3: isometric scene -> flow. Reason: the steps of one chain in order, each with its thread (question 5).
- Part 4: chart, fixed. Reason: the accent was on a bar of 0, and it is now on the name of that bar.
