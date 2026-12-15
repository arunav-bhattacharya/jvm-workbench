## exec-08 ForkJoinPool, work stealing and parallel streams

**Changed.** Eight parts in place of four. The old first section had two concepts (the `RecursiveTask`
and the threshold); the old second had two (work stealing, and the order of fork, compute and join);
the old third had three (the threads of a parallel stream, shared state, and work that is too small).
Each is now one part with a measured demo and a figure. The opening, the closing and the aside are
gone (the four cooks are the `analogy` field; JMH is a sentence and a link in the part on measuring).
New: "Before you start", eight figures (the old deque figure is drawn again with the kit), a box
with a demo for each part, and `analogy`, `in_your_world` and `mistake` as fields. The compare block
shows the class `Fees` of the demo in Java and Kotlin (the two ran). The worked example is now a
demo (`TipReportDemo`). The video stays at section index 1, with the same subject (an idle worker
steals the oldest task). The generator is `brief/gen/exec-08.py`.

**Lab code** (`labs/executors/src/.../l08/`, Java and Kotlin for each demo).

- `ForkJoinTest.stockLevelsRunsAllAtOnce` (changed): on the test Mac, the stub passed the old test,
  because a parallel stream has 12 threads there and the test needed 8. The test now makes
  `ForkJoinPool.getCommonPoolParallelism() + 5` lookups on an io pool of that size (16 on the test
  Mac), so a parallel stream cannot pass it on any computer. Stubs: 6 of 6 fail. `solutionTest`:
  6 of 6 pass, three runs. The stubs and the solution did not change.
- `WorkStealingDemo`: the first argument is now the order (`right`, `wrong`, `late`, `nofork`,
  `invokeall`). It records the size of each task that ran on a worker that did not make it, and
  prints `tasks that a thief took: N, the largest: ...`. The line with `pool.getStealCount()` is gone.
- `SharedStateDemo`: two new lines (a synchronized list, `forEachOrdered`), a `loop` mode (300
  rounds in one JVM), and no list of thread names (that is `StreamThreadsDemo` now).
- `StarvationDemo`: a new last line, `the common pool had N threads at the most`.
- `StreamThreadsDemo` (new): the threads of a parallel stream and their items, the thread of a
  `supplyAsync` with no pool; an argument sets the parallelism property.
- `WorthItDemo` (new): the mean time of one sum, sequential and parallel, for 1,000, 100,000 and
  10,000,000 numbers; `list` compares an `ArrayList` and a `LinkedList` of 1,000,000 numbers.
- `TipReportDemo` (new): the worked example (a shared `HashMap`, `groupingBy`, 40 calls of 20 ms in
  three ways, sequential against parallel).
- `PoolFactsDemo` (new): the four facts of "Go deeper".

**Measured** (the test Mac, three runs each if not said; the old lesson had numbers from a computer
with 4 cores and other load).

- `WorkStealingDemo`: one thread 819 to 824 ms, the pool of 4 workers 210 to 211 ms (old: 1,021 and
  869 ms), 16 leaves for each worker, 4 leaves at the same time; thieves took 5 to 8 of the 63
  forked tasks, the largest 1,000,000, 500,000, 500,000, 250,000, 250,000 payments.
- `wrong`: 824 to 836 ms, one thread 821 to 842 ms, 1 leaf at a time, thieves took 2 to 5 tasks, the
  leaves were on 3 or 4 workers (old: 1,002 ms against 905 ms, 29 steals). `late`: 823 to 831 ms.
  `nofork`: 826 to 895 ms. `invokeall`: 213 to 229 ms, 4 leaves at a time.
- Thresholds: 1,000,000 gave 2 leaves and 420 to 451 ms; 500 gave 4,096 leaves and 217 to 229 ms;
  1 gave 2,000,000 leaves and 378 to 396 ms.
- `StreamThreadsDemo`: 12 cores, parallelism 11, the stream ran on 12 threads, `main` did 125 to 188
  of 2,000 items (old: 3 workers and `main`). With `3`: 4 threads, `main` did 500 items. The same
  three lines with `java -Djava.util.concurrent.ForkJoinPool.common.parallelism=3` (one run).
- `WorthItDemo`: 1,000 numbers 0.3 us against 25.2 to 28.8 us; 100,000 numbers 30.2 to 33.3 us
  against 39.9 to 50.6 us; 10,000,000 numbers 3,142 to 3,212 us against 683 to 716 us. `list`:
  `ArrayList` 577 to 606 us against 259 to 303 us; `LinkedList` 2,184 to 2,235 us against 3,035 to
  3,085 us.
- `SharedStateDemo`: the shared `ArrayList` kept 14,970 to 22,791 of 100,000 ids (old: 50,522); the
  shared sum was 840,835,061 to 1,613,199,617 (old: right "by luck"); the synchronized list kept
  100,000 ids, not in order; `forEachOrdered` and `toList()` kept 100,000 ids in order. `loop`: 38 to
  54 of 300 rounds threw `ArrayIndexOutOfBoundsException`, 2 to 4 rounds kept all ids.
- `StarvationDemo` (48 lookups; old: 16): the tiny task waited 918 to 922 ms, the lookups were done
  at 1,267 to 1,268 ms, the pool had 11 threads (old: 1,202 ms and 1,335 ms). `io`: 0 to 1 ms, done
  at 345 to 347 ms (old: 5 ms and 419 ms). `managed`: 1 ms, done at 343 to 352 ms, 48 threads.
- `TipReportDemo`: the shared `HashMap` had 57.5% to 71.4% of the tips in 8 of 15 rounds and threw
  `ConcurrentModificationException` in 7; `groupingBy` had 100.0%; 40 names took 101 to 107 ms in a
  parallel stream, 27 to 33 ms on a pool of 40 threads, 1,038 to 1,077 ms in sequence; `groupingBy`
  took 6.94 to 7.53 ms sequential and 1.01 to 1.15 ms parallel.
- `PoolFactsDemo`: the same lines in three runs (a stream in a task of `ForkJoinPool(3)` ran on its
  three workers; `isShutdown()` of the common pool stayed `false`; `ForEachOps$ForEachTask.compute`
  under `CountedCompleter.exec`; `VirtualThread[#37]/runnable@ForkJoinPool-2-worker-1`).
- Each Kotlin twin ran one time, with the same lines. Its times were higher (for example 291 ms for
  the pool of 4 workers), because other writers used the computer at that time.
- Scratch, no number in the lesson: the drill answer in Java and Kotlin gave the right maximum; a
  task with `join` before `compute` failed the barrier of `runsHalvesInParallel` after its 5
  seconds; one stream with `supplyAsync` and then `join` ran 8 lookups one at a time.

**Removed.**

- The coroutine version of the compare block and the source for `Dispatchers.Default`: coroutines
  do not run in this lab module.
- "A worker runs its newest task because its data is still in the cache": not measured.
- "When a thief took the task, `join()` runs other tasks": not measured. The lesson keeps what the
  demo shows: the worker that forked ran 55 to 58 of the 63 forked tasks itself.
- "`CompletableFuture` uses `managedBlock` when a pool thread calls `join()`": not measured.
- "A container with 2 CPUs gets a common pool of one worker, and before JDK 25 `CompletableFuture`
  then used a new thread for each task": not measured here.
- "`ForkJoinPool` came with JDK 7", and the `SumTask` example (the class `Fees` of the demo takes
  its place).
- The count of `pool.getStealCount()` ("7 steals", "29 steals"): the demo counts the stolen tasks.

**Video lines now wrong** (`videos/captions/Exec08WorkStealing.vtt`).

- Cue 38: "869 milliseconds, against 1,021 for one thread". The lesson: 210 to 211 ms against 819
  to 824 ms.
- Cue 39: "only 7 steals". The lesson: thieves took 5 to 8 tasks.
- Cue 41: "Only 1.2 times faster ... other programs kept most of that machine's cores busy". The
  lesson: about 4 times.
- Cue 48: "the leaves still landed on all four workers, and there were more steals than before".
  The runs: 3 or 4 workers, and 2 to 5 stolen tasks.
- Cue 49: "It was a little slower than one thread". The runs: about the same time.
- Cue 60: "Here it has three workers". The test Mac: 11 workers.
- Cues 62, 65, 66: "16 lookups", "1,202 milliseconds", "waited over a second". The lesson: 48
  lookups, 918 to 922 ms.
- Cue 72: "the 16 lookups ... finish in 419 milliseconds, and the tiny task waits 5". The lesson:
  345 to 347 ms, and 0 to 1 ms.

**Not tested.** A computer with another number of cores. A JDK other than 25.0.5. A container with
a CPU limit. JMH. A real stock service on a network (each wait is a `Thread.sleep`). The properties
`threadFactory`, `exceptionHandler` and `maximumSpares`, and the parameter `asyncMode` (from the
Javadoc). The minutes (75) are an estimate.

### Figures, second pass

- Part 6 (index 5). Was: table of cards. Now: chart (question 1). Reason: six numbers to compare. Each pair of bars has its own scale.
