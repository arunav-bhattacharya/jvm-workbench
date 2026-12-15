## exec-06 CompletableFuture: composing async steps

**Changed.** Six parts in place of four. The old first section had two concepts (a future with a next
step, and the default pool), and the old second had two (the three methods, and "start the calls
first"). Each is now one part, with a measured demo. The opening, the closing and the aside are gone
(the kitchen ticket is the `analogy` field). New: "Before you start", one figure for each part (six
new ones; the old pipeline figure is gone), a box with a demo for each part, and `analogy`,
`in_your_world` and `mistake` as fields. The part on waiting now has a demo that runs; before, it had
only code to read. The compare block shows the pipeline of `CombineDemo` in Java and Kotlin (the two
ran); the old coroutine version did not run in this repo and is gone. The quiz question on JDK 21 in
a container is now a question on JDK 25, and the review question comes from exec-04 (a time limit on
`get()`), not from exec-03. The video stays at section index 1, with the same subject (`thenApply`,
`thenCompose`, `thenCombine`); its second half (side by side or in a chain) is now the subject of
section index 2. The generator is `brief/gen/exec-06.py`.

**Lab code** (`labs/executors/src/demo/.../l06/`, Java and Kotlin for each).

- `NextStepDemo` (new): a call of 300 ms with `Future.get()`, and with `supplyAsync` and
  `thenAccept`; it prints the time that `main` was not free.
- `StagesDemo` (new): `thenApply`, `thenApply` with a step that returns a future, `thenCompose` and
  `thenCombine`, with the result of each.
- `SharedPoolDemo` (new): one slow call for each thread of the common pool, then one small task with
  no pool; `-Pargs=io` gives the slow calls their own pool.
- `WaitInsideDemo` (new): a pool of one thread and a step that calls `join()`; `-Pargs=compose` uses
  `thenCompose`. The pool has daemon threads, because the thread in `join()` never ends.
- `CombineDemo`, `WhichThreadDemo`, `WhoRunsItDemo`, the stubs, the solution and `CheckoutTest` did
  not change.

**Measured** (the test Mac, three runs each if not said).

- `CombineDemo`: pipeline built at 17 to 18 ms; price and rate at 321 to 327 ms; charge at 331 to
  334 ms. With `chain`: price at 323 to 324 ms, rate at 634 to 645 ms, charge at 636 to 649 ms. The
  old lesson gave 36, 330, 332, 347 ms and 340, 644, 661 ms "on a busy machine".
- `NextStepDemo`: `main` waited 311 to 319 ms in `get()`; with a next step it was free after 1 ms,
  and the step ran after 301 to 302 ms on `io-1`.
- `StagesDemo`: `42`, `a CompletableFuture, isDone=false`, `receipt for 42 USD`, `108`, in each run.
  With `thenApply` in the line of `flat`, `javac` 25 (`--release 21`, a scratch copy) reports
  `incompatible types`.
- `SharedPoolDemo`: 11 threads in the common pool (12 cores); the small task waited 300 to 304 ms;
  with `io`, 1 ms.
- `WhichThreadDemo`: `main`, `io-1`, `ForkJoinPool.commonPool-worker-1`, `cpu-1`, in each run.
- `WhoRunsItDemo`: parallelism 11; no pool: `ForkJoinPool.commonPool-worker-1`; `io`: `io-1`,
  `io-2`, `io-1`. With `1cpu` on JDK 25: parallelism 1, all three on `commonPool-worker-1`. The same
  class files on JDK 21.0.13 (Homebrew, this Mac) with `1cpu`: `Thread-0`, `Thread-1`, `Thread-2`.
  With `-XX:ActiveProcessorCount=2` and no argument: parallelism 1 on JDK 21 and on JDK 25, new
  threads on 21, the common pool on 25 (one run each). The old lesson had this from a 4-core machine.
- `WaitInsideDemo`: `TimeoutException` after 1,015 to 1,024 ms (four runs), `io-1` `WAITING` before
  and after `shutdownNow()`. With `compose`: 226 to 240 ms (six runs).
- Scratch tests, one run each if not said (`Scratch6.java`, `Scratch6b.java`, `Par.java`): `get()`
  on a failed future: `ExecutionException`; `join()`: `CompletionException`; each with the failure
  as its cause; the step after a failed step did not run. An interrupt of a thread in `join()`:
  still `WAITING` after 200 ms; in `get()`: `InterruptedException`. `thenCombine` with a rate call
  that threw at 100 ms and a price call of 300 ms: failed after 303 ms. Two plain steps on one
  future: the step added last ran first (fast step at 103 ms and slow step to 414 ms; in the other
  order, the fast step at 412 ms). A pool of 4 threads with `join()` in a step: 3 checkouts ended
  after 318 ms, 4 checkouts: none in 1 s. The delivery example: one call after the other 234 to
  241 ms (four runs); as a pipeline 193 to 200 ms (three runs), built after 0 to 1 ms.
  `minimalCompletionStage()`: `complete` and `join` threw `UnsupportedOperationException`;
  `obtrudeValue` changed a complete future. `supplyAsync` with a virtual-thread executor:
  `isVirtual=true`. `complete()` from a thread `bank-callback-1`: the plain step ran on that thread;
  with a plain step of 250 ms, `complete()` returned after 260 ms; with `thenRunAsync(step, io)`,
  after 0 ms. A step added 50 ms after the stage was complete ran on `main`. `get(100 ms)` threw
  after 105 ms, and the task ended at 402 ms. `cancel(true)` at 100 ms: the task of a `Future` from
  `submit` got an interrupt at 112 ms; the task of a `CompletableFuture` ran to 402 ms. The function
  of `thenCombine` ran on `io-2`, the thread of the call that ended last. A parallel stream of 240
  items of 5 ms: 155 to 157 ms; with 11 slow calls of 1 s on the common pool: 1,025 to 1,027 ms
  (two runs); its threads were `main` and 11 common pool workers.
- Lab: the stubs fail 6 tests of 6; `:executors:solutionTest` passes 6 of 6 for `l06`, two runs.
- The Kotlin twins, one run each: `CombineDemoKt` 363 ms and 659 ms; `NextStepDemoKt` 311 ms, free
  after 13 ms, step after 307 ms; `SharedPoolDemoKt` 300 ms and 1 ms; `WaitInsideDemoKt` 1,010 ms
  and 228 ms; the other three printed the same lines as the Java versions.
- Read in the `src.zip` of JDK 25.0.5 and of JDK 21.0.13: the class text of `CompletableFuture` on
  the default executor (JDK 21: a new thread for each task when the common pool does not support a
  parallelism of two), and the text of `cancel` ("this value has no effect"). `javap` of JDK 25:
  `HttpClient.sendAsync` returns a `CompletableFuture`.

**Video lines that are now wrong** (`videos/captions/Exec06Compose.vtt`, cue numbers).

- 11: "The Future from two lessons ago". The lesson names no lesson by its place.
- 43: "main built the whole pipeline in 36 milliseconds". The lesson gives 18 ms.
- 44: "The price arrived at 330, and the rate at 332". The lesson gives 324 and 327 ms.
- 45: "ready at 347". The lesson gives 334 ms (331 to 334).
- 51 to 53: "The price at 340. The rate at 644. The total at 661." The lesson gives 324, 638 and
  640 ms (636 to 649).
- The video title in `content/videos/part1.json` has the same two numbers (347 and 661 ms).
- 27 to 30: the pastry station and dessert. The lesson uses a receipt service for the same case;
  the line is not wrong.

**Not tested.** No JDK between 21 and 25 ran: the lesson names only JDK 21 and JDK 25. A real
container was not used: the size of the common pool came from the system property and from
`-XX:ActiveProcessorCount=2`. A client library that completes its futures on its own thread: the
test used a thread with a name and `complete()`. The Little's law line (400 x 0.3 = 120) is
arithmetic, not a run. The Kotlin code pairs in the text and in the worked example are not compiled
(the Kotlin demos are). The minutes (65) are an estimate: 13 to read, 20 for the boxes, 15 for the
lab, 6 for the questions, 5 for the drill, 5 for the video.

### Figures, second pass

- Part 1 (index 0). Was: chart. Now: compare (question 3). Reason: who waits and who runs the step, on one scale.
- Part 4 (index 3). Was: chart. Now: compare (question 3). Reason: the full common pool is the reason for the wait.
- Part 5 (index 4). Was: table of cards. Now: compare (question 3). Reason: the order of two events decides the thread. The two `Async` forms are in the text. The left side is the test with a stage that was complete for 50 ms, because line 1 of `WhichThreadDemo` uses `completedFuture`.
- Part 6 (index 5). Was: chart. Now: compare (question 3). Reason: the circle of two waits. A bar gave a length to a thing that never ends.
