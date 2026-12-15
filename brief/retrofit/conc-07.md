## conc-07 Explicit locks: ReentrantLock, Condition, ReadWriteLock

**Changed.** Six parts in place of four. The old first section had `tryLock`, `lockInterruptibly`
and the `finally` rule; it is now "A lock that gives up: tryLock and lockInterruptibly" and "Put each
unlock() in a finally block". The old section on `ReadWriteLock` is now "Readers share a read lock"
(with a measure, and with the case where the read lock is slower) and "A read lock does not become a
write lock". The opening, the closing and the aside (`AbstractQueuedSynchronizer`) are gone. New:
"Before you start", six figures (the old lesson had none of the kit), two demos, a guess about a
measured result, `analogy`, `in_your_world`, `mistake`. The video stays at section index 0, and that
part keeps its subject (the interest job, the cash machine, the statement thread and the teller).

**Validator.** `validate.py`: OK, 0 errors (5 warnings: the word "unlock" in `unlock()`, and the
info line). `figshot.cjs`: 6 figures, 0 problems; light and dark PNG files looked at. One helper in
the generator: `spans` (a timeline with a dashed mark), the same helper as in `conc05.py`.

**Lab and demo code.**

- `TryLockDemo` (Java and Kotlin): each line now starts with the milliseconds since the three
  threads started, and `main` prints the two states in one line. New argument: the time limit of the
  cash machine in ms (`-Pargs=2000`).
- New demo `LeakedLock` (Java and Kotlin): a thread throws between `lock()` and `unlock()`; the demo
  prints the state of the thread, `lock.isLocked()`, and the result of `tryLock(1 s)` on a second
  thread. `-Pargs=finally` uses `try`/`finally` (Kotlin: `withLock`).
- New demo `ReadersShare` (Java and Kotlin): eight readers, no writer, three kinds of lock (plain
  `ReentrantLock`, read lock, optimistic read). Default: 25 reads of 10 ms for each thread.
  `-Pargs=fast`: reads of one field for 1 second.
- `WakeupCount`, `UpgradeDeadlock`, `OptimisticRead`, `LockBuffer`, `FxRateCache` (stub and
  solution), `ExplicitLocksTest`: not changed.
- Lab: stub fails 8 of 8 (two at the time limit of the test); `solutionTest` passes 8 of 8 in two
  runs with `--rerun-tasks`.

**Measured** (test Mac, JDK 25.0.5).

- `TryLockDemo`, 3 runs: cash machine at 201, 205, 210 ms; interrupt and statement thread at 410,
  410, 413 ms; teller at 1,402, 1,400, 1,397 ms (984 to 992 ms after the interrupt), with
  `interrupted=true`; states `WAITING` and `BLOCKED`. With `2000`: `cash-machine: got the lock` at
  1,396 ms. Kotlin: 204, 406, 1,404 ms; with `2000`: 1,389 ms.
- `LeakedLock`, 3 runs: `NullPointerException`, `teller-1 is TERMINATED, lock held: true`,
  `teller-2 got no lock in 1 second`. With `finally`: `lock held: false`, `teller-2 got the lock`.
  Kotlin: the same two results.
- Scratch `Misc.java`: `unlock()` with no lock, `await()` and `signal()` with no lock:
  `IllegalMonitorStateException`. `wait()` and `notify()` on a `Condition` with the lock held:
  `IllegalMonitorStateException: current thread is not owner`. `lockInterruptibly()` in a `try`
  with a set interrupt flag: the caller got `IllegalMonitorStateException` from the `finally`.
  Hold count 2 after two `lock()` calls; still locked after one `unlock()`. `awaitNanos(50 ms)` with
  no signal returned a negative number.
- `WakeupCount`, 3 runs: one condition 82,026 (375 ms), 57,466 (305 ms), 42,360 (259 ms); two
  conditions 35 (121 ms), 33 (125 ms), 27 (121 ms). Kotlin: 77,533 (378 ms) and 26 (113 ms). The old
  lesson gave 88,340 in 2,175 ms and 375 in 676 ms.
- Scratch `OneCondSignal.java` (one condition, `signal()`, 4 producers and 4 consumers, capacity 1),
  5 runs: stopped after 4, 3, 3, 4 and 10 items, all eight threads `WAITING`.
- `ReadersShare`, 3 runs: plain lock 2,642, 2,679, 2,660 ms; read lock 339, 344, 346 ms; optimistic
  341, 337, 343 ms. `fast`, 3 runs: plain lock 72.7, 69.5, 71.0 million reads; read lock 2.78, 2.33,
  2.88 million; optimistic 2.25, 2.06, 2.22 billion. Kotlin: 2,648 / 346 / 348 ms and 64.8 million /
  2.31 million / 2.00 billion.
- `UpgradeDeadlock`, 3 runs: the three lines in the lesson. Kotlin adds `kotlin write {} inside read
  {}: write locked = true, read holds = 0`. `-Pargs=hang` with `jcmd <pid> Thread.print -l`: `main`
  in `WAITING (parking)` at `ReentrantReadWriteLock$WriteLock.lock`, `Locked ownable synchronizers:
  None`, no line with "deadlock". Scratch: `findDeadlockedThreads()` returned `null` for one thread
  that tried the upgrade and for two such threads on one lock.
- `OptimisticRead`, 3 runs: reads 8,375,694 / 8,146,030 / 8,398,572; failed `validate()` 2,163,327 /
  2,084,851 / 2,193,000; torn caught 38,667 / 65,878 / 40,049; torn passed 0. Kotlin: 7,410,964 /
  2,374,840 / 3,659 / 0. The old lesson gave 843,481 reads, 22,969 failed, 12,960 torn.
- `StampedLock` (scratch): a second `tryWriteLock(1 s)` of the owner returned 0;
  `tryOptimisticRead()` under a writer returned 0; `tryConvertToWriteLock` gave a stamp from the only
  read lock and 0 with two read locks. A new reader of a `ReentrantReadWriteLock` got `false` from
  `tryLock(500 ms)` while a writer waited.
- Worked example (scratch `Worked.java`, 3 runs): `acc-2` after 0 ms; `acc-1` threw
  `AccountBusyException` after 103, 109, 103 ms; `new String("acc-1") == "acc-1"` false; 8 of 1,000
  ids on the stripe of `acc-1`. Kotlin snippets (scratch `Check7.kt`): compile and run; the Kotlin
  cache called the loader 1 time for 8 threads (one run).
- Sources read: Javadoc of `Condition` (spurious wake-up, `awaitNanos`), `StampedLock` (not
  reentrant, "wildly inconsistent"), Kotlin `write` (releases the read locks, not atomic).

**Removed (not measured or not needed).** `AbstractQueuedSynchronizer` and its queue; "costs about
the same as `synchronized`"; the claim on virtual threads and pinning; "5,000 reads a second, a
refresh each five seconds"; the fair read-write lock.

**Video lines now wrong** (`Conc07Locks.vtt`): "With one bench, 88,340 times, in about 2.2 seconds"
and "With two benches, 375 times, in about 0.7 seconds" (now 42,360 to 82,026 in 259 to 375 ms, and
27 to 35 in 121 to 125 ms). "Cash machines read it about 5,000 times a second, and a refresh job
replaces it every five seconds" is a number that the lesson does not give.

**Not tested.** The cause of the slow read lock with short reads (the lesson says "a probable
cause"). The Kotlin forms of the broken upgrade and of the worked example under load. `OptimisticRead`
and `ReadersShare` on a computer with fewer cores. The lab was not done by a learner; 70 minutes is
an estimate (1,760 words in the parts, six boxes of 4 minutes, lab 15, drill 5, six questions,
video 6).

**Parts and figures.**

1. A lock that gives up: tryLock and lockInterruptibly. "The teller at `synchronized` waited 992 ms
   after the interrupt, and the statement thread stopped at once"
2. Put each unlock() in a finally block. "With no finally block, the thread ended and the lock
   stayed held"
3. One Condition for each reason to wait. "One condition wasted 82,026 wake-ups, and two conditions
   wasted 35"
4. Readers share a read lock. "Eight readers took 2,642 ms with a plain lock, and 339 ms with a read
   lock"
5. A read lock does not become a write lock. "A thread with the read lock waits for a write lock
   that needs zero readers"
6. Read with no lock: the optimistic read of StampedLock. "validate() rejected 2,163,327 of
   8,375,694 reads, and no torn pair passed"

## Figures, second pass

- Part 3, One Condition for each reason to wait: chart to compare. One queue with two kinds of threads is the cause of the wasted wake-ups.
- Part 4, Readers share a read lock: chart to compare. Reads in turn and reads together are a difference of shape.
- Part 6, The optimistic read: chart to sequence. The writer comes between the stamp and the check.
