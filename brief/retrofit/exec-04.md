## exec-04 Callable, Future, cancellation and interruption

**Changed.** Six parts in place of four. The old second section had two concepts (`cancel(true)` only
interrupts, and the `Future` says cancelled at once); the old fourth had two (`state()`, and
`invokeAny` with `invokeAll`). Each is now one part. The opening, the closing and the aside are gone.
New: "Before you start", one figure for each part (six new ones; the old state figure is drawn again
as a grid), a box for each part (the old third section had none), and `analogy`, `in_your_world` and
`mistake` as fields. The compare block shows the fixed `pause()` and `submit` in Java and Kotlin (the
two ran); the old coroutine version did not run in this repo (the module has no coroutines library)
and is gone. The video stays at section index 1, with the same subject (`cancel(true)` and the three
cooks). The generator is `brief/gen/exec-04.py`.

**Lab code** (`labs/executors/src/demo/.../l04/`, Java and Kotlin for each).

- `TimeoutDemo`: the column of the thread name is 15 characters wide, so the lines are in columns.
- `CancelDemo`: each task now prints its time after the cancel, and `main` prints when the pool
  closed. The lines start with the name of the task or `main:`.
- `InvokeAnyDemo`: each service prints the time of its end (`failed after`, `answered after`,
  `interrupted after`), and the two calls print the time of their return. `provider` is now `service`.
- `CancelStateDemo` (new): `cancel(false)` and `cancel(true)` on a task that ended, a task in the
  queue and a task that runs, with the state and with what the task did.
- `LostStopDemo` (new): a poller that swallows the interrupt, and `shutdownNow()`; `fix` sets the
  flag again.
- `StateDemo` (new): `state()`, `resultNow()` and `exceptionNow()` on a `Future` in each state.
- The stubs, the solution and `CancellationTest` did not change.

**Measured** (the test Mac, three runs each if not said).

- `TimeoutDemo`, six runs: `get timed out` at 212 to 221 ms, `bank answered` at 633 to 655 ms. The
  old lesson gave 285 ms and 771 ms "on a busy machine".
- `TimeoutDemo -Pargs=cancel`, six runs: the task printed `interrupted` 0 to 2 ms after the time
  limit; `cancel(true) returned true`. The old lesson gave 257 and 260 ms.
- `CancelDemo`: sleeper and checker stopped 0 to 1 ms after the cancel; the checker saw the flag
  after 52 to 58 slices; the ignorer ended 621 to 637 ms after the cancel. The old lesson gave 51
  slices and 769 ms. A scratch copy with the check in the ignorer: stopped after 58 slices, 1 ms
  after the cancel (one run).
- `CancelStateDemo`: the same 12 lines in three runs. `cancel` returned `false` for the task that
  ended and `true` for the two others; with `cancel(false)` the task that ran ended its work, with
  `cancel(true)` it did not; the task in the queue never ran.
- `LostStopDemo`: `flag is false` in the `catch`; `awaitTermination(1 s)` returned `false` after
  1,006 to 1,010 ms, with 18 or 19 polls after the stop request. With `fix`: `true` after 0 ms, 0
  polls.
- `StateDemo`: the same 13 lines in three runs, with the four messages of `IllegalStateException`
  ("Task has not completed", "Task completed with a result", "Task completed with exception", "Task
  was cancelled").
- `InvokeAnyDemo`: `beta` failed after 103 to 110 ms, `invokeAny` returned the rate of `gamma` after
  205 to 211 ms, `invokeAll` with the limit returned after 252 to 260 ms with `CANCELLED`, `FAILED`,
  `SUCCESS`.
- Scratch tests, one run each (`Scratch4.java`): two waiters on one `Future`, the first cancels: the
  second got `CancellationException`. A pool of 3 threads with 3 tasks that each call `invokeAll`
  with 3 subtasks on that pool: after 3 s, 0 subtasks ran, 9 in the queue, 3 threads active. A read
  from a `java.net.Socket` on a platform thread: still in the read 2 s after the interrupt; with
  `setSoTimeout(300)`: `SocketTimeoutException` after 300 ms. A read from a `SocketChannel`:
  `ClosedByInterruptException` after 3 ms. A socket read on a virtual thread: `SocketException:
  Closed by interrupt`. A second `sleep(300)` after a swallowed interrupt took 307 ms; with the flag
  set again it threw after 0 ms (not in the lesson text). A task that set its own flag: the next task
  on the same pool thread read `false`. `invokeAny` with two tasks that fail: `ExecutionException`.
  `get()` on a task that threw `IOException`: `ExecutionException` with that cause.
- The worked example (`Worked.java`, a bank call of 2 s, three runs): the handler returned `PENDING`
  after 802 to 805 ms, and the list held the id.
- Kotlin (`kotlinc -script`, one run): `pool.submit { 6 * 7 }.get()` returned `null`,
  `pool.submit<Int> { 6 * 7 }.get()` returned 42; `runCatching { Thread.sleep(5000) }` caught the
  `InterruptedException`, and the flag was `false` after it.
- Lab: the stubs fail 7 tests of 7 (5 with `UnsupportedOperationException`; the two poller tests fail
  on the wait); `:executors:solutionTest` passes 7 of 7 for `l04`, two runs.
- The Kotlin twins, one run each, gave the same lines; times in the same ranges (`CancelDemoKt`:
  sleeper 18 ms and checker 20 ms after the cancel in its one run, ignorer 627 ms).
- Read in the JDK 25.0.5 `src.zip`: `FutureTask.cancel` (the `runner` field and `t.interrupt()`),
  the comment in `ThreadPoolExecutor.runWorker` on the interrupt flag, `cancelAll` in
  `AbstractExecutorService` (`cancel(true)`), and `@since 19` on `state()`, `resultNow()` and
  `exceptionNow()` in `Future`.

**Gone from the lesson.** `Thread.stop()` (JDK 20, JDK 26): the lesson on the life of a thread has
it. The JDK 26 text of the `Thread` Javadoc on interruption. The coroutine compare block.

**Video lines that are now wrong or no longer in the lesson** (`videos/captions/Exec04Cancel.vtt`,
cue numbers).

- 23, 24: "main gives up at 285 milliseconds", "finishes at 771". The lesson gives 218 ms and 633 ms.
- 32: "JDK 26 removed it" (`Thread.stop`). This lesson no longer names `Thread.stop`.
- 55: "after 51 slices". The lesson gives 58 slices (52 to 58 in three runs).
- 56: "finishes 769 milliseconds after the cancel". The lesson gives 621 ms (621 to 637).
- 73: "main gave up at 257 milliseconds, and the task stopped at 260". The lesson gives 218 and
  219 ms.
- 13: "isDone is the glance at the screen". Not wrong; the lesson uses `state()` for this.

**Not tested.** The advice to record the result of a task in a table with the payment id, and the
idempotency key at a real bank. A JDK before 19. `invokeAny` with a task that never reads the flag
(the lesson states only that the task gets the same interrupt). The example with 400 payments in a
second is a calculation. The minutes (65) are an estimate: 14 to read, 20 for the boxes, 15 for the
lab, 6 for the questions, 4 for the drill, 5 for the video.

### Figures, second pass

- Part 3 (index 2), round 2. Was: cards with words in rows and columns. Now: compare on a time line (question 3). Reason: the Future is CANCELLED in the two versions, and only the work is different; a grid of words is not a figure.
- Part 5 (index 4), round 2. Was: cards with words in rows and columns. Now: no figure. Reason: the output block and the sentence below it give the eight results; a grid of words is not a figure.
