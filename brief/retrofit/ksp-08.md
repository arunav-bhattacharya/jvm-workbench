## ksp-08 Testing a processor

**Changed.** Six parts in place of four. Golden files are now part 3, and the search for an error is part 6. The video stays at
part 2 (the same index). The lab has five steps in place of eight. The minutes: 75.

**Figures.** No isometric scene: in no part is question 6 the first "yes".

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | One JVM does all the steps, from source text to a call | flow | one text goes through stages (question 5) |
| 2 | The broken builder compiles, and it fails at the call | compare | the same call on two builders (question 3) |
| 3 | A golden file passes only when each character is the same | flow with three ends | one check, three results (question 5) |
| 4 | A test checks the severity, the file, the line and the text | anatomy | one message and its fields (question 2) |
| 5 | Only the real build reads the services file | compare | the same error in two kinds of test (question 3) |
| 6 | none | | a list of three steps |

**Lab code.** No stub, solution, test or golden file changed. New demos: `ErrorLinesDemo.kt` and `WeakTestsDemoJava`, which is the
javac twin of the two Kotlin demos. In `WeakTestsDemo.kt`, `DemoCompiler` is now `internal`, so that the new demo can use it.
Solutions: 10 of 10 pass. Stubs: 10 of 10 fail. After each step of the lab: 0, 5, 6 and 10 pass.

**Measured** (the same Mac and versions, kctfork 0.14.0).

- The four checks, with the bug and without it, and the javac twin. One space in a golden file, and `UPDATE_GOLDEN=true`.
- The time of three compiles, three times, with much other work: 3.0, 3.5, 3.5 s; 3.1, 2.8, 2.5 s; 0.30, 0.21, 0.30 s.
- A wrong name in the services file: 10 tests pass, and the build fails. An empty file: `No providers found`.
- `--info` and the names of the providers.

**From a source, and not from a run.** TestKit (Gradle documentation). The debugger in a real build (KSP2 documentation). `[]` in
KotlinPoet 2.4.0 (its changelog).

**Facts that changed.** A wrong name gives `Provider ... not found`, and not `No providers found`: the second is for an empty file.

**Removed.** The example code for compile-testing and Truth: the lab does not have it, so it did not run. A link to the library stays.
The history of the options of kctfork.

**One failure.** A full `:ksp:solutionTest` failed one time, with a load above 40 and another writer in the module. The name of the
test was not kept. The same command alone, later: 55 of 55 pass.

**Not tested.** Linux. TestKit. A debugger. The page was not built. The minutes are an estimate.

**Video (section 1): no spoken line is wrong.**
