## perf-02 Inlining, deoptimization and intrinsics

**Changed.** Five parts in place of four. The video stays at part 1 (section 0). New: part 2, what C2 can do after the copy (the old
part 1 had only one sentence about it). New: "Before you start" (perf-01, cls-02), the analogy, "In your work", the mistake, the
drill. The opening, the closing and the bold rules are gone. The minutes: 65.

**Figures.** No isometric scene: question 6 is not the first "yes" for a part.

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | With the error text in its own method, the check fits into the caller | compare, two panels | one caller in two versions (question 3) |
| 2 | After the copy, the object never gets to the heap | compare, two panels | one call in two versions (question 3) |
| 3 | The third type makes the call slow | chart, bars | three times (question 1) |
| 4 | A trap sends the call to the interpreter, and C2 starts again with new notes | flow | one method goes through five stages (question 5) |
| 5 | none | `no_figure` | three methods with the same property are a table |

**Lab code** (`labs/performance/src/demo/.../l02/`; no stub, solution or test changed). New, each in Java and in Kotlin:

- `InlineBudgetDemo`: the same check at three call sites, and what C2 says.
- `AfterInlineDemo`: the bytes on the heap for each call, with and without the copy of a method.
- `TypeProfileDemo`: what C2 does with a call for four mixes of types.
- `HandLoopDemo`: a loop over bytes against `Arrays.equals`.
- Solutions: 4 of 4 pass. Stubs: 2 of 4 fail on the size, as lab step 1 says (49 and 68 bytes).

**Measured** (Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; other work ran on the Mac, load 30 to 80).

- `InlineBudgetDemo`, `AfterInlineDemo`, `TypeProfileDemo`: the same output in each run, three runs or more for each language. With
  JDK 21.0.13 the Java versions gave the same decisions and the same bytes.
- The changes in the "try" steps: one call in four gives `inline (hot)`; the field `last` gives 32.0 bytes; a mix of 80% gives
  `virtual call`.
- `MegamorphicBench`, four runs: 627 to 877 ns, 1,116 to 1,570, 3,819 to 4,542. The errors are larger than most values, so the lesson
  uses only the order.
- `HandLoopDemo`, four runs: 18.6 to 40.6 us against 2.3 to 4.1. Kotlin: 17.3 to 33.3 against 1.5 to 2.7.
- `InliningDemo`, `DeoptDemo`, `IntrinsicsDemo` in both languages, `javap -c`, and the answer of the drill (18 bytes, `inline (hot)`).

**From a source, and not from a run.** The limit of 325 bytes, the depth of 15 and the rule for large machine code
(`bytecodeInfo.cpp`; the values of the flags are from `-XX:+PrintFlagsFinal`, equal in JDK 21, 25 and 27). The limit of 400 compiles
(`globals.hpp`). "No promise" for intrinsics (`IntrinsicCandidate.java`).

**Facts that changed.** The times of `MegamorphicBench`. The words "hot" and "at a hot site" are now two different things in the text.

**Not tested.** Linux and x64. The minutes are an estimate. The page was not built.

**Video (`videos/captions/Perf02Inlining.vtt`, section 0).** No line is wrong. The first try of the new part 1 uses `InlineBudgetDemo`,
and the video uses `InliningDemo` (line 37), which is now in the worked example.
