## conc-06 Deadlock, livelock and starvation

**Changed.** Seven parts in place of five. The old section "A lock that gives up: tryLock, livelock and
starvation" had three concepts; it is now "A lock that gives up: tryLock", "Livelock: the threads run,
and no work ends" and "Starvation: one thread gets almost no turn". The opening, the closing and the
aside ("why does the JVM not break the cycle") are gone; the point of the aside is two sentences in
the part on the thread dump, with the sentence of the Java Language Specification. New: "Before you
start", six figures (the old lesson had one), two demos, a guess about a measured result, a box for
the kitchen case, `analogy`, `in_your_world`, `mistake`. The lab keeps its five steps. The video stays
at section index 0, and that part keeps the subject of the video (Ana and Ben, two locks in opposite
orders) and the simulator.

**Validator.** `validate.py`: OK, 0 errors. `figshot.cjs`: 6 figures, 0 problems; light and dark PNG
files looked at. No helper for the kit.

**Lab and demo code.**

- New demo `GiveUpDemo` (Java and Kotlin): two opposite transfers on two `ReentrantLock` objects. Each
  transfer holds its first lock for 5 ms and calls `tryLock()` for the second lock; after a failure it
  releases the first lock and rests 1 to 19 ms. `-Pargs=lock` uses `lock()` (a deadlock on
  `ReentrantLock`), `-Pargs=norest` tries again at once (a livelock).
- New demo `StarvationDemo` (Java and Kotlin): four threads take one `ReentrantLock` in a loop for 2
  seconds, with 1 ms of work in the lock. `-Pargs=fair` uses a fair lock; a second argument `short`
  makes the work less than 1 microsecond.
- `OrderedLocks` (Java and Kotlin): new argument `argument` (locks in the order of the arguments). The
  threads are daemons, `main` waits 3 seconds at most and prints `stopped after N transfers` with the
  two states. The old box told the learner to edit the code and to stop the program with Ctrl+C.
- `LivelockDemo` (Java and Kotlin): the old demo joined each diner for 1 second, so it ran for 2
  seconds and the lesson said "one second". It now runs for about 1 second, prints the elapsed time,
  and prints the states of the two diners after 500 ms.
- `DeadlockDemo`, `Account`, `Transfers` (stub and solution), `TransfersTest`: not changed.

**Measured.**

- `DeadlockDemo`, 3 runs and Kotlin: `deadlocked threads: 2`, both `BLOCKED`, no `moved the money`.
  A scratch copy with no sleep, 10 runs: the two transfers ended each time, and
  `findDeadlockedThreads()` returned `null`.
- `jcmd <pid> Thread.print` on `DeadlockDemo -Pargs=wait` (JDK 25.0.5): the block in the lesson
  (`Found one Java-level deadlock`, objects `...b810` and `...b820`, `DeadlockDemo.java:42`,
  `Found 1 deadlock.`). CPU time 0.27 ms and 0.11 ms after 11.69 s. The old lesson showed a dump from
  JDK 21 with "under 2 ms in 35 seconds".
- `jcmd <pid> Thread.dump_to_file -format=json`: each thread has `tid`, `time`, `name`, `state`,
  `stack`; the two threads also have `blockedOn` and `monitorsOwned`. A second run prints
  `... exists, use -overwrite to overwrite`.
- A deadlock on two `ReentrantLock` objects (scratch copy of `GiveUpDemo` in `lock` mode, kept alive):
  `WAITING (parking)`, `parking to wait for <...> (a ...ReentrantLock$NonfairSync)`,
  `waiting for ownable synchronizer`, `Found 1 deadlock.` (also without `-l`).
- `jfr metadata` on JDK 25: 374 lines with `class`, no line with "deadlock".
- `OrderedLocks`, 3 runs: 12, 12 and 10 ms, total 2,000,000. Kotlin: 15 ms. With `argument`, 5 runs:
  stopped after 78, 39, 64, 3 and 43 transfers, both `BLOCKED`; Kotlin: 2,554. A scratch copy before
  the change of the demo, 10 runs: stopped after 64 to 682 transfers. The old lesson gave 33 to 50 ms,
  and a stop in five runs of six after 1,500 to 53,000 transfers (4-core Linux).
- `GiveUpDemo`, 6 runs: 1 attempt gave up, end after 41 to 58 ms. `lock`, 4 runs: `WAITING and
  WAITING`, `deadlocked threads: 2`. `norest`, 8 runs: 41, 615 (no end in 2 s, both threads
  `TIMED_WAITING`, 0 deadlocked), 201, 230, 104, 97, 117 and 9 attempts gave up. Kotlin: 1; deadlock;
  131 and 1.
- `LivelockDemo`, 3 runs after the change: 10,243,469, 10,845,440 and 9,283,749 handovers in 1,053 to
  1,058 ms, 0 meals, both `RUNNABLE` at 511 to 521 ms. `fixed`, 3 runs: 6 handovers, 2 meals. Kotlin:
  9,779,316 and 6. The old lesson gave "about 5.7 to 6 million".
- `StarvationDemo`, 3 runs: default lock, fewest turns 24, 63 and 142 of about 1,315; longest wait 469
  to 924 ms. `fair`: 333 to 340 turns for each teller, longest wait 4 to 7 ms. `default short`: 31.7 to
  31.9 million turns; `fair short`: 671,287 to 681,920. Kotlin, one run each: 150 turns as the fewest;
  329 to 330; 31.8 million; 678,037. A scratch program with four equal threads and short work showed
  no starvation with the default lock (24% to 26% each), so the demo uses 1 ms of work.
- The worked example (scratch program with the two classes), 3 runs: `deadlocked threads: 2`, after 1
  to 8 entries; the fixed form ended 200,000 `post` calls and 200,000 `flush` calls in 3 runs.
- A pool with one thread, and a task that waits for a second task of the same pool (scratch): no
  result after 2 s, `findDeadlockedThreads()` returned `null`, the pool thread was `WAITING` in
  `FutureTask.get`.
- The Kotlin code of the drill, of the compare block, of the `tryLock` block and of the fixed worked
  example compiled and ran with `kotlinc` in a scratch file (total 2,000,000; balance 200,000).
- Lab: the stub fails 5 tests of 5 (two with `execution timed out after 10000 ms`, two with
  `UnsupportedOperationException`, one with `expected: 4000 but was: 0`; the run took 21 s), and
  `:concurrency:solutionTest --tests 'workbench.concurrency.l06.*'` passes 5 of 5 in two runs.
- Sources read: JLS 17.1 ("neither prevents nor requires detection of deadlock conditions"); the
  Javadoc of `ThreadMXBean` (monitors and ownable synchronizers, `null`, no cycles with virtual
  threads); the Javadoc of `ReentrantLock` (fairness, `tryLock()` and the fair order); the Java
  Tutorials page on starvation and livelock; the PostgreSQL manual, section on deadlocks; the citation
  of the 1971 paper (from the Wikipedia page on deadlock; the paper itself was not read).

**Removed, because no run or source of this task supports it.** The Oracle error `ORA-00060`; the
history of the JSON dump (JDK 21, 26, 27) and the `formatVersion` field; the deadlock of 20 threads on
a pool of 20 database connections; the `System.identityHashCode` tie-break and the book reference;
"`hashCode()` is not a good key"; the writer that waits behind readers.

**Video lines that are now wrong** (`videos/captions/Conc06Deadlock.vtt`, slug `conc06-deadlock`).

- "With the lock order, every run finished, in 33 to 50 milliseconds, and the total stayed at
  2,000,000." The lesson gives 10 to 12 ms.
- "With the keys taken in argument order, it hung on five runs out of six. The sixth run finished.
  That's the same bug, hiding." The lesson gives five runs of five that stopped, after 3 to 78
  transfers.
- "In the demo, the spoon changed hands about 6 million times in one second." The lesson gives 9.3 to
  10.8 million times in about 1 second.
- Still correct: "Both sit in BLOCKED", "tryLock, which waits at most, say, 10 milliseconds", "the
  spoon changed hands 6 times, and both diners ate", "A fair lock serves the longest waiter first, at
  some cost in speed".

**Not tested.** The cause of the unequal turns with the default lock (the thread that releases the
lock takes it again before a parked thread is awake) is the usual explanation and was not measured.
The Kotlin form of the broken worked example was not compiled (the fixed form was). The kitchen case
with 20 cooks is an example, not a run. The statement about a `tryLock` limit of 5 seconds is
reasoning, not a run. The simulator was checked by the validator only, not clicked in a browser. The
box that deletes the sleep was run as a scratch copy in Java only. The minutes (75) are an estimate:
15 minutes to read, 28 for the boxes, 15 for the task, 6 for the questions, 4 for the drill and 5 for
the video.

**Parts and figures.**

1. Two transfers freeze each other: simulator "Two transfers that take two locks in opposite orders can stop each other".
2. Take a thread dump before you restart: figure "Each thread holds the lock that the other thread waits for".
3. Four conditions, and you remove one: figure "Each fix removes one condition, and one lock order removes the circle".
4. One lock order for each transfer: figure "With one lock order, transfer B waits for its first lock and holds nothing".
5. A lock that gives up: tryLock: figure "Transfer B gave up at 15 ms, released its lock, and moved the money at 49 ms".
6. Livelock: the threads run, and no work ends: figure "With no rest, the transfers gave up 9 to 230 times, and with a random rest 1 time".
7. Starvation: one thread gets almost no turn: figure "With the default lock, one teller got 24 turns of 1,316".

## Figures, second pass

- Part 4, One lock order: grid of steps to sequence. The order shows why the second transfer holds nothing while it waits. Figure 2 has the circle.
