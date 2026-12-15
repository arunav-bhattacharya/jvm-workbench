## exec-01 Why pools: Executor, ExecutorService and shutdown

**Changed.** Seven parts in place of four. The old first section had two concepts (the price of a
thread, and no upper limit), and the old shutdown section had three (`shutdown()`, `shutdownNow()`,
the pattern with `close()`); each concept is now one part. The opening, the closing and the aside are
gone. New: "Before you start", one figure for each part (seven new ones; the old lifecycle figure is
gone), a box for each part, and `analogy`, `in_your_world` and `mistake` as fields. The lab has five
steps in place of six. The video stays at section index 0, with the same subject (the price of a new
thread for each task). The generator is `brief/gen/exec-01.py`.

**Lab code.** One new demo, in Java and Kotlin: `NoLimitDemo` (`labs/executors/src/demo/.../l01/`).
It counts the threads that are alive for 3,000 tasks that wait, with a new thread for each task and
with a pool of 4. No other lab file changed.

**Measured** (the test Mac, three runs each if not said).

- `ThreadPerTaskDemo`, 5,000 tasks, 3 launches of 2 rounds: new thread each 170 to 261 ms, pool of 4
  4 to 12 ms, ratio 19 to 63. The old lesson gave 0.5 to 1.5 s and 6 to 25 ms on a quiet 4-core Linux
  computer, 2,635 ms and 44 ms on a busy one, and "60 to 150 times"; those numbers are gone.
- `ThreadPerTaskDemo -Pargs=10000`: 383 to 452 ms and 6 to 19 ms.
- The 5,000 tasks in a plain loop on `main` (scratch file): 263 to 2,426 microseconds. The lesson
  says "less than 3 ms".
- `java -XX:+PrintFlagsFinal -version`: `ThreadStackSize = 2048` (2 MB). The old lesson said 1 MB on
  64-bit Linux. The old "about 130 microseconds for the round trip" is gone; the lesson gives 34 to 52
  microseconds for each task, calculated from the demo.
- `NoLimitDemo`: 3,000 threads alive; pool of 4: 4 threads and 2,996 tasks in the queue. With
  `-Pargs=20000`: stopped after 8,162 threads with `OutOfMemoryError: unable to create native thread`
  (same number in 3 runs, and in the Kotlin twin); the pool held 19,996 tasks in its queue.
  `sysctl kern.num_taskthreads` printed 8192.
- `SwallowDemo`: the same output in 3 runs; the `submit` task ran on `pool-1-thread-2`. A scratch
  copy with no `get()` block printed no line for the second failure.
- `ShutdownDemo`: `shutdown returned` at 14 ms in 3 runs (the old lesson: 115 ms); order 7 rejected
  at 29 to 30 ms; last order at 929 to 934 ms; `awaitTermination` returned `true` at 930 to 935 ms
  (the old lesson: 1,007 ms).
- `ShutdownDemo -Pargs=now`: 2 orders interrupted, 4 returned, none cooked, terminated at 133 to
  144 ms; the first three lines came in two different orders.
- Scratch tests: a task with a `while (true)` loop and no check: `awaitTermination(2 s)` returned
  `false` after `shutdownNow()` (2 runs). A pool of 2 with no `shutdown()`: the JVM was alive 12 s
  after `main` returned. `ShutdownDemo` with the `shutdown()` line deleted: `isShutdown=false`, order
  7 cooked at 1,227 ms, `awaitTermination` returned `false` at 5,017 ms, JVM alive after 16 s. Four
  workers and one pill: 1 worker ended, 3 alive, wait returned `false`. 3 tasks, 4 pills, 1 late
  task: 3 tasks ran, 1 stayed in the queue. The order log of the worked example: `kitchen closed`
  first, then 6 of 6 orders failed with `java.io.IOException: Stream closed` (3 runs).
- Lab: the stubs fail 8 tests of 8 with `UnsupportedOperationException`; `:executors:solutionTest`
  passes 8 of 8 for `l01`, two runs.
- The Kotlin twins, one run each: `ThreadPerTaskDemoKt` 181 to 188 ms and 4 to 9 ms;
  `ShutdownDemoKt` `shutdown returned` at 31 ms; `SwallowDemoKt`, `NoLimitDemoKt` and `UseDemoKt`
  (385) as the Java versions. The lesson text gives the Java numbers.
- Read in the JDK 25.0.5 `src.zip`: the five run states and `ctl` of `ThreadPoolExecutor`, the
  `close()` text of `ExecutorService`, the "not reconfigurable" text of `Executors`.

**Video lines that are now wrong** (`videos/captions/Exec01Pools.vtt`, cue numbers).

- 16: "with 1 MB reserved". The lesson gives 2 MB on the test Mac.
- 19: "The round trip takes about 130 microseconds." The lesson gives 34 to 52 microseconds.
- 20, 21: "a few nanoseconds of arithmetic each", "thousands of times its own cost". The lesson gives
  no time for one task.
- 31: "on 4 cores". The test Mac has 12 cores.
- 35 to 39: "2,635 milliseconds", "The pool: 44", "60 to 150 times faster", "A quiet machine is
  faster at both". The lesson gives 254 ms, 11 ms, and 19 to 63 times.
- 55: "At 115 milliseconds". The lesson gives 14 ms.
- 61: "returned true at 1,007 milliseconds". The lesson gives 934 ms.

**Not tested.** `NoLimitDemo -Pargs=20000` on Linux or Windows (the lesson says that the limit can be
different). The `close()` path after an interrupt. The advice for a service with a grace period. JEP
444 was not read again for this redo. The minutes (65) are an estimate: 15 to read, 21 for the boxes,
15 for the lab, 6 for the questions, 4 for the drill, 6 for the video.

### Figures, second pass

- Part 2 (index 1). Was: flow. Now: compare (question 3). Reason: the heading names a thread for each task, and the old drawing had only the pool.
- Part 3 (index 2), round 2. Was: cards with words in rows and columns. Now: sequence (question 4). Reason: the exception waits in the Future until get(); a grid of words is not a figure.
- Part 5 (index 4), round 2. Was: cards with words in rows and columns. Now: compare (question 3). Reason: the orders of the queue go to the threads, or back to main; a grid of words is not a figure.
