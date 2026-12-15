## exec-05 Scheduled executors: fixed rate vs fixed delay

**Changed.** Five parts in place of four. The old fourth section had three concepts (one fixed pool,
what stays after a cancel and a shutdown, and the scheduler of JDK 25). The first two are now one part
each, with a measured demo; the JDK 25 scheduler is in "Go deeper", with measured results. The
opening, the closing and the aside are gone (the aside on schedules outside the program is now two
sentences in the first part and in `in_your_world`). New: "Before you start", one figure for each part
(five new ones; the old timeline is drawn again from measured start times), a box with a demo for each
part, and `analogy`, `in_your_world` and `mistake` as fields. The compare block shows the task with a
`catch` of `SilentDeathDemo` in Java and Kotlin (the two ran); the old coroutine version did not run in
this repo and is gone. The `java.util.Timer` text moved to "Go deeper", with a measured result. The
video stays at section index 1, with the same subject (one slow run with a fixed rate and with a
fixed delay). The generator is `brief/gen/exec-05.py`.

**Lab code** (`labs/executors/src/demo/.../l05/`, Java and Kotlin for each).

- `RateVsDelayDemo`: it now keeps the start times and prints after the last run. Before, each run
  printed its own line, and the first print made run 1 longer (run 2 of the fixed delay started at
  about 150 ms; now 125 to 131 ms).
- `ThreeWaysDemo` (new): one task with `schedule`, one with a fixed rate and one with a fixed delay,
  with runs of 40 ms; it prints the start times.
- `SharedThreadDemo` (new): a heartbeat each 100 ms and one report of 450 ms on one scheduler, with
  one thread or with two (`-Pargs=2`).
- `StopScheduleDemo` (new): the queue after `cancel` (with and without `setRemoveOnCancelPolicy`),
  and what runs after `shutdown()` and after `shutdownNow()`.
- `SilentDeathDemo`, the stubs, the solution and `SchedulingTest` did not change.

**Measured** (the test Mac, three runs each if not said).

- `ThreeWaysDemo`: one-time task at 258 to 260 ms (asked: 250). Fixed rate: starts 7 to 18 ms after
  the due times, gaps 93 to 108 ms. Fixed delay: gaps 147 to 160 ms.
- `RateVsDelayDemo`: run 2 at 109 to 112 ms, run 3 at 368 to 370, run 4 at 383 to 385 (13 to 15 ms
  after run 3), run 5 at 409 to 415, run 7 at 616 to 618. The old lesson gave 42, 139, 395, 413, 442,
  555, 639 ms "on a busy machine", and 18 ms between runs 3 and 4.
- `RateVsDelayDemo -Pargs=delay`: run 2 at 125 to 131 ms, run 3 at 487 to 497, run 7 at 955 to 980.
  The old lesson gave 529 ms for run 3.
- The model (`Schedules.startTimes` of the solution, a scratch `main`): fixed rate 0, 100, 350, 360,
  400, 500, 600; fixed delay 0, 110, 460, 570, 680, 790, 900; a delay of 10 s with runs of 2 s: 0,
  12, 24 s.
- `SilentDeathDemo`: 3 checks, `isDone=true`, and the `ExecutionException` in each run. With `safe`:
  11, 10 and 10 checks, `isDone=false`.
- `SharedThreadDemo`: one thread: no heartbeat from about 118 to about 630 ms, then five heartbeats
  with the same millisecond; longest gap 507 to 518 ms. Two threads: longest gap 103 to 108 ms.
- `StopScheduleDemo`: queue size 1 after `cancel`, 0 with `setRemoveOnCancelPolicy(true)`. After
  `shutdown()` at 150 ms: 0 more runs of the repeating task, the one-time task ran at 304 to 312 ms,
  and the scheduler ended then. After `shutdownNow()`: 2 tasks returned, none ran, ended at 152 to
  157 ms.
- Scratch tests, one run each (`Scratch5.java`): `get(300 ms)` on a repeating task:
  `TimeoutException`; after `cancel`: `CancellationException`. Core 1, maximum 10, 5 tasks that wait:
  1 thread, 4 in the queue. 4 threads, rate 100 ms, runs of 250 ms: starts 0, 253, 510, 769, 1,026 ms,
  never two runs at the same time. An `Error` in run 2: 2 runs, `isDone=true`; a second task on that
  scheduler ran 7 times in the next 300 ms. `cancel(false)` in the middle of run 1: run 1 ended, run 2
  never started. `close()` with a one-time task of 500 ms: returned at 515 ms. `java.util.Timer`: a
  task threw at 120 ms; the heartbeat of 50 ms ran 3 times and never again; `schedule` threw
  `IllegalStateException: Timer already cancelled.` JDK 25: `ForkJoinPool.commonPool() instanceof
  ScheduledExecutorService` is `true`; a fixed delay of 100 ms on it started at 1, 102, 202, 309,
  419 ms; a task that threw in run 2: `isDone=true`; `submitWithTimeout(300 ms)` on a task of 2 s:
  `CancellationException` after 304 ms. `CompletableFuture.delayedExecutor(200 ms)`: ran at 214 ms on
  `ForkJoinPool.commonPool-worker-1`.
- Lab: the stubs fail 8 tests of 8; `:executors:solutionTest` passes 8 of 8 for `l05`, two runs.
- The Kotlin twins, one run each, gave numbers in the same ranges (`StopScheduleDemoKt`: the
  one-time task at 322 ms).
- Read in the JDK 25.0.5 `src.zip`: "Subsequent executions are suppressed" in
  `ScheduledExecutorService`; in `ScheduledThreadPoolExecutor`, `setNextRunTime` (old due time plus
  the period, or the time now plus the delay), `triggerTime` (`System.nanoTime()`), and the text on
  the fixed-sized pool and `maximumPoolSize`.

**Video lines that are now wrong** (`videos/captions/Exec05RateDelay.vtt`, cue numbers).

- 35: "ran the fixed rate version on a busy machine". The lesson says nothing about a busy machine.
- 36: "Runs 3 and 4 started 18 milliseconds apart." The lesson gives 15 ms (13 to 15 in three runs).
- No other spoken number is wrong: the model times, "three checks", "ten or eleven", and "0, 12 and
  24 seconds" agree with the new runs.

**Not tested.** `@Scheduled(fixedRate)` and `@Scheduled(fixedDelay)` of Spring: named from the
Spring reference, which was not open in this task. cron and other schedulers outside the program.
The two policy setters for shutdown are named and not called. The advice not to catch `Throwable`.
`close()` with a task of 15 minutes (the lesson states it from the test with 500 ms). The minutes (60)
are an estimate: 13 to read, 16 for the boxes, 15 for the lab, 6 for the questions, 4 for the drill,
5 for the video.

### Figures, second pass

- Part 1 (index 0). Was: chart, averages. Now: chart, a timeline (question 1). Reason: the point where each method counts is in the measured starts, and not in the averages 101 and 151 ms, which are no longer in the lesson.
- Part 3 (index 2). Was: chart. Now: compare (question 3). Reason: the cause is the way back into the queue. Two bars gave only 3 and 11 runs.
- Part 4 (index 3). Was: chart, two bars. Now: chart, a timeline (question 1). Reason: the report holds the thread, and then five heartbeats run at 636 ms.
- Part 5 (index 4), round 2. Was: cards with words in rows and columns. Now: compare on one time scale (questions 1 and 3). Reason: the one-time task runs after the stop, or not; a grid of words is not a figure.
