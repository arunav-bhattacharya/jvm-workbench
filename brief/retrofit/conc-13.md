## conc-13 Testing and debugging concurrent code

**Changed.** Seven parts in place of four. The old first section had the stress test, the harness,
the invariant and the timeouts: it is now "A stress test makes the test threads collide" (with the
video, section index 0) and "Check an invariant after join(), and give the test a time limit". The
old section on sleeps is now "Wait for the event, not for a time" and "Hold a thread at a known
point with a latch". The jcstress section keeps one part ("Let jcstress run one small test millions
of times"). The old last section is now "A thread dump shows what each thread waits for" and "A JFR
recording shows who waited, and for how long". The opening and the closing are gone. New: "Before
you start", seven figures (the old lesson had one), three demos, `analogy`, `in_your_world`,
`mistake`. The lab has five steps in place of six.

**Validator.** `validate.py`: OK, 0 errors. `figshot.cjs`: 7 figures, 0 problems; light and dark PNG
files looked at, with the Origin styles. The generator has one helper copied from `conc02.py`:
`bars_phone`.

**Lab and demo code.**

- `SleepVsLatch` (Java and Kotlin): one busy thread for each core (the old demo had 8, and the test
  Mac has 12 cores), the sleep in ms as an argument, and the time of the 100 runs in each line.
- New demo `RefundRace` (Java and Kotlin): a check-then-act ledger under the usual test and under a
  stress test, and a ledger with one `compute()` call under the stress test. The old lesson took
  "16,000" from the failure of a lab test.
- New demo `LoadsOnce` (Java and Kotlin): the two caches and the two tests of the worked example.
- New demo `StuckTills` (Java and Kotlin): a program for thread dumps, with one thread in each state
  of the list. The old lesson showed the dump of a scratch file (`Stuck.java`).
- `NaiveVsStress`, `JfrContention`, `Stress`, `RefundLedger` (stub and solution),
  `ConcurrencyTestingTest`: not changed.

**Measured** (3 runs of each Java demo, 1 run of each Kotlin twin).

- `NaiveVsStress`: the usual test failed 0, 6 and 2 of 20 runs; the stress test 20 of 20 each time.
  The old lesson gave 1 of 20. Kotlin: 0 and 20.
- `RefundRace`: usual test failed 1 of 20 rounds (12,000 cents) in each of 3 runs; stress test 20 of
  20 with 16,000 of 10,000 cents; one `compute()`: 0 of 20 with 10,000. Kotlin: 0, 20 and 0.
- `SleepVsLatch`, 12 busy threads: the sleep of 3 ms failed 1, 1 and 0 of 100, in 405, 413 and
  524 ms; the latch failed 0 of 100, in 215, 212 and 215 ms. With `-Pargs=10`: 0 failed, 1,381 ms,
  latch 221 ms. The old lesson gave 45 and 14 of 100 on a computer with 4 cores. The old demo with
  8 busy threads gave 1, 0 and 6 of 100 on the test Mac. Kotlin: 0 of 100 in 426 ms, latch 217 ms.
- `LoadsOnce`: the sleep test let the racy cache pass in 19, 18 and 19 of 20 runs (most loads 2);
  the held test failed it in 20 of 20 with 8 loads; `computeIfAbsent` passed 20 of 20 in the two
  tests. Kotlin: 16 of 20 (most loads 3), 0, 20, 20.
- jcstress 0.16 from the Maven archetype, JDK 25, in a scratch folder: `RefundCounterRace` gave
  `1, 1` 1,399,170,833 (43.80%), `1, 2` 884,840,942 (27.70%), `2, 1` 910,799,239 (28.51%), in 37 s.
  The old lesson gave 36.34% of about 1.95 billion samples on x86 Linux with JDK 21. With
  `AtomicInteger`: `Interesting tests: No matches`, 36 s. With `FORBIDDEN`: `[FAILED]`, `Observed
  forbidden state: 1, 1`, 42.14%. The first build with no `-proc:full` gave a
  `NullPointerException` in `TestList.getTests`.
- `StuckTills` with `jcmd <pid> Thread.print -l`, three dumps 4 s apart: `till-0` `TIMED_WAITING
  (sleeping)` with the lock `<0x000000702048bbe8>` under "Locked ownable synchronizers"; `till-1` to
  `till-3` `WAITING (parking)` for that address; `clerk-1` `BLOCKED (on object monitor)`; `idle-0`
  `WAITING (on object monitor)`; `busy-0` `RUNNABLE`. `till-1`: `cpu=0.16ms` three times, `elapsed`
  3.02 s, 7.15 s, 11.27 s. `busy-0`: `cpu` 2,812 ms, 6,941 ms, 11,066 ms. With no `-l`, the dump has
  no "Locked ownable synchronizers" line. `Thread.dump_to_file -format=json`: `state`,
  `parkBlocker` with `owner` "22", `blockedOn`. The Kotlin twin gave the same states.
- `JfrContention`: monitor 2, 5 and 3 events with 1,997, 1,995 and 1,996 ms; `ReentrantLock` 333,
  333 and 332 events with 1,689, 1,691 and 1,680 ms. `jfr print` of the third recording: `ledger-2`
  waited 63 ms after `ledger-0`, `ledger-4` 997 ms after `ledger-2`, `ledger-0` 937 ms after
  `ledger-4`. `jfr summary` has `jdk.JavaMonitorEnter`, `jdk.JavaMonitorWait`, `jdk.ThreadPark`, and
  no type with "Deadlock" in its name. Kotlin: 3 events with 1,997 ms, and 333 with 1,683 ms.
  `jcmd <pid> JFR.start duration=5s filename=...` on `StuckTills` made a file that `jfr summary`
  read.
- Lab: the stub fails 6 tests of 7 (five with `UnsupportedOperationException`, one with `expected:
  10000L but was: 16000L`), and `:concurrency:solutionTest --tests 'workbench.concurrency.l13.*'`
  passes 7 of 7 in two runs.
- Scratch only, and not a number of the lesson: the Java and Kotlin tests of the compare block and
  of the drill ran against the solution of the lab with JUnit 6.1.3 and AssertJ 3.27.7, and passed.

**Removed** (subjects of the old lesson that the new lesson does not have).

- The habit "more threads than cores". The demo has 8 threads on 12 cores and fails 20 of 20, so
  the lesson says "many threads" and gives the number of pairs.
- "A thousand increments take a few microseconds, about as long as starting a thread."
- ARM and x86 processors and the order of writes; the release dates of jcstress; "no official
  Gradle setup".
- The `IssuerGate` test with the fake bank (the fake `SlowBank` stays).
- JFR: "cheap enough to leave on in production", the container with PID 1, `ThreadMXBean`.
- In "Go deeper": termination tests and `BasicJMM_04_Progress`, `-m quick`, Lincheck, the commands
  for virtual threads.
- In the compare note: kotlinx-coroutines-test, and the statement that AssertJ needs `10_000L` in
  Kotlin. That statement is wrong with AssertJ 3.27.7: `assertThat(aLong).isEqualTo(10_000)` passed.
- The sources `metadata.xml`, `diagnosticCommand.hpp` and the book reference (replaced by the pages
  of `jcmd`, `jfr`, `Thread.State` and JEP 349).

**Video lines that are now wrong** (`videos/captions/Conc13Testing.vtt`, slug `conc13-testing`).

- "More customers than clerks: more threads than cores, the parts of the processor that each run
  one thread, so the system must switch between them." The lesson no longer has this habit.
- "The usual test failed once in twenty." and "And in another run, the usual test never failed at
  all." The lesson gives 0, 6 and 2 of 20.
- "In the lesson, eight busy threads kept every core working". The demo has one busy thread for
  each core, 12 on the test Mac.
- "45 times out of 100. A nap half as long again as the work was a coin toss." The lesson gives 1, 1
  and 0 of 100.
- "In one run of almost two billion samples, 1 and 1 came up 36 percent of the time." The lesson
  gives 3,194,811,014 samples and 43.80%.
- Still correct: 20 of 20 for the stress test, 16,000 for a sale of 10,000, zero failures of the
  latch, the three labels of jcstress.

**Not tested.** jcstress on an x86 computer. The pages of the jcstress README, of `jcmd`, of `jfr`
and of JEP 349 were not fetched in this task; the Maven command is the one of the old lesson, and it
ran. `SlowBank` and the two short test blocks of part 3 use types that the labs do not have, so they
were not compiled. `@Timeout` with a real deadlock was not run. The jcstress run is not a demo in
`labs/`: the learner runs it with Maven, outside the labs. The Maven run put the jcstress files into
`~/.m2/repository` of the test Mac. The minutes (75) are an estimate: 16 minutes to read, 30 for the
boxes (8 of them optional), 15 for the task, 6 for the questions, 5 for the drill and 5 for the
video.

**Parts and figures.**

1. A stress test makes the test threads collide: figure "The usual test found the race in 2 of 20 runs, and the stress test in 20 of 20".
2. Check an invariant after join(), and give the test a time limit: figure "Under the stress test, the check-then-act ledger refunded 16,000 cents for a sale of 10,000".
3. Wait for the event, not for a time: figure "The latch test ran 100 times in 215 ms with no failure, and the longer sleep needed 1,381 ms".
4. Hold a thread at a known point with a latch: figure "The sleep test found the racy cache in 1 of 20 runs, and the held test in 20 of 20".
5. Let jcstress run one small test millions of times: figure "In 3.19 billion samples, jcstress saw the lost refund in 43.80% of them".
6. A thread dump shows what each thread waits for: figure "Three tills wait for one lock, and its owner sleeps in a slow call".
7. A JFR recording shows who waited, and for how long: figure "The monitor gave 3 long waits in one second, and the ReentrantLock gave 332 short waits".

## Figures, second pass

- Part 1, A stress test: chart to compare. The threads meet or do not meet. The lengths of the bars are not measured. The stress test now has 8 bars for its 8 threads.
- Part 4, Hold a thread with a latch: chart to sequence. The order between the test, the callers and the loader makes the race come each time.
- Part 7, A JFR recording: a chart with different bars. The bars are now the times of the waits, not the counts. The mean of 5 ms is 1,680 ms divided by 332 waits.
