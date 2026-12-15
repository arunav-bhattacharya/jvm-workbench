## conc-02 A thread's life: start, join, sleep, interrupt

**Changed.** Six parts in place of five. The old section "Weighing the ways to stop a thread" had
four concepts; it is now "Ask a thread to stop with interrupt()" and "A daemon thread is left, not
stopped" (the last part). The opening, the closing and the aside on coroutines are gone. New:
"Before you start", one figure for each part (five new ones, and the state map redrawn), a box that
takes a thread dump, a box that interrupts three threads, `analogy`, `in_your_world` and `mistake`.
The lab has five steps in place of six. The video stays at section index 0 (the six states).

**Validator.** `validate.py`: OK, 0 errors. `figshot.cjs`: 6 figures, 0 problems; light and dark PNG
files looked at. The generator has one helper, `bars_phone`, because the phone `bars` of the kit
draws its dashed mark through the row names when the mark is near the left edge.

**Lab and demo code.**

- `ThreadStates.java`: one line removed (`waiter.interrupt();` before the loop that interrupts all
  four threads). With the two interrupts, the Java demo printed `waiter interrupted, flag now true`
  in 3 runs of 3 on the test Mac, which is the opposite of the lesson and of the video. With one
  interrupt it prints `flag now false`, as the Kotlin twin did before.
- New demo `ThreadDump` (Java and Kotlin): three threads (in `sleep`, at a `synchronized` block, at
  a `ReentrantLock`); the demo runs `jcmd` on its own process and prints the three entries. With
  `-Pargs=30` it stays alive for 30 seconds, so the learner can run `jcmd` by hand.
- New demo `StopRequest` (Java and Kotlin): `interrupt()` on a thread in `sleep`, on a busy thread
  that reads the flag, and on a busy thread that does not.
- `JoinWithTimeout` (Java and Kotlin): each line now starts with the elapsed milliseconds, and the
  limit is an argument (100 ms by default).
- `OutboxRelay` (stub, solution, test), `InterruptFlag`, `DaemonDemo`, `KotlinRelay.kt`: not changed.

**Measured.**

- `ThreadStates` after the fix, 3 runs: `NEW`, `TIMED_WAITING`, `RUNNABLE`, `WAITING`, `BLOCKED`,
  `flag now false`, `TERMINATED`. With `wait(5_000)` (scratch copy): `TIMED_WAITING`, and the run
  took 2.8 s.
- The stub `OutboxRelay` in a scratch program: after `interrupt()` it printed
  `relay interrupted, carrying on` one time, and it was alive and `TIMED_WAITING` 5 s later. Its
  entry in `jcmd Thread.print` is the block in the lesson (`OutboxRelay.run(OutboxRelay.java:39)`).
  The old lesson showed a dump from JDK 21 (`Thread.sleep0`); JDK 25 shows `Thread.sleepNanos0`.
- A thread in `ServerSocket.accept()` (scratch): `RUNNABLE`.
- `ThreadDump`, 3 runs: `TIMED_WAITING (sleeping)`, `BLOCKED (on object monitor)`,
  `WAITING (parking)`. With an argument of 6: `main` is `TIMED_WAITING (sleeping)` in a dump by hand.
- `Thread.stop()` on JDK 25 (scratch): `UnsupportedOperationException`. The API page of `Thread` for
  JDK 26 was fetched: it has no `stop()` and it has the section "Thread Interruption". The old
  claims about JDK 20, JDK 23 and JDK 24 are gone from the lesson.
- `StopRequest`, 3 runs: interrupt at 219 to 220 ms, `sleeper` and `looks` at 237 to 239 ms, `deaf`
  at 1,475 to 1,478 ms. With the flag read in the loop of `deaf` (scratch copy), 3 runs: `deaf`
  ended at 220 to 225 ms after 2,904 to 2,963 batches.
- `InterruptFlag`, 3 runs: `false`, `true`, `true`, `true`, `false`. With no `me.interrupt()`
  (scratch copy): five times `false`.
- `interrupt()` directly after `start()` (scratch): the catch block printed `false`.
- `JoinWithTimeout`, 3 runs for each limit: 100 ms returned at 113 to 118 ms (`ended=false`,
  `price=0`), then `join()` at 508 to 513 ms; 2,000 ms returned at 509 to 520 ms (`ended=true`).
- `DaemonDemo`, 3 runs: four flush lines, no line of the `finally` block. With `setDaemon(false)`
  (scratch copy): the thread did not end (stopped by hand after 3 s). With `interrupt()` and
  `join()` (scratch copy), 3 runs: `metrics: finally block ran`.
- `setDaemon(true)` after `start()` (scratch): `IllegalThreadStateException`.
- A thread `BLOCKED` at a `synchronized` block, then interrupted (scratch): still `BLOCKED` 500 ms
  later, with its flag set.
- The Java loop of the compare block (scratch) and `KotlinRelayKt`: `relay stopped, flag = true`.
- The Kotlin twins, one run each: the same states, the same flags and the same dump lines;
  `StopRequestKt`: `deaf` at 1,499 ms; `JoinWithTimeoutKt`: 110 ms and 502 ms.
- Lab: the stub fails 5 tests of 5 (the run took 26 s), and
  `:concurrency:solutionTest --tests 'workbench.concurrency.l02.*'` passes 5 of 5 in two runs.

**Video lines that are now wrong** (`videos/captions/Conc02States.vtt`, slug `conc02-states`).

- "On JDK 21, it printed this." The lesson gives the same output from JDK 25.
- "Now say the relay reads from a queue, whose take() waits until there's something to take." and
  "On an empty queue, there's no clock, only a doorbell: another thread adding a message." The
  lesson no longer uses a queue for `WAITING`; it names `join()` and `wait()`.
- "It also writes each message into a shared logbook, inside a synchronized block." The lesson text
  no longer has the logbook (the demo `ThreadDump` uses the name for its lock).
- No other spoken number is in conflict. "flag now false" is correct again after the fix of
  `ThreadStates.java`.

**Not tested.** The statements about a thread pool and `shutdownNow()` come from the Javadoc of
`ExecutorService` (fetched), not from a run. The `ClosedByInterruptException` fact in "Go deeper"
comes from the Javadoc of `Thread.interrupt()` (fetched), not from a run. The worked example (the
send with retries) is not a lab file and was not compiled. The Kotlin form of the two edits in the
boxes (`isDaemon = false`, the changed loop condition) was not run. The minutes (65) are an
estimate: 10 minutes to read, 24 for the boxes, 15 for the task, 6 for the questions, 4 for the drill
and 5 for the video.

**Parts and figures.**

1. The six states a thread lives through: figure "A thread leaves RUNNABLE only to wait, and it comes back to RUNNABLE after each wait".
2. Read the states in a thread dump: figure "A thread that waits at a ReentrantLock shows WAITING, not BLOCKED".
3. Ask a thread to stop with interrupt(): figure "The thread that did not read the flag ran for 1.26 seconds after the interrupt".
4. The exception clears the flag: figure "sleep() clears the flag before it throws, so the catch block reads false".
5. Wait with join() and a time limit: figure "A join with a limit of 2 seconds returned after 512 ms, when the worker ended".
6. A daemon thread is left, not stopped: figure "The JVM left the daemon thread, and its finally block did not run".

## Figures, second pass

- Part 1, The six states: flow, a new title only. The old title said that a thread leaves `RUNNABLE` only to wait, and the drawing also has `TERMINATED`.
- Part 6, A daemon thread: grid to compare. Two lanes on one time scale show that the JVM exits before the `finally` block.
