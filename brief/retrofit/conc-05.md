## conc-05 wait, notify and guarded blocks

**Changed.** Six parts in place of four. The old first section had the guarded block, the wait set
and the entry set, and the lost wake-up. It is now three parts: "Wait for an order with wait(), not
with a loop", "A woken thread must get the lock again" and "Change the data first, and wait for the
data". The part with the video stays at section index 1 with the same subject (a second cook and
the `while` loop); its title is now "A second cook: put each wait() in a loop", because the checker
reads "a while" as a vague time. The opening, the closing and the aside on Kotlin are gone (the
Kotlin point is in the compare note). New: "Before you start", six figures (the old lesson had one),
two demos, `analogy`, `in_your_world`, `mistake`. The lab has five steps in place of six. The last
part shows only `put()`, so that `take()` stays work for the lab; it has no box.

**Validator.** `validate.py`: OK, 0 errors. `figshot.cjs`: 6 figures, 0 problems; light and dark PNG
files looked at. The generator has one helper, `spans`, for a timeline with bars that do not start
at zero.

**Lab and demo code.**

- New demo `WokenThread` (Java and Kotlin): a cook in `wait()`, and a waiter that calls
  `notifyAll()` and keeps the lock for 500 ms. It prints the state of the cook with the time.
- New demo `SignalFirst` (Java and Kotlin): the dish is ready before the waiter calls `wait()`.
  With the argument `state`, the waiter waits for a field.
- `BoundedBufferTest`: one new test, "2 producers and 2 consumers move 20,000 items through 1 slot,
  and no thread waits without end" (limit 10 s). Reason: a solution with `notify()` passed all six
  old tests on the test Mac. With the new test it fails (`execution timed out after 10000 ms`).
- `BoundedBuffer` (stub and solution), `BusyWaitDemo`, `IfInsteadOfWhile`, `NotifyStall`,
  `KotlinGuarded.kt`: not changed.

**Measured.**

- `BusyWaitDemo`, 3 runs: 1,003 to 1,018 ms of CPU for the cook that spins, 0 ms for the cook in
  `wait()` (the old lesson: 992 to 1,037 ms). Kotlin: 1,018 and 0 ms. Without the `synchronized`
  block (scratch copy): `IllegalMonitorStateException: current thread is not owner`.
- `IfInsteadOfWhile`, 3 runs and Kotlin once: `cook-1 took order-1`, `cook-2 failed:
  java.util.NoSuchElementException`; the two lines changed places in one run. With `while` (scratch
  copy), 3 runs: `cook-1 took order-1`, the line about the second order, `cook-2 took order-2`.
- `WokenThread`, 3 runs: `WAITING` at 24 to 27 ms, `notifyAll()` at 39 to 42 ms, `BLOCKED` at 297 to
  303 ms, the waiter left at 544 to 553 ms, and the cook took the order 0 to 1 ms later. Kotlin: the
  same lines (34, 46, 299, 553, 554 ms).
- `SignalFirst`, 3 runs: `WAITING` after 2,018 to 2,019 ms; with `state`, `TERMINATED` after 8 to
  9 ms. Kotlin: 2,011 ms and 2 ms.
- `NotifyStall`, 10 runs: each run stopped, after 2 to 115 orders, with four threads `WAITING` (the
  old lesson: 1 to 8 orders). With `all`, 3 runs: 206,651 to 561,438 orders in 5 seconds (the old
  lesson: 136,000 to 139,000). Kotlin: stopped after 1 order; 475,213 orders with `all`.
- `wait()` and `notifyAll()` with no lock (scratch): `IllegalMonitorStateException: current thread
  is not owner`. `notifyAll()` in the lock with no thread in `wait()`: no exception.
- An interrupt of a thread in `wait()` (scratch): in the catch block, `holdsLock=true` and
  `isInterrupted=false`. With the lock held by `main`, the thread was `BLOCKED` 300 ms after the
  interrupt, and the catch block ran after the release.
- The worked example (scratch, limit 2 s), 3 runs: the `if` form returned `false` after 202 to
  210 ms when a `notifyAll()` came at 200 ms; the form with a deadline returned `false` after 2,001
  to 2,008 ms, and `true` after 500 to 507 ms when the dish was ready at 500 ms.
- Buffer forms in a copy of the large test (scratch, 4 producers, 4 consumers, 100,000 items, 8
  slots), 3 runs: `while` and `notifyAll()` passed 3 of 3; `if` failed 2 of 3 with
  `NoSuchElementException` and passed 1 of 3; `while` and `notify()` passed 3 of 3. With 1 slot,
  `notify()` stopped in 3 of 3 with all eight threads `WAITING`.
- A thread dump of `SignalFirst`: `"waiter" ... in Object.wait()`, `WAITING (on object monitor)`,
  `- waiting on <0x...> (a java.lang.Object)`.
- JFR on `WokenThread`: `jdk.JavaMonitorWait` with `duration = 519 ms`, `notifier = "waiter"`,
  `timedOut = false`.
- Kotlin 2.4.21: `lock.wait()` on an `Any` stops with `Unresolved reference 'wait' on receiver of
  type 'Any'`. The Kotlin code of the drill and of the worked example compiled and ran in a scratch
  file (`took 0` to `took 4`, `false`, `true`). `KotlinGuardedKt`: `took 0` to `took 4`.
- `ArrayBlockingQueue.java` in `src.zip` of the JDK 25 of the test Mac: `Condition notEmpty`,
  `Condition notFull`, `while (count == 0) notEmpty.await();`.
- Lab: the stub fails 7 tests of 7 (the run took 14 s), and
  `:concurrency:solutionTest --tests 'workbench.concurrency.l05.*'` passes 7 of 7 in two runs.
- Sources read: the Javadoc of `Object.wait`, `notify` and `notifyAll` for JDK 25 (spurious wakeup,
  the arbitrary choice of `notify`, the monitor rule), JEP 491 (`Object.wait()` and virtual threads).

**Removed, because no run or source of this task supports it.** The JDK 26 fix "Notification can be
lost due to interrupt in Object.wait"; the JFR event `jdk.JavaMonitorNotify` as a JDK 25 addition;
the history of `java.util.concurrent`; the connection pool example; the claim that a sleep of 50 ms
between two looks delays an order; the word "backpressure".

**Video lines that are now wrong** (`videos/captions/Conc05WaitLoop.vtt`, slug `conc05-wait-loop`).

- "In the demo, the kitchen stalled after 8 orders, with every thread WAITING." The lesson shows a
  run with 5 orders, and gives 2 to 115 orders for ten runs.
- "With notifyAll, the same four threads cooked 136,000 to 139,000 orders in five seconds, and never
  stalled." The lesson gives 206,651 to 561,438 orders.
- Still correct: "burned about a full second of processor time" (1,003 to 1,018 ms), and "Cook 2
  failed with NoSuchElementException".

**Not tested.** No spurious wakeup was seen in a run: the statement comes from the Javadoc. The
sequence of four steps that leads to the stop with `notify()` is one possible order, not a trace of
a run. The form `while` around `wait(2_000)` in the worked example ("each wake-up starts a new
wait") was not run. The statement about virtual threads comes from JEP 491. The new test was run
against the solution and against a solution with `notify()`, not against a solution with `if`. The
minutes (60) are an estimate: 11 minutes to read, 17 for the boxes, 15 for the task, 6 for the
questions, 6 for the drill and 5 for the video.

**Parts and figures.**

1. Wait for an order with wait(), not with a loop: figure "The cook that spins used 1,016 ms of CPU to wait 1 second, and the cook in wait() used 0 ms".
2. A second cook: put each wait() in a loop: figure "Cook 2 woke after cook 1 took the one order, and its if did not test the rail again".
3. A woken thread must get the lock again: figure "After notifyAll(), the cook was BLOCKED for 511 ms, until the waiter left its block".
4. Change the data first, and wait for the data: figure "The waiter that waited for a signal was still in wait() after 2 seconds".
5. Two kinds of threads on one monitor: use notifyAll(): figure "With notify(), the kitchen stopped after 5 orders, and with notifyAll() it cooked 525,930".
6. Build the bounded buffer in three steps: figure "put() is a guard, an act and a signal, in one synchronized block".

## Figures, second pass

- Part 1, Wait for an order with wait(): chart to sequence. The three things that `wait()` does are an order between the cook, the lock and the waiter.
- Part 4, Change the data first: chart to sequence. The signal comes before the wait.
- Part 5, Two kinds of threads on one monitor: chart to sequence. The figure shows which thread each `notify()` wakes.
