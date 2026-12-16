## ksp-05 Errors, validation and helpful messages

**Changed.** Five parts in format 2, in place of four. The old part 3 is now part 3 (all problems in one build) and part 4 (an error or a
warning). The opening, the closing and the bold rules are gone. The video stays at section index 1. The minutes: 65.

**Figures.** No isometric scene: in no part is question 6 the first "yes".

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | none | | the output of the build tells it |
| 2 | One message with no place, and one with the file, the line and the correction | compare | two messages for one mistake (question 3) |
| 3 | `return` reports one class, and `continue` reports all | compare | one loop in two versions (question 3) |
| 4 | none | | levels with the same properties: a table |
| 5 | A class with an unknown type goes back to KSP, and the others go on | flow with a branch | stages and a decision (question 5) |

**Lab code.** No stub, solution, test or app file changed. New demos in `labs/ksp/src/demo/.../l05/demo/`: `EndingsDemo.kt`,
`EndingsDemoJava`, `ErrorLadderDemoJava`, `SetAsideDemoJava`. Solutions: 5 of 5 pass. Stubs: 5 of 5 fail.

**Measured** (Apple M2 Max with 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, KotlinPoet 2.4.0, kctfork 0.14.0, Gradle 9.8.2).

- The crash in the real build: `e: [ksp] java.lang.NullPointerException`. With `--stacktrace`: 229 lines, the cause at line 178,
  `BuilderProcessor.kt:88`, and `Wardrobe` in no line.
- After `logger.error`, all processors finish the round and get `onError()`. After an exception, the second processor does not run, and
  no processor gets `onError()` or `finish()`.
- `logger.exception` prints `e: [ksp]`, and the real build is successful. In memory, kctfork gives `COMPILATION_ERROR` for it.
- Wardrobe and Crate in the real build: 2 errors with the full path, and 6 errors that follow from them.
- Warnings do not show with `-q`. `allWarningsAsErrors = true` fails the build. A run with no change prints no warnings.
- A class that waits until the end: the KSP task passes, and the compiler reports `Unresolved reference 'Sticker'.`
- An abstract class: `FurnitureBuilder.kt:14:35 Cannot create an instance of an abstract class.`
- A message of javac on an annotation gives the line of the annotation.

**From a source, and not from a run.** KSP promises an error for a symbol that waits until the end, and `onError()` after an exception
(KSP documentation). The lesson says that the runs gave a different result. The place of a message in javac can be missing or approximate
(Javadoc of `Messager`).

**Facts that changed.** None of the old facts was wrong. New: `logger.exception` gives different results in memory and in the real build.

**Removed.** "Faster than Java's processors": it was not measured.

**Not tested.** The link of a message in an IDE. Linux. The page was not built. The minutes are an estimate.

**Video (section 1): no spoken line is wrong.** The order of the messages on the screen is different: Crate, Wardrobe 6, Wardrobe 9.
