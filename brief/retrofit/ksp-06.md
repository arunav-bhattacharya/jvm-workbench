## ksp-06 Multiple rounds and deferred symbols

**Changed.** Six parts in format 2. The video stays at part 1. The opening, the closing, the aside and the bold rules are gone.
Each part has an action, a figure or a table, and a box. The minutes: 70.

**Figures.** No isometric scene: in no part is question 6 the first "yes".

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The card processor finds `LampReceipt` one round after it was written | sequence | parties that call each other in time (question 4) |
| 2 | The round that writes nothing is the last one | flow | one thing goes through stages (question 5) |
| 3 | `Van` waits one round, until its type exists | compare | the same class in two rounds (question 3) |
| 4 | One processor returns `Van`, and the two processors get it again | sequence | calls in time (question 4) |
| 5 | KSP forgets a class that still waits, so `finish()` must report it | compare | with and without the check (question 3) |
| 6 | none | | a grid of words: the table is in the text |

**Lab code.** No stub, solution, test or app file changed. New demos in `labs/ksp/src/demo/.../l06/demo/`: `RoundsDemoJava`,
`LastRoundDemo.kt`, `LastRoundDemoJava`. Solutions: 5 of 5 pass. Stubs: 4 of 5 fail, as lab step 1 says.

**Measured** (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, Gradle 9.8.2).

- The real build: 4 rounds. With two annotations on `Van`, with no guard (`FileAlreadyExistsException`), with `Trailer` with and
  without the check, with the services in the other order: each in a copy of the lab.
- The four demos, and the rounds of javac.

**From a source, and not from a run.** One processor instance, do not keep the `Resolver`, the promise of an error for deferred
symbols, `onError()` after an exception, and no promise on the order of processors (KSP documentation). The lesson says where a
run gave a different result.

**Removed.** The details of `getNewFiles()` and of `inDepth`.

**One failure.** A full `:ksp:solutionTest` failed one time, with a load above 40 and another writer in the module. The name of the
test was not kept. The same command alone, later: 55 of 55 pass.

**Not tested.** Linux. The page was not built. The minutes are an estimate.

**Video (section 0): no spoken line is wrong.**
