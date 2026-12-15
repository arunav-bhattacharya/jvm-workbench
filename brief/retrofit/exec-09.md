# exec-09: retrofit to format 2

Test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5. Each demo ran three times in Java and one time in Kotlin. Times change with the load of the computer.

## Changed

- Six parts in place of five. The video `exec09-production` stays at section index 2, with the same subject: the four numbers of a pool.
- Part 1 (names) and part 2 (failures) were one section. Each one now has a demo and a figure of its own.
- The part on shutdown had only code. It now has a demo, `ShutdownOrderDemo`, with three modes.
- The shutdown text gave a limit of 20 s inside a grace period of 30 s. No run gave these numbers, so the text now says: choose a limit that is shorter than the time that your platform gives.
- The claim that `submit`, `invokeAll` and `supplyAsync` call `execute` is now measured (part 3 of `FailureDemo`).
- The lab has 5 steps and 3 hints (the old one had 6 and 4). The tests are the same.
- The compare is the `withContext` wrapper of `ContextDemo` in Java and Kotlin. The old one compared an MDC wrapper with the coroutine `MDCContext`.
- The worked example uses a real dump from `jcmd <pid> Thread.print` of `DeadlockDemo hang 2 2 hold`.
- Minutes: 65 (1,768 words in the parts / 130 + 20 try + 15 lab + 6 questions + 5 drill + 5.5 video = 65.1).

## Lab code

`labs/executors/src/demo/{java,kotlin}/workbench/executors/l09/`:

- `NamesDemo` (new): three pools of 2 threads, one stuck task, default names or `named`; `hold` keeps the JVM for 30 s for `jcmd`.
- `FailureDemo` (rewritten): adds `state()`, `exceptionNow()`, the `ExecutionException` of `get()`, and part 3, which counts the calls of `execute`.
- `MetricsDemo` (rewritten): measures the longest time in the queue; `nolimit` uses a queue with no limit.
- `DeadlockDemo` (rewritten): modes `hang`, `race`, `fixed`, `inline`, `twopools`; args threads and tables; prints the state of `bills-0` and the result of `findDeadlockedThreads()`; `hold` for `jcmd`. In `hang`, a latch gives each thread a bill task before the first fetch starts, so the result is the same in each run.
- `ShutdownOrderDemo` (new): modes `right`, `wrong`, `limit`.
- `ContextDemo`: not changed.

Stubs, solution and `ProductionTest` are not changed. Stubs: 8 of 8 tests fail. `solutionTest --rerun-tasks`: 8 of 8 pass in three runs.

## Measured

| Demo | Result (three runs) | Old lesson |
|---|---|---|
| `NamesDemo` | `pool-3-thread-1 WAITING in NamesDemo.waitForPrinter`; with `named`: `billing-0` | no demo |
| `FailureDemo` | handler line for `grill-0`, next task on `grill-1`; after `submit`, no handler line, `state()` is `FAILED` | same lines for parts 1 and 2 |
| `FailureDemo` part 3 | calls of `execute`: 1 after `submit`, 3 after `invokeAll` of two, 4 after `supplyAsync` | not measured |
| `MetricsDemo` | first row 2 active, 4 queued, 4 rejected; done 6; longest time in the queue 609 to 616 ms | same row; no time in the queue |
| `MetricsDemo nolimit` | first row 8 queued, 0 rejected; longest time in the queue 1,223 to 1,229 ms | "1.2 seconds", not from a demo |
| `ContextDemo` | `null`, `req-42`, `req-7` | same |
| `DeadlockDemo` | `active=2, queued=2, completed=0` after 300 ms and after 2 s more; `bills-0` is `WAITING` in `FutureTask.get`; no deadlock found | same first line |
| `DeadlockDemo hang 20 400` | `active=20, queued=400, completed=0`, two times | numbers in the text, no run |
| `DeadlockDemo race 20 400` | completed 20 to 22, queued 389 to 390, then no progress (Kotlin: 28 and 386) | no run |
| `DeadlockDemo fixed / inline / twopools 20 400` | 400 bills after 19 to 20, 14 to 18, 16 to 18 ms | no run |
| `DeadlockDemo fixed 2 2` | 2 bills after 8 to 19 ms | printed bills, no time |
| `ShutdownOrderDemo right` | cooked 6, billed 6 | no demo |
| `ShutdownOrderDemo wrong` | cooked 6, billed 0, cooked and not billed 6 | no demo |
| `ShutdownOrderDemo limit` | `shutdownNow()` returned 2 tasks, 2 interrupted, cooked 4, billed 4 | no demo |

From the Javadoc, not from a run: `getActiveCount` and `getCompletedTaskCount` are approximate; the three hook methods; what `findDeadlockedThreads` looks for; `state()` and `exceptionNow()` are from JDK 19.

## Removed

- The coroutine `MDCContext` compare (no Kotlin coroutine demo in the lab).
- Virtual threads and inheritable thread locals.
- Micrometer.
- "The default handler prints to `System.err`".
- "A cached pool hides the hang".
- `join()` in a `CompletableFuture` step (exec-06 has it).
- `@PreDestroy`, and "never leave a pool to the GC".
- The 20 s limit inside a 30 s grace period.
- The code of the `afterExecute` hook (the deeper part now describes the three hooks in text).

## Video lines now wrong (Exec09Production.vtt)

No measured number of the video is wrong: the board (2, 4, 4; queue 4, 2, 0; done 6), the 1.2 seconds, 20 threads and 400 tables, and "active two, queued two, completed zero" agree with the runs. Three lines differ from the text:

- "pool-3-thread-7": the lesson shows `pool-3-thread-1`.
- "Only time in queue shows it": the lesson says that the queue size shows it too (8 in the first row).
- "one deadline inside the 30 second grace period": the lesson gives no 30 s.

## Not tested

- Other computers and core counts, and a JDK other than 25.0.5.
- A real log library (SLF4J MDC), and scoped values (JEP 506): the lesson only names them.
- A real service that stops on a signal from its platform; the demos stop on their own.
- The `beforeExecute`, `afterExecute` and `terminated` hooks (from the Javadoc).

### Figures, second pass

- Part 4 (index 3). Was: table of cards. Now: sequence (question 4). Reason: two threads take turns, and the order decides. The results with no wrapper are in the caption.
- Part 6 (index 5). Was: compare, two rows of words. Now: compare with the path of the dishes (question 3). Reason: the arrow stops at the closed billing pool, and a grid of words is not a figure.
- Part 1 (index 0), round 2. Was: cards with words in rows and columns. Now: compare (question 3). Reason: a name leads to one pool or to three; a grid of words is not a figure.
- Part 2 (index 1), round 2. Was: cards with words in rows and columns. Now: compare (question 3). Reason: the Future is between the exception and the handler; a grid of words is not a figure.
