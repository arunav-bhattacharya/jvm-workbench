## ksp-07 Incremental builds and processor options

**Changed.** Six parts in place of four. The wrong `Dependencies` are now part 3 (with the video, at the same index) and part 4
(no file, and `ALL_FILES`). The options are part 5 (read one) and part 6 (the option as an input of the task). The minutes: 75.

**Figures.** No isometric scene: in no part is question 6 the first "yes".

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | One edit, and the processor reads one file of four | flow | one edit goes through stages (question 5) |
| 2 | The edit makes the list dirty, and the list makes its four files dirty | flow with a fan | one effect goes on to the next (question 5) |
| 3 | With `aggregating = false`, a new file makes a list of one | compare | the same new file, two values (question 3) |
| 4 | none | | four choices with the same properties: a table |
| 5 | An option goes from the build file to the name of the generated file | flow | one value goes through stages (question 5) |
| 6 | Gradle does not see a value in a lambda, so it keeps the old output | compare | the same change, two ways (question 3) |

**Lab code.** No stub, solution, test or app file changed. New: `MasterListDemoJava`, the javac twin of `MasterListDemo.kt`.
Solutions: 5 of 5 pass. Stubs: 5 of 5 fail. After each function of the lab: 2, 3 and 5 pass.

**Measured** (the same Mac and versions; the experiments in a copy of the labs, with no build cache).

- `touch`: `UP-TO-DATE`. A comment: 66.67% in `l07`, 25.00% in `l08`. `Rug.kt`: 71.43%. `Mirror.kt` with the wrong value: 12.50%.
- The table of part 4: 16 runs, each from a full build with four classes.
- `arg()`, a lambda provider, a provider class with `@get:Input`, and a value with a space: a temporary edit of the copy.
- The missing name and `moving-day`, each with the message of the lesson. `ksp.incremental=false`.

**From a source, and not from a run.** Gradle and the categories for javac processors (Gradle, Java plugin). Resolution tracing
(KSP documentation).

**Facts that changed.** Each command needs `--no-build-cache`: with the cache, an undo gives `FROM-CACHE`, the logs are gone, and the
next edit reads 100%. The wrong list is correct after an edit of a class and after a delete: only a new file shows it.

**Removed.** `getSealedSubclasses`: no run and no source read now.

**One failure.** A full `:ksp:solutionTest` failed one time, with a load above 40 and another writer in the module. The name of the
test was not kept. The same command alone, later: 55 of 55 pass.

**Not tested.** Linux. Gradle with the javac processor of the demo. The page was not built. The minutes are an estimate.

**Video (section 2): no spoken line is wrong.**
