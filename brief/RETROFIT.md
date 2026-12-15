# Redo log

One entry for each lesson that is redone in format 2 (see `brief/LESSON2.md`): what changed, what was
measured, what was not tested.

The test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5 (Homebrew).

## conc-03 Race conditions: why count++ lies

**Changed.** Six parts in place of five: the old last section had two concepts, so it is now "Three
fixes, and the limit of one call" and "Fix the counter, then measure the time". The opening and the
closing are gone. New: "Before you start", one figure for each part (four new ones, one redrawn, and
the simulator), a box to read the bytecode, a box to choose a fix. The lab has five steps in place of
six. The video stays at section index 1.

**Measured.**

- `RaceDemo`, 1,000,000 increments for each thread, 3 launches of 5 runs: no run printed 2,000,000.
  Lowest 997,235, highest 1,994,160. The old lesson showed one exact run of five on a 4-core Linux
  computer; that result did not occur here, so the lesson does not say it.
- `RaceDemo` with `-Pargs=1000`: all five runs printed 2,000.
- `RaceDemo` with no `volatile` (a scratch copy): runs 3 to 5 printed 2,000,000 in 3 launches of 3.
  The lesson gives this result. The cause (the JIT compiler keeps the field in a register) is stated
  as probable, not as measured.
- `javap -c -p` on `RaceDemo.class`: `getstatic`, `iconst_1`, `iadd`, `putstatic`.
- `LostDepositDemo`, 3 runs: the plain field kept 250,743 to 392,607 of 1,600,000; `put(get() + 1)`
  kept 186,109 to 234,686; `merge` kept 1,600,000 each time. `compute` (scratch copy): 1,600,000 in
  3 runs.
- `DoublePostingDemo`, 3 runs: 2,394, 2,396 and 1,869 times recorded for 1,000 payments. With
  `putIfAbsent` (scratch copy): 1,000 in 3 runs.
- The two fixes of the counter (scratch file, 2 launches of 5 runs each): 2,000,000 each time.
  Times: broken 13 to 41 ms, `synchronized` 7 to 56 ms, `AtomicInteger` 8 to 16 ms. The old lesson
  gave 41 to 54 ms and 28 to 220 ms from another computer; those numbers are gone.
- Lab: the stubs fail 5 tests of 5, and `:concurrency:solutionTest` passes for `l03`.

- The Kotlin twins, one run each: `RaceDemoKt` lost 656,357 to 912,070 in five runs;
  `LostDepositDemoKt` kept 294,935 and 255,119, and `merge` kept 1,600,000; `DoublePostingDemoKt`
  recorded 5,073 times for 1,000 payments. The lesson text gives the Java numbers.

**Not tested.** The database advice (a unique key for the payment id). The facts of the Java Language Specification,
chapter 17, in "Go deeper" come from the specification and were not read again for this redo. The
minutes (55) are an estimate.
