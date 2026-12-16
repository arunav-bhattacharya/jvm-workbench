## perf-01 From bytecode to machine code: interpreter, C1, C2

**Changed.** Seven parts in place of four. The video stays at part 1 (section 0). The old part 1 had two concepts: the faster
batches (part 1) and the limits of the tiers (part 2). The old part 4 is now the code cache (part 6) and the cold start (part 7).
New: part 5, why the JVM stops the use of code. New: "Before you start" (cls-02, cls-01), the analogy, "In your work", the
mistake. The opening, the closing and the bold rules are gone. The minutes: 80.

**Figures.** No isometric scene: question 6 is not the first "yes" for a part.

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The same batch went from 503 to 17 microseconds, in two steps | chart, bars | six numbers (question 1) |
| 2 | A method with one `if` gets to C2 at call 5,376 | flow | one method goes through three stages (question 5); the numbers of the other methods are in a text block |
| 3 | One digit in the line says which compiler works | anatomy | one line and its parts (question 2) |
| 4 | OSR code has its door at the loop, so a call can change over in the middle | compare, two panels | the same method in two compiled versions (question 3) |
| 5 | Two new types ended both C2 versions of `readingMillis` at 74 ms | chart, a time line | start and end of five versions (question 1) |
| 6 | The code of a short `javac` run fills 5 MB of the 240 | chart, bars to scale | three sizes (question 1) |
| 7 | With the notes of an earlier run, batch 2 is already fast | chart, bars | six numbers (question 1) |

**Lab code** (`labs/performance/src/demo/.../l01/`; no stub, solution or test changed).

- `TierStepsDemo`, new, Java and Kotlin: it counts the calls and the laps before each compile (`-Xbatch`).
- `WarmupDemo` and its twin: 400 batches in place of 12, and the times are printed after the work. With 12 batches, C2 was not
  ready before the program ended, so the old demo never showed C2.
- Solutions: 8 of 8 pass. Stubs: 8 of 8 fail with `NotImplementedError`, as lab step 1 says.

**Measured** (Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; other work ran on the Mac).

- `WarmupDemo`, three runs: batch 1 503 to 746 us, batch 12 57 to 88, batch 100 17 to 24. `-Xint`: 625 to 1,196. C1 only: 17 to 34
  from batch 12. A run with much load: 1,484, then 28 us at the end, with the same steps.
- `TierStepsDemo`: the same counts in each run, with JDK 21.0.13, 25.0.5 and 27.0.1, in Java and in Kotlin, and with
  `-XX:CompileThreshold=3000`. The limits from `-XX:+PrintFlagsFinal` are equal in the three JDKs.
- `Hot` with `-XX:+PrintCompilation` and with `-Xlog:deoptimization=debug`; `javap -c`.
- `javac -J-XX:+PrintCodeCache`: 4.9 to 5.1 MB, about 2,100 compiled methods; 830 to 882 with a cache of 3 MB.
- `WarmupDemo` in a JAR with an AOT cache, three runs: batch 2 68 to 83 us, and 404 to 411 us without.

**From a source, and not from a run.** The flags `s` and `!` (`compileTask.cpp`). The line is printed before the compile
(`compileBroker.cpp`). The message of a full code cache (`codeCache.cpp`). Tier 2 is faster than tier 3 by about 30%
(`compilationPolicy.hpp`).

**Facts that changed.**

- "C1 only is a touch faster than the default run, and C2 did not help" was wrong. The default run was still in tier 3, the C1 code
  that takes notes. C2 came later, and is about as fast as C1 with no notes.
- "One line each time a compile finishes" was wrong: the line comes when a compile starts.
- "Tier 4 after about 5,000 more calls" is true only for a method with something to note. A method with no branch and no call
  gets C2 at call 1,280, and a getter gets tier 1 at call 128.
- All times are new.

**Removed.** The odd batch 6 of 2.4 ms (not seen again). `Cannot have non-empty directory in paths` (no run now; boot-02 has the
rule). The quiet batch after a restart is now a run and not a claim.

**Not tested.** Linux, a full code cache. The minutes (80) are an estimate. The page was not built.

**Video (`videos/captions/Perf01Tiers.vtt`, section 0).** Wrong now: 68 to 75 (C1 only is faster, "C2 didn't help", the chef who
boils an egg, "C2 earns its slow compile on bigger code"). Only partly true: 51 ("C2 after about 5,000 more"). Other numbers or
facts of the demo: 4 ("twelve times in all", now 400), 6, 7, 11, 12, 14 to 16 (the odd batch), 66, 68, 69.
