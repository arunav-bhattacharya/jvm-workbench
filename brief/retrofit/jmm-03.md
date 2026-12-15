## jmm-03 volatile: what it gives you and what it doesn't

**Changed.** Five parts in place of four. The video stays at section index 1, with the same subject
(`count++` on a volatile field is three steps). The old part 2 had two concepts, so check-then-act is
now its own part (index 2, with the simulator of the last seat as its figure), and "when volatile is
enough" is part 3. The old part 3 had three details; the reference and the array are part 4, and the
torn `long` moved to "Go deeper". The paragraph about the cost of volatile on x86 and on ARM is gone:
no run and no source of this redo supports it. The opening, the closing and the aside are gone. New:
"Before you start", four kit figures (two bar figures from runs, one table, one structure), a measured
guess, and two new demos.

**Lab code.** New demos, Java and Kotlin, in `labs/jmm/src/demo/{java,kotlin}/workbench/jmm/l03/`:

- `LastSeatDemo`: the last seat with two volatile fields, and with one lock.
- `VolatileArrayDemo`: a thread waits for one element of a `volatile boolean[]`; with `-Pargs=atomic`
  it waits on an `AtomicIntegerArray`.

No other lab file changed. `PaymentSession.java` was edited for one test (volatile on each field) and
then put back from a copy.

**Measured** (the test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5).

- `HalfVolatileDemo`, 3 launches of 3 runs. Plain: 5,558 to 145,859 of 524,288. Only `x` volatile:
  5,565 to 17,068. Both volatile: 0 in each run. In one run, the count with only `x` volatile (16,378)
  was larger than the plain count (5,558). The old lesson gave 168,073 to 232,147 for plain and 26,353
  to 67,837 for only `x`, and said that the count "dropped". `HalfVolatileDemoKt`, 1 launch: plain 6,574
  to 110,288; only `x` 4,266 to 10,956; both 0.
- `VolatileCounterDemo`, 3 launches: plain 1,918,740, 1,561,443, 1,319,938; volatile 1,600,256,
  1,562,821, 1,345,540; atomic and adder 4,000,000 each time. The old lesson gave plain 3,987,596 and
  volatile 3,348,221. On this Mac, the two counters lose more than half. `VolatileCounterDemoKt`, 3
  launches: plain 1,065,183 to 2,024,063; `@Volatile` 1,212,440 to 1,356,380; atomic and adder
  4,000,000. No run gave an exact plain counter.
- `LastSeatDemo` (new), 3 launches of 3 runs: the last seat sold two times in 15,670 to 32,880 tours
  of 524,288 with volatile fields, and in 0 with a lock. `LastSeatDemoKt`, 3 runs: 23,442 to 28,235; 0.
- Scratch test of `max = Math.max(max, x)` on a volatile field, two threads with 5 and 9, 6 runs: the
  field lost the 9 in 28 to 349 trials of 524,288.
- Scratch test of the mixed pattern (a `synchronized` writer, a volatile field), four threads of
  1,000,000 calls, 3 runs: 4,000,000 each time.
- `VolatileArrayDemo` (new), 3 runs: `gate thread still waiting 3 s later? true`. With `-Pargs=atomic`,
  3 runs: the gate thread saw the element after about 1.86 billion spins, and stopped. The Kotlin twin,
  1 run of each: the same.
- A scratch variant that reads the volatile reference again in each pass (`while (!flags[0])`) stopped
  in 3 runs of 3. It still has no happens-before link for the element, so the lesson does not give it
  as a fix, and the demo reads the reference one time.
- Lab: the stubs fail 4 tests of 5 (the Gradle run took 12 s). With `volatile` on each of the five
  fields, 2 tests of 5 fail in two runs (attempts 366,939 and 296,361 of 1,600,000; the money rule).
  `:jmm:solutionTest --tests 'workbench.jmm.l03.*'` passes 5 of 5, in two runs.

**From a source, read for this redo.** The synchronization order (JLS 17.4.4) and the rule for `long`
and `double` (JLS 17.7). The 553 samples of about 478 million: the comment of the jcstress sample
`AdvancedJMM_05_MisplacedVolatile` (AArch64). The torn values in 9,586,556 and 86,082 samples: the
comment of `BasicJMM_02_AccessAtomicity` (x86_32). The memory effects of `AtomicInteger.get` and of
`AtomicIntegerArray.get`, and the two statements about `LongAdder`: the JDK 25 source of those classes.
`@Volatile`: the Kotlin API page.

**Not tested.** No jcstress run. No x86 computer. The simulator was not clicked in a browser; its
result (`sold` ends at 2) is from a reading of its steps, which did not change. The circuit breaker of
the worked example has no run: its two faults are shown by reasoning. The minutes (60) are an estimate:
1,183 words of parts at 130 a minute, 19 minutes of boxes, 15 for the lab, 6 questions, a 4-minute
drill and a 5-minute video.

**Video lines that are now wrong or different** (`videos/captions/Jmm03Volatile.vtt`, section index 1).

- "In one run: 3,348,221. About 650,000 visitors walked in, and the board never heard of them." On
  this Mac, the volatile counter showed 1,345,540 to 1,600,256: about 2.4 to 2.7 million lost.
- "The plain counter, with no volatile at all, says 3,987,596. Closer!" Measured: 1,319,938 to
  1,918,740. The plain counter was the higher one in one launch of three.
- "In a run of the Kotlin version, the plain counter came out exact, and the volatile one lost
  985,479." Not seen: the Kotlin plain counter showed 1,065,183 to 2,024,063, and the `@Volatile`
  counter lost 2.6 to 2.8 million.
- "the keyword that fixed the stop loop": a reference to an earlier lesson by its order, not by its
  title.
- The lines "exactly 4,000,000" for `AtomicInteger` and `LongAdder`, the trace from 41 to 42, and the
  last seat sold two times agree with the runs. The quick check about `max` now has a measured answer
  in part 3 of the lesson.

### Figures, second pass

- Part 4 (index 3). Was: table of cards. Now: a table in the text, no figure. Reason: four kinds of field, each with one tool, are four rows with two properties.
