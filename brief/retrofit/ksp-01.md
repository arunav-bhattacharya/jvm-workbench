## ksp-01 Code that writes code: what KSP is and where it runs

**Changed.** Six parts in format 2, in place of four. The old part 3 is now part 3, and the old part 4 is parts 4, 5 and 6. The opening,
the closing and the bold rules are gone. The video stays at section index 2. The minutes: 65.

**Figures.** No isometric scene: in no part is question 6 the first "yes".

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The class has `watts`, and the card by hand does not | compare | two states of one thing (question 3) |
| 2 | none | | a short text and the output of one program |
| 3 | The processor reads your file and adds a new file, and the compiler takes both | flow | one thing goes through stages (question 5) |
| 4 | none | | the list of tasks from Gradle shows the order |
| 5 | KSP sees the names and the types, and not the code in a body | anatomy | the parts of one file (question 2) |
| 6 | none | | a grid of words: a table |

**Lab code.** No stub, solution, test or app file changed. New demos in `labs/ksp/src/demo/.../l01/demo/`: `LimitsDemo.kt`,
`LimitsDemoJava`, `GeneratedCardDemoJava`, and `JavacInMemory` (a helper for the Java demos of lessons 1 to 5).
Solutions: 9 of 9 pass. Stubs: 6 of 9 fail.

**Measured** (Apple M2 Max with 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, KotlinPoet 2.4.0, kctfork 0.14.0, Gradle 9.8.2).

- The time of one card, 3 runs in Kotlin and 3 in Java: by hand 15 to 73 ns, reflection 191 to 575 ns (one round gave 1,728 ns).
  The first call: 3.5 to 9.2 ms by hand, 36 to 76 ms with reflection.
- `kspL01Kotlin` writes 4 files. An edit in a generated file is gone after the next run.
- A property in the class body is not on the card. KSP shows that a default exists, and not its value.
- JDK 21 runs a processor that is only on the class path, with a note. JDK 25 does not run it; `-proc:full` or
  `-processorpath` does.

**From a source, and not from a run.** KSP is not a compiler plugin and runs in the Gradle daemon (ksp2.md); "up to 2x faster" than kapt
(KSP README); `getDeclaredFields()` gives no promise on the order, `getRecordComponents()` does, and the `Processor` interface is
there since Java 6 (JDK source). The release notes of JDK 23 gave HTTP 403, and the lesson does not use them.

**Facts that changed.**

- The old text gave about 220 ns against 25 ns, and 48 ms against 18 ms for the first call. The lesson now gives the printed run and says
  that the numbers change from run to run.

**Removed.** The remark on the red call in an IDE (not tested). The word "drift": the text says that the card becomes stale.

**Not tested.** Linux. The speed of KSP against kapt. The page was not built. The minutes are an estimate.

**Video (section 2): spoken lines that are now weak.** "about 220 nanoseconds a card, against 25 by hand": see the ranges above. "faster way
to do the same job": from a source only.
