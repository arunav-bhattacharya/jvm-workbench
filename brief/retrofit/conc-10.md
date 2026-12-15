## conc-10 Synchronizers: latch, barrier, semaphore, phaser

**Changed.** Seven parts in place of four. The old latch section had the latch, the one-shot rule and
the two habits: it is now "Wait for three events with a CountDownLatch" (with the video, section
index 0) and "Count down in finally, and wait with a time limit". The old barrier section is now "A
CyclicBarrier makes a fixed group meet each round" and "A barrier waits for a party that does not
come". The old semaphore section is now "A Semaphore lets five calls in at one time" and "A permit
has no owner". The last part is the phaser. The opening, the closing and the aside on `join()` are
gone; the `join()` point is one paragraph of part 1. New: "Before you start", seven figures (the old
lesson had one), four demos, `analogy`, `in_your_world`, `mistake`. The lab has five steps in place of
six. The limit that the old last section gave (no owner, so the deadlock detector finds nothing) is
now in "Go deeper" with a demo, and in the quiz question with `from: conc-06`.

**Validator.** `validate.py`: OK, 0 errors. `figshot.cjs`: 7 figures, 0 problems; light and dark PNG
files looked at, with the Origin styles. The generator has two helpers copied from earlier
generators: `spans` (a timeline, from `conc05.py`) and `bars_phone` (from `conc02.py`).

**Lab and demo code.**

- `LatchDemo` (Java and Kotlin): two modes, the latch and `-Pargs=sleep`. The mode `stuck` is gone.
  The last line now measures a second `await()` after one more `countDown()`.
- New demo `MissedCountDown` (Java and Kotlin): one of three loads throws. With no argument,
  `countDown()` is the line after the load; with `-Pargs=finally` it is in a `finally` block.
- New demo `LatchRounds` (Java and Kotlin): three tills, three days, one latch of 3.
- `BarrierDemo` (Java and Kotlin): each line has the elapsed milliseconds; the work times are 20, 150
  and 200 ms (the old 50, 100, 150 gave a tie in `LatchRounds`); after day 4, `main` calls `await()`
  on the broken barrier and then `reset()`.
- `SemaphoreDemo` (Java and Kotlin): the number of permits is an argument (5 by default). The line
  about a `release()` with no `acquire()` moved to `PermitLeak`.
- New demo `PermitLeak` (Java and Kotlin): 5 permits, 5 calls that hold them, 3 callers that get an
  interrupt in `acquire()`, then 20 new calls. `-Pargs=fixed` puts `acquire()` before the `try`.
- New demo `PermitDeadlock` (Java and Kotlin): two threads each hold one permit of 2 and wait for a
  second; it prints the states and `findDeadlockedThreads()`. With `-Pargs=30` it stays alive.
- `PhaserDemo`, `IssuerGate`, `RoundRunner` (stub and solution), `SynchronizersTest`: not changed.

**Measured** (3 runs of each Java demo, 1 run of each Kotlin twin).

- `LatchDemo -Pargs=sleep`: doors at 267 to 271 ms with 2 lists not loaded (the old lesson: 271 ms).
  `LatchDemo`: lists at 217 to 221, 315 to 322 and 418 to 422 ms, doors at 420 to 423 ms; a second
  `await()` took 0 ms with `count=0`. The old lesson gave 228, 328 and 428 ms. Kotlin: 264 ms; 407 ms.
- `MissedCountDown`: `await returned false, count=1` after 2,014 to 2,023 ms. With `finally`:
  `true, count=0` after 419 to 426 ms, `failed=[stock counts]`. Kotlin: 2,011 and 415 ms.
- `LatchRounds`: 6,000, then 7,000 (correct 12,000) and 8,000 (correct 18,000) in 3 runs of 3, and
  in Kotlin. With the first work times (40, 100, 150 ms), one day 3 gave 10,000: a tie of two sleeps.
- `BarrierDemo`: 6,000, 12,000, 18,000, each closed by `till-2` (at 214 to 223, 442 to 460 and 652
  to 667 ms). Day 4: `TimeoutException` and `BrokenBarrierException` in the same millisecond, 301 to
  311 ms after day 3. In the last three runs, `till-1` got the timeout two times and `till-0` one
  time. `isBroken: true`, `a later await(): BrokenBarrierException`, `after reset(), isBroken: false`.
- `SemaphoreDemo`: 5 permits: most 5 calls, 517 to 528 ms (the old lesson: 502 ms). 20 permits: most
  20 calls, 141 to 142 ms. Kotlin: 517 and 132 ms.
- `PermitLeak`: 5 permits at the start, 8 after the three cancelled callers, and 8 of the 20 new
  calls at one time. With `fixed`: 5 and 5. `new Semaphore(5)` and one `release()`: 6 permits.
- `PermitDeadlock`: `WAITING in Semaphore.acquire()` two times, `permits: 0, threads in the queue: 2`,
  `findDeadlockedThreads(): null`. `jcmd <pid> Thread.print` with `-Pargs=12`: no line with
  "deadlock"; `WAITING (parking)`, `parking to wait for <0x...> (a java.util.concurrent.Semaphore$NonfairSync)`.
- `PhaserDemo`: 3, 2 and 2 parties, `terminated: true`.
- Lab: the stub fails 4 tests of 6 (`Expecting code to raise a throwable`, `expected: 2 but was: 3`,
  two times `UnsupportedOperationException`), and
  `:concurrency:solutionTest --tests 'workbench.concurrency.l10.*'` passes 6 of 6 in two runs.
- Sources read: the class comments of `CountDownLatch`, `CyclicBarrier`, `Semaphore` and `Phaser` in
  `src.zip` of the JDK 25 of the test Mac (the happens-before sentences, "all-or-none breakage
  model", the action on the last thread, "no requirement that a thread that releases a permit must
  have acquired that permit", 65535 parties, `Sync extends AbstractQueuedSynchronizer`, the
  `ReentrantLock` and the `Condition` of `CyclicBarrier`).
- Scratch only, and not a number of the lesson: the Java and Kotlin code of the worked example, of
  the compare block and of the drill compiled and ran (the first version left `main` `WAITING` in
  `CountDownLatch.await` after 2 s; the fixed version threw `tills failed` after about 410 ms).

**Removed** (subjects of the old lesson that the new lesson does not have).

- The bread for 0.00 and the tour bus picture of the barrier. The one analogy is the car park.
- "`countDown()` lowers the count with a compare-and-set": the lesson now gives the `Sync` class.
- The thread dump of a door thread that is `WAITING` in `CountDownLatch.await`: no demo shows it.
- "Fifteen customers are asked to try again" and "a limit of 5 drifts to 8, then 12": the lesson
  gives the measured 5 to 8.
- In "Go deeper": virtual threads and a semaphore, phaser tiering in detail, and the coroutine
  forms `Job.join()`, `awaitAll()` and channels.
- The mode `stuck` of `LatchDemo` (a load of one minute).

**Video lines that are now wrong** (`videos/captions/Conc10Synchronizers.vtt`, slug
`conc10-synchronizers`).

- "the first customer buys a loaf of bread for 0.00" and "The price list was still loading." The
  lesson has no such story, and in its demo the price list is the first list that is in.
- "The doors opened at 271 milliseconds, with two lists still loading." The lesson gives 270 ms
  (267 to 271).
- "Price list at 228 milliseconds: two left." "Offers at 328: one." "Stock counts at 428: zero." The
  lesson gives 217, 322 and 420 ms.
- The tour bus lines ("like a tour bus", "the guide counts heads first", "A guide would go and
  look."): the lesson no longer has this picture.
- "twenty customers pay together, and fifteen are refused." The lesson does not give the fifteen.
- "At most five, and 502 milliseconds: four waves of five." The lesson gives 520 to 528 ms.
- "Five drifts to eight, then twelve." The lesson gives 5 to 8, measured.
- Still correct: the three day totals with till 2, the day 4 exceptions, 3 parties then 2, six
  permits after the `release()` with no `acquire()`.

**Not tested.** The small Kotlin blocks in the parts were not compiled as written (the demos hold the
same calls). The statements "three copies can send 15 calls", "a thread of a pool does not end after
its task" and "the Kotlin standard library has no `withPermit` for this class" come from general
knowledge, not from a run. The facts on `drainPermits()`, `acquireUninterruptibly()`, the arrival
index, the fair semaphore, `invokeAll` and `CompletableFuture.allOf` come from the Javadoc. The link
to `kotlinx.coroutines.sync.Semaphore` was not fetched. `acquire(2)` as the fix of `PermitDeadlock`
was not run. The minutes (70) are an estimate: 15 minutes to read, 22 for the boxes, 15 for the
task, 6 for the questions, 4 for the drill and 6 for the video.

**Parts and figures.**

1. Wait for three events with a CountDownLatch: figure "The sleep opened the doors at 270 ms, and the last list came in at 420 ms".
2. Count down in finally, and wait with a time limit: figure "With no finally block, the door thread waited the full 2 seconds and got false".
3. A CyclicBarrier makes a fixed group meet each round: figure "One latch closed day 3 with 8,000, and the barrier closed it with the correct 18,000".
4. A barrier waits for a party that does not come: figure "One till ran out of time, and the barrier then failed the second till too".
5. A Semaphore lets five calls in at one time: figure "A Semaphore of 5 permits kept 20 callers at 5 calls at one time".
6. A permit has no owner: figure "Three cancelled callers raised the limit from 5 permits to 8".
7. A Phaser for a group that changes: figure "Helper 2 left after the count, and the phaser then waited for 2 parties".

## Figures, second pass

- Part 4, A barrier waits for a party: map to sequence. The timeout of one till breaks the barrier, and that fails the second till.
- Part 5, A Semaphore lets five calls in: chart to system, isometric (`brief/gen/iso/conc-10.js`). The semaphore is in front of the bank. The phone drawing has no link for `release()`: its legend says it.
- Part 7, A Phaser: chart to flow. The figure shows who works in each phase, and where helper 2 leaves.
