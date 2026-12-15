## conc-04 synchronized and intrinsic locks

**Changed.** Seven parts in place of four. The old first section had the lock, the two promises and
the auditor: it is now "Lock the transfer, and lock the reader too" (with the video, section index 0)
and "The two promises of a monitor" (with the simulator). The old section on the lock object is now
"Lock on a private final object" and "A string literal is a lock that all classes share". The old
last section is now "Keep slow calls out of the lock" and "Call listener code after you release the
lock". The opening, the closing and the aside on `volatile` are gone (the `volatile` point is in "Go
deeper"). New: "Before you start", six figures, a box that reads the bytecode, a box that counts with
four lock objects, `analogy`, `in_your_world`, `mistake`. The lab has five steps in place of six.
The part on listener code has no box: the lab is its exercise.

**Validator.** `validate.py`: OK, 0 errors. `figshot.cjs`: 6 figures, 0 problems; light and dark PNG
files looked at. No helper for the kit: the timeline of the string literal part is drawn with
`Svg.rect` in the generator.

**Lab and demo code.**

- New demo `LockChoice` (Java and Kotlin): eight threads count 800,000 declines with a lock on an
  `Integer` field, on `new Object()`, on `this` for a static count, and on a private final object.
  The Kotlin twin has three counters: Kotlin 2.4.21 stops at a lock on an `Int` with the error
  `Synchronizing on 'Int' is forbidden.`
- `ReentrancyDemo` (Java and Kotlin): each of the three levels prints `holds the lock?`, and `main`
  prints it after the call (`false`). The old demo printed it at two levels.
- `DeclineCounter.java` (stub): the comment names the warning `[identity]` in place of
  `[synchronization]`. No code line changed.
- `FxRateBoard`, the solutions, the test, `AuditDemo`, `SharedLiteralLock`, `SlowCallUnderLock`,
  `KotlinLocks.kt`: not changed.

**Measured.**

- `AuditDemo`, 3 runs: with no lock, 665,944 of 1,821,915, 5,349,638 of 11,206,957 and 1,636,589 of
  6,005,203 audits were wrong (37%, 48%, 27%). With the lock: 0 of 223,927, 957,137 and 682,911.
  The old lesson gave 2,813,398 of 41,004,159 (about 1 in 15) and 0 of 905,017. Kotlin, one run:
  412,096 of 1,883,119, and 0 of 393,890.
- `javap -c -p` on `AuditDemo.class`: `monitorenter` at 13, `monitorexit` at 35 and 41, and a second
  block at 49, 71 and 77. `javap` on the Kotlin `DeclineCounterKt`: the same two instructions.
  `HitCounterKt.hit`: flag `ACC_SYNCHRONIZED`.
- A thread that throws in a `synchronized` block (scratch): the next thread entered the block.
- `ReentrancyDemo`, 3 runs and Kotlin once: `true`, `true`, `true`, `false`. Without `synchronized`
  on `canCover` (scratch copy): line 3 still `true`.
- `LockChoice`, 6 runs: `Integer` field 284,524 to 343,703; `new Object()` 118,379 to 231,902;
  `this` for a static count 285,651 to 325,886; private final lock 800,000 each time. Kotlin, 3 runs:
  116,508 to 190,980; 288,791 to 468,391; 800,000.
- javac 25 with `--release 21`: `warning: [identity] attempt to synchronize on an instance of a
  value-based class` (two times for `DeclineCounter`). The old lesson said `[synchronization]`.
- `SharedLiteralLock`, 3 runs: `BLOCKED`, wait 897, 897 and 907 ms. Kotlin: 919 ms. With two
  different literals (scratch copy), 3 runs: `TERMINATED`, last line 208 to 217 ms.
- A caller that holds `synchronized (account)` for 500 ms (scratch): `withdraw()` was `BLOCKED` and
  waited 447 ms. `Integer.valueOf(42) == Integer.valueOf(42)`: `true`.
- `SlowCallUnderLock`, 3 runs: 1,842 to 1,866 ms in the lock, 233 to 238 ms outside. The old lesson
  gave 1,618 ms and 201 ms. Kotlin: 1,871 and 240 ms. With a sleep of 80 ms (scratch copy), 3 runs:
  3,451 to 3,469 ms and 436 to 445 ms.
- The worked example (scratch program, 8 threads, 1,000,000 cents each, limit 5,000,000, call of
  300 ms), 3 runs: lock on `this`: 8 of 8 payouts in 310 ms; one lock with the call in the block: 5
  payouts in 1,524 to 1,530 ms; the fixed form: 5 payouts in 309 to 311 ms.
- The Java code of the compare block and of the drill (scratch): `hits = 800000`; the board called a
  listener that subscribed in the loop with no exception.
- JFR on `SharedLiteralLock`: one `jdk.JavaMonitorEnter` event, `duration = 895 ms`,
  `monitorClass = java.lang.String`, `previousOwner = "token-refresh"`.
- Lab: the stub fails 3 tests of 4 (`expected: 800000 but was: 279190`; `helper thread could read
  the board within 2 s`; `ConcurrentModificationException`), and
  `:concurrency:solutionTest --tests 'workbench.concurrency.l04.*'` passes 4 of 4 in two runs.
- Sources read: JLS 17.1 and 17.4.5 (the monitor, many locks by one thread, the release before each
  later lock, `this` and the `Class` object), JEP 491 (delivered in JDK 24).

**Removed, because no run or source of this task supports it.** The fix in `java.util.logging` of
JDK 25; the history of `LockingMode` (JDK 23, 24, 26) and the object monitor table of JDK 27; the
JFR events `jdk.JavaMonitorNotify` and `jdk.JavaMonitorStatistics`; the book reference.

**Video lines that are now wrong** (`videos/captions/Conc04Monitor.vtt`, slug `conc04-monitor`).

- "In one run, the checker made about 41 million checks, and 2.8 million were wrong." and "That's
  about one check in fifteen." The lesson gives 665,944 of 1,821,915, and 27% to 48% in three runs.
- "Same test again: about 905,000 checks, and not one wrong total." The lesson gives 223,927 audits.
- "Forty times 40 is about 1,600." and "The demo measured 1,618 milliseconds." The lesson gives
  1,842 ms (1,842 to 1,866), at about 46 ms for each check.
- "201 milliseconds." The lesson gives 233 ms (233 to 238).
- Still correct: "waited about 900 milliseconds" (897 to 907 ms).

**Not tested.** The Kotlin code of the worked example, of the drill, of the quiz and of the small
blocks in the parts was not compiled (the Java forms of the worked example, the compare block and
the drill ran in scratch programs). The balance listener code of the last part is an example and
not a lab file; the two failures that the part reports come from the lab tests of `FxRateBoard`.
The statement about virtual threads comes from JEP 491, not from a run. The simulator was checked by
the validator only, not clicked in a browser. The minutes (60) are an estimate: 12 minutes to read,
19 for the boxes, 15 for the task, 6 for the questions, 4 for the drill and 5 for the video.

**Parts and figures.**

1. Lock the transfer, and lock the reader too: figure "The auditor with no lock read a wrong total in 37% of its audits".
2. The two promises of a monitor: simulator "A transfer in a lock, and two auditors".
3. A thread enters its own lock again: figure "One thread entered the same monitor three times, and it did not wait".
4. Lock on a private final object: figure "Only the private final lock counted each of the 800,000 declines".
5. A string literal is a lock that all classes share: figure "Metrics waited 897 ms for a lock that TokenCache held".
6. Keep slow calls out of the lock: figure "With the fraud check in the lock, 40 transfers took 1,842 ms in place of 233 ms".
7. Call listener code after you release the lock: figure "publish() holds the lock for two steps, and it calls the listeners after the release".

## Figures, second pass

- Part 1, Lock the transfer: chart to sequence. The order of the debit, the read and the credit is the cause of the wrong total. The next action no longer names the figure.
- Part 6, Keep slow calls out of the lock: chart to compare. The shape of the 40 checks shows why the time fell.
