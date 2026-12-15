## conc-01 Threads from zero

**Changed.** Seven parts in place of four. Each old section had two or three concepts, so the parts
are now: the threads you already have (stack and heap), `run()` and `start()`, `join()`, busy work and
cores, threads that wait, the cost of a thread, and the daemon rule. The opening, the closing and the
aside are gone (the `parallelStream()` aside is now a paragraph in "Go deeper"). New: the guess is
about the total with no `join()`, one figure for each part (seven, all new), `analogy`,
`in_your_world` and `mistake`. The lab has the same five steps. The video stays at section index 0,
and that part keeps the subject of the video (what a thread is, its stack, the shared heap).
The lesson has no `before` field, because it is the first lesson of the course.

**Validator.** `python3 site/validate.py content/lessons/conc-01.json` prints one error:
`lesson: missing 'before'`. This is a fault of the validator for the first lesson of the course:
`check_lesson` adds `before` to the required fields of each format 2 lesson, and only the count check
looks at `ORDER.index(lid) > 0`. No JSON value passes (an empty list counts as missing, and each
item needs the id of an earlier lesson). The fix is one line in `site/validate.py`: require `before`
only when `ORDER.index(lid) > 0`. I did not edit `site/`. All other checks pass, with 0 lessoncheck
problems. `figshot.cjs`: 7 figures, 0 problems; light and dark PNG files looked at.

**Lab and demo code.**

- New demo `SalesTotal` (Java and Kotlin): four workers add 1,000,000 sales, with the argument `run`,
  `start` (no join before the read) or `join` (the default). The old lesson described these three
  forms with no file to run.
- New demo `WaitingThreads` (Java and Kotlin): N threads that each sleep 120 ms.
- `ThreadCost` (Java, and a new Kotlin twin): it now adds 10,000 sales in one loop and with one
  thread for each sale, so the two times are on one line.
- `ParallelSum` (Java and Kotlin): thread counts 1, 2, 4, 8, 16, 32 in place of 1, 2, 4, 8, because
  the test Mac has 12 cores and the old list did not reach the limit.
- `LedgerTotals` (stub, solution, test): not changed.

**Measured.**

- `HelloThreads`, 3 runs: 12 cores, six Java threads (`main` and five daemons), the same order in
  each run. `worker-b` printed first in 1 run of 3.
- `HelloThreads` with `run()` (scratch copy), 3 runs: `hello from main` two times.
  With a second `a.start()` (scratch copy), 2 runs: `IllegalThreadStateException` in `main`, and the
  two workers still printed.
- `SalesTotal`, 3 launches of 5 runs for each form. `run`: each slice on `main`, total 50,500,000.
  `start`: 14 totals of 15 were 0, one was 12,625,000. `join`: 15 totals of 15 were 50,500,000.
  The old lesson said "about a quarter, then about three quarters" from a 4-core Linux computer;
  that result did not occur here.
- `ParallelSum`, 3 runs: 1 thread 324 to 332 ms, 2 threads 164 to 167, 4 threads 82 to 83,
  8 threads 42 to 57, 16 threads 45 to 57, 32 threads 42 to 48. The old numbers (510, 257, 121,
  125 ms on 4 cores) are gone. The gain stopped at 8 threads; `sysctl` gives 8 performance cores and
  4 efficiency cores. The lesson states the cause as probable.
- `WaitingThreads`: 12 threads 125 to 131 ms, 100 threads 129 to 134 ms (3 launches of 3 rounds),
  1,000 threads 159 to 161 ms.
- `ThreadCost`, 3 launches of 3 rounds: the loop 95 to 101 microseconds, the threads 377 to 507 ms,
  37 to 50 microseconds for each thread. The old lesson gave about 130 microseconds (Linux).
- `java -XX:+PrintFlagsFinal -version`: `ThreadStackSize = 2048`. The old lesson gave 1 MB for
  64-bit Linux; the lesson now gives the measured 2,048 KB and the 1,024 KB for Linux x64 from the
  page of the `java` command (fetched: Linux/x64 1024 KB, macOS/Aarch64 2048 KB).
- A scratch program with 1,000 threads that sleep, 3 runs: the virtual size grew by 2.1 GB, and the
  resident memory grew from 51 MB to 140 to 149 MB.
- `MainEndsFirst`, 3 runs: five pages after the line of `main`; the process ran 1.55 to 1.56 s.
  With `setDaemon(true)` (scratch copy), 3 runs: only the line of `main`.
- A worker that throws `IllegalStateException` (scratch): the stack trace is printed, `join()`
  returns, and `main` prints its next line.
- Default thread name `Thread-0`, and not a daemon. One `Thread.ofPlatform().name("sales-worker-", 0)`
  builder gave `sales-worker-0` and `sales-worker-1`.
- `jcmd <pid> Thread.print` on an idle program: also `VM Thread`, `GC Thread#0`,
  `C1 CompilerThread0`, `C2 CompilerThread0`.
- `parallelStream()` sum of the 1,000,000 sales: 50,500,000, on `main` and 11 threads of the common
  pool (parallelism 11).
- The Kotlin twins, one run each: the same results (`SalesTotalKt start`: five totals of 0;
  `ThreadCostKt`: 34 to 37 microseconds for each thread; `ParallelSumKt`: 327 ms to 41 ms).
  The lesson text gives the Java numbers.
- Lab: the stub fails 6 tests of 6 with `UnsupportedOperationException`, and
  `:concurrency:solutionTest --tests 'workbench.concurrency.l01.*'` passes 6 of 6 in two runs.

**Video lines that are now wrong** (`videos/captions/Conc01Threads.vtt`, slug `conc01-threads`).

- "On JDK 21, the list has six." The lesson measures the same six threads on JDK 25.
- "The lesson ran it five times. The first total came out at about a quarter of the right answer,
  and the other four at about three quarters." The lesson now gives: 14 totals of 15 were 0, and one
  was a quarter.
- "On a bigger job of the same shape, on four cores, the lesson's timing demo took 510 ms on one
  thread, and 121 on four." The lesson now gives 324 ms on one thread and 82 ms on four, on 12 cores.
- "The owner's laptop has four cores" is part of the story, and the lesson no longer uses a
  four-core laptop.

**Not tested.** The statement that a thread that waits "uses no core" is shown only by the total
time of `WaitingThreads`; processor use was not measured. The sentence on web services in "Where you
meet it" comes from general knowledge, not from a run. The guarantee of `join()` comes from the Java
Language Specification, section 17.4.5, and was not read again for this redo. The minutes (70) are an
estimate: 14 minutes to read, 24 for the boxes, 15 for the task, 6 for the questions, 4 for the drill
and 6 for the video.

**Parts and figures.**

1. The threads you already have: figure "Each thread has its own stack, and all threads share one heap".
2. run() is a plain call, and start() makes a thread: figure "run() does the work on main, and only start() gives it to a new thread".
3. join() waits for a thread: figure "Without join(), four runs of five read a total of 0".
4. Busy work gains speed up to the number of cores: figure "From 8 threads up, more threads gave no more speed on the test Mac".
5. Threads that wait need no core: figure "1,000 threads that wait took 161 ms, and 12 threads took 131 ms".
6. What a thread costs: figure "A new thread for each sale took 401 ms, and one loop took 0.1 ms".
7. The JVM waits for each thread that is not a daemon: figure "The JVM exits after the worker ends, 1.5 seconds after main returned".

## Figures, second pass

- Part 3, join() waits for a thread: chart to compare. The text says that `main` adds the slots before the workers write them. The bars gave only the result.
- Part 6, What a thread costs: chart to no figure. The part has two times, and the text gives the two. The text now also says "about 0.1 ms", because the stage uses this number.
