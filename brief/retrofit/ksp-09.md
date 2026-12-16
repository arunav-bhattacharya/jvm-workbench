## ksp-09 Choosing the tool: KSP, reflection, kapt or a compiler plugin

**Changed.** Six parts in place of four. kapt (part 3) and the port (part 4) are now two parts, and the three questions of the video
are part 6. The video stays at part 2 (the same index). The lab has five steps in place of nine. The minutes: 65.

**Figures.** No isometric scene: in no part is question 6 the first "yes".

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | A card with reflection takes six times as long, and it is still fast | bars | three numbers (question 1) |
| 2 | A second `Lamp` stops the build, and a new function next to it does not | compare | two ways for one job (question 3) |
| 3 | kapt writes a Java copy of each class before the processor starts | flow | one class goes through stages (question 5) |
| 4 | none | | the calls of javac and KSP: a table |
| 5 | Each target has its own KSP task and its own line | flow with two ways | one class goes to two tasks (question 5) |
| 6 | Three questions choose the tool, and the job comes before the speed | flow with decisions | questions in order (question 5) |

**Lab code.** No stub, solution, test or app file changed. New demos: `StubDemo.kt` (kapt in kctfork, with the real stub),
`RepackDemoJava` and `PortDemoJava`. `StubDemo` starts a second JVM, because kapt needs `--add-opens` for javac.
Solutions: 5 of 5 pass. Stubs: 5 of 5 fail. After the functions of the lab: 2, 2 and 5 pass.

**Measured** (the same Mac and versions; kctfork has Kotlin 2.4.20).

- `CardTiming`, six runs in the usual order and three in the other one, with a load above 40. The figure shows one run: 47, 211 and
  288 ns. Reflection: 3 to 7 times. Classes: 74 and 124, or 164 and 35.
- `RepackDemo`, `PortDemo`, `StubDemo` and the twins. A stub exists for a class with no annotation.
- A small multiplatform project in the scratch folder: the error for `ksp(...)`, and the task `kspKotlinJvm`.
- `ksp.useKSP2=false`: `KSP1 is no longer available`.

**From a source, and not from a run** (read in December 2026). Arrow, Koin, Room 3.0, Dagger, Data Binding, "up to 2x", the stubs
until the last kapt processor, targets other than the JVM, KSP 2 in the Gradle daemon.

**Facts that changed.** The first reflection card is slower than the first generated one: 35 to 79 ms against 9 to 30 ms. The old
lesson said that they are near. With javac, the second `Lamp` fails in the `Filer`, and not in the compiler.

**Removed.** DataFrame (the pages that we read do not say it clearly), kotlin-inject, the details of Moshi, `kspCommonMainMetadata`
(the page of the documentation does not name it now), the aside with the table of libraries.

**One failure.** A full `:ksp:solutionTest` failed one time, with a load above 40 and another writer in the module. The name of the
test was not kept. The same command alone, later: 55 of 55 pass.

**Not tested.** Linux. kapt in Gradle. A multiplatform build with two targets, and the output of KSP in it. A native executable.
The page was not built. The minutes are an estimate.

**Video (section 1).** "A warm reflection card cost about a fifth of a microsecond" is now 0.25 to 0.55 microseconds for plain
reflection. With stored fields, a fifth is still possible. The rest is correct. Its sentence on DataFrame was not checked.
