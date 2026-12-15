## conc-12 Classic problems: producer-consumer, philosophers, readers-writers

**Changed.** Six parts in place of three. The old first section had the queue, the three ways to
stop and the three rules: it is now "One poison pill for each cook closes the kitchen" (with the
video, section index 0), "Three rules for the pills" and "An interrupt and a poll loop also stop the
cooks, at a cost". The old section on the philosophers is now "Five philosophers freeze in a circle"
(with the simulator) and "Two fixes: one fork order, or one seat less". The section on readers and
writers keeps one part. The opening, the closing and the aside ("why are these three called
classic?") are gone. New: "Before you start", five figures (the old lesson had one) and the
simulator, one demo, two demo modes, `analogy`, `in_your_world`, `mistake`. The lab has five steps
in place of six.

**Validator.** `validate.py`: OK, 0 errors. `figshot.cjs`: 5 figures, 0 problems (the part with the
simulator has no figure); light and dark PNG files looked at, with the Origin styles.

**Lab and demo code.**

- `PoisonPills` (Java and Kotlin): new mode `-Pargs=early` (the three pills go on the rail while
  the waiters start). Three new lines of output: `orders cooked`, `cooks still waiting`, `waiters
  still waiting`. The waiters are daemon threads now, so that the `early` mode ends.
- New demo `ClosingTime` (Java and Kotlin): three ways to stop three cooks (interrupt, `poll(1 s)`
  with a `volatile` flag, pills), with the orders cooked, the tickets on the rail and the time.
- `ReadersWriters` (Java and Kotlin): a third line for `new ReentrantReadWriteLock(true)`.
- `Philosophers` (Java and Kotlin): only the number format of the output (`1,000`, `3,040 ms`).
- `SettlementPipeline`, `DiningTable` (stub and solution), `ClassicProblemsTest`: not changed.

**Measured** (3 runs of each Java demo mode, 1 run of each Kotlin twin).

- `PoisonPills`: (1,065, 357, 578), (1,228, 76, 696), (504, 977, 519) orders for the three cooks;
  2,000 cooked; 0 cooks wait. The old lesson gave 511, 177 and 1,312. `onepill`: one cook got the
  pill after 975, 807, 535 orders; `cooks still waiting: 2 (WAITING in take)`. `early`: each cook
  got its pill after 0 orders, 0 of 2,000 cooked, `waiters still waiting: 2 (WAITING in put)`, the
  same in 3 runs. Kotlin: 656, 132, 1,212; 754; 0 and 2 waiters.
- `ClosingTime`: interrupt 147 of 200 with 50 tickets on the rail and 0 ms (3 runs the same); poll
  200 of 200 in 1,060, 1,058, 1,061 ms; pills 200 of 200 in 50, 49, 50 ms. Kotlin: 147 and 50 in
  0 ms; 1,054 ms; 51 ms.
- `Philosophers`: left fork first, 4 runs: 0 of 1,000 meals in 3,030 to 3,040 ms, 5 deadlocked.
  `ordered`, 7 runs: 1,000 meals in 1,497, 1,473, 1,469, 2,078, 1,474, 1,540, 1,496 ms. `waiter`,
  7 runs: 1,419, 1,358, 1,380, 1,905, 1,399, 1,760, 1,411 ms. The old lesson gave "about 1.2
  seconds" for the two fixes. Kotlin: 0 meals in 3,041 ms; 1,478 ms; 1,469 ms.
- `ReadersWriters`: readers-first 1,376, 1,370, 1,377 ms (old: 1,379); `ReentrantReadWriteLock`
  3, 3, 0 ms (old: 2); fair mode 2, 3, 3 ms. Kotlin: 1,324, 4 and 3 ms.
- Lab: the stub fails 6 tests of 6 in 48 s (three with `UnsupportedOperationException`, three with
  `execution timed out after 15000 ms`), and `:concurrency:solutionTest --tests
  'workbench.concurrency.l12.*'` passes 6 of 6 in two runs.
- Sources read in `src.zip` of the JDK 25 of the test Mac: `ArrayBlockingQueue.take()`
  (`lock.lockInterruptibly()`), `ReentrantReadWriteLock` (the Javadoc of the two modes, and the
  comment of `NonfairSync.readerShouldBlock`: "a heuristic to avoid indefinite writer starvation",
  "only a probabilistic effect"), `ThreadPoolExecutor.shutdownNow` ("interrupts tasks via
  Thread.interrupt").
- The folder of the jcstress samples on GitHub has `Classic_01_DiningPhilosophers.java` and
  `Classic_02_ProducerConsumerProblem.java` (read through the GitHub API).
- Scratch only, and not a number of the lesson: the Java and Kotlin code of the worked example
  (`closeKitchen`), of the drill (`runPipeline`) and of the compare block ran on JDK 25. The Kotlin
  `Channel` code ran with kotlinx-coroutines 1.11.0 and cooked 3,000 of 3,000 tickets.
  `"PILL" == new String("PILL")` is false, and `equals` is true.

**Removed** (subjects of the old lesson that the new lesson does not have).

- The aside on the history: Dijkstra 1965, Hoare, the 1971 paper of Courtois, Heymans and Parnas.
- How `take()` waits inside (it parks on the "not empty" condition of the queue).
- In "Go deeper": the solution of Chandy and Misra, reactive streams, and "writers still wait for
  other writers on the same rows".
- The sentence that a deadlock of forks is the form of bank transfers that lock two of many
  accounts (the lesson says only "the lock order of the bank transfers").
- The source "Java Concurrency in Practice, chapters 5 and 7" (replaced by the API page of
  `ThreadPoolExecutor`).

**Video lines that are now wrong** (`videos/captions/Conc12Classic.vtt`, slug `conc12-classic`).

- "The demo's cooks handled 511, 177 and 1,312 orders." The lesson gives 1,065, 357 and 578.
- Still correct: room for four on the rail, the interrupt before the look at the rail, "two cooks
  were still WAITING inside take", "That's 2,000", the three rules, "0 of 1,000 meals" and "all
  1,000".

**Not tested.** The Kotlin code blocks of the parts (`withLock` for the forks, the poll loop) were
not compiled as written; the demo twins have the same logic and ran. The statement on the policy
"writers first" (readers starve with a stream of writers) and the statement on `tryLock` without a
random pause come from reasoning and from conc-06, not from a run in this lesson. The page of the
PostgreSQL manual on multiversion concurrency control was not fetched in this task. A slow computer
can cook some orders in the `early` mode before the pills; the box says so. The minutes (60) are an
estimate: 14 minutes to read, 19 for the boxes, 15 for the task, 6 for the questions, 4 for the drill
and 4 for the video.

**Parts and figures.**

1. One poison pill for each cook closes the kitchen: figure "One pill stopped one cook, and the other two waited in take()".
2. Three rules for the pills: figure "Pills that came too early stopped the three cooks before the first order".
3. An interrupt and a poll loop also stop the cooks, at a cost: figure "The interrupt stopped the cooks at once, and 53 of 200 orders were not cooked".
4. Five philosophers freeze in a circle: simulator "Three philosophers who each take the left fork first can stop each other".
5. Two fixes: one fork order, or one seat less: figure "With one fork order, philosopher 4 takes fork 0 first, and the circle has a gap".
6. Readers and one writer: who waits at the price board: figure "With the readers-first lock the writer waited 1,376 ms, and with the lock of the JDK 3 ms".

## Figures, second pass

- Part 1, One poison pill for each cook: chart to compare. The cook that takes the pill removes it from the rail.
- Part 3, An interrupt and a poll loop: table of cards to chart. The reader compares two groups of three numbers.
- Part 5, One fork order: table of cards to compare. The arrow of philosopher 4 closes the circle or leaves a gap.
