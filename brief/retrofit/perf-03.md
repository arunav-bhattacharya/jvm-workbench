## perf-03 Benchmarking with JMH, and the traps it saves you from

**Changed.** Six parts in place of four. The video stays at part 1 (section 0). New: part 2 (two tests in one JVM), with a new demo. The old
"two rules" are now part 4 (return the result, empty benchmark) and part 5 (no `final` input). New: "Before you start", the box of part 5
(one word in `TrapsBench`). The minutes: 70.

**Figures.** No isometric scene: question 6 is not the first "yes" for a part.

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | With no use of the result, the clock measures nothing | compare | one loop in two versions (question 3) |
| 2 | The same code takes 3 times as long when it is the second one | chart, bars | four times (question 1) |
| 3 | JMH throws the warm-up away, and does it all again in a new JVM | flow | stages in an order (question 5) |
| 4 | Two of the four square roots cost the same as an empty method | chart, bars | five times (question 1) |
| 5 | With `final`, the number is in the method, and nobody reads the field | compare | one method in two versions (question 3) |
| 6 | none | `no_figure` | two methods with two numbers are a text block |

**Lab code** (`labs/performance/src/demo/.../l03/`; no stub, solution or test changed). New, in Java and in Kotlin: `OrderDemo`.
Solutions: 6 of 6 pass. Stubs: 5 of 6 fail, as lab step 1 says.

**Measured** (Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, JMH 1.37; load 5 to 8 at the start of each run).

- `NanoLoop`, three runs: 0.0000 ns from round 3 on, and 0.94 to 1.14 ns with the sum. With `Math.log` (a copy of the file): 0.0000 on
  JDK 25, 2.6 ns on JDK 21.0.13.
- `OrderDemo`, three runs: the second counter took 3 to 7 times as long; Kotlin 2.2 to 2.3 times. In run 2, `First` alone took 34.84 ns
  (the text says so). `-XX:+PrintCompilation` shows the uncommon trap and the new code, and `PrintInlining` shows the two types.
- `TrapsBench`, three runs, and three with `final double x`. The text shows run 2. In run 1, `sqrtDiscarded` had 0.714 with an error of 0.359.
- `WordCountBench`, three runs: 54,400 B/op. Kotlin, two runs: 56,000. `javap` on the stub and the solution of `ConstantInputBench`.
- The defaults of JMH 1.37 (5 forks, 5 + 5 rounds): from the constants in the jar.

**From a source, and not from a run.** The 1/20 ns (`JMHSample_11_Loops`). The 10 seconds of a default round (the old lesson; the jar has the
field, and the value was not printed). `-prof perfasm` (`JMHSample_35_Profilers`), only Linux.

**Facts that changed.** All times. The old text said that all time errors are larger than the score: here only one is. `Math.log` on JDK 21
was 10 to 13 ns. The old text said that the first rounds are slow: here the rounds with the sum are the same from round 1.

**Removed.** The list of all modes (`Throughput` as the default). The release date of JMH 1.37. Compiler blackholes and the warning about
different modes. `@Group`. The quotes of the samples. hsdis. The text about a Mac with four cores.

**Not tested.** Linux, and a Kotlin build with the JMH plugin. The minutes are an estimate. The page was not built.

**Video (`videos/captions/Perf03DeadCode.vtt`, section 0).** Other numbers now: 21, 22, 23 (0.07, 3.4, 0.2, 3.0), 28 ("near 3 nanoseconds",
"busy machine"), 53 (10 to 13 ns; now 2.6), 78 and 79 ("busy machine", "zero against three"). No line is wrong in its idea.
