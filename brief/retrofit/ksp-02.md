## ksp-02 Your first processor

**Changed.** Six parts in format 2, in place of four. New parts of their own: the rounds (4) and the module of the processor (6). The opening,
the closing and the bold rules are gone. The video stays at section index 2. The minutes: 65.

**Figures.** No isometric scene: in no part is question 6 the first "yes".

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | One line of text leads KSP to the provider, which makes the processor | flow | stages in an order (question 5) |
| 2 | The full name finds two classes, and the short name finds none | compare | one question asked in two ways (question 3) |
| 3 | The parts of the call that writes one card | anatomy | the parts of one thing (question 2) |
| 4 | KSP calls the processor again, because round 1 wrote files | sequence | parties that call each other in time (question 4) |
| 5 | none | | the message itself is the figure |
| 6 | With the processor in the app, two tasks wait for each other | compare | two arrangements (question 3) |

**Lab code.** No stub, solution, test or app file changed. New demos in `labs/ksp/src/demo/java/.../l02/demo/`: `RungsDemoJava`,
`CardDemoJava`, `TwiceDemoJava`. Solutions: 4 of 4 pass. Stubs: 4 of 4 fail.

**Measured** (Apple M2 Max with 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, KotlinPoet 2.4.0, kctfork 0.14.0, Gradle 9.8.2).

- Full name 2 classes, short name 0. In Java, the short name gives `null`.
- Two rounds in KSP, three in javac (the last with `processingOver()`).
- The same file two times: `FileAlreadyExistsException` in KSP, `FilerException` in javac. With `getNewFiles()` the run is OK.
- An empty services file: `No providers found in processor classpath.` A wrong name: `Provider ... not found`.
- `@Inventory` on an interface: one error with the full path and line 6, then 12 errors that follow from it. The good cards are still written.
- The processor in the module of the app: `Circular dependency between the following tasks:`.
- Without `apiFeatures`: three `i:` notes.

**From a source, and not from a run.** AutoService writes the services file for processors of javac (its README).

**Facts that changed.**

- "Faster than Java's processors" is gone: it was not measured.
- No other old fact was wrong.

**Removed.** The remark that `Hello::class.qualifiedName` lets the compiler find a wrong package is now short.

**Not tested.** A jar with no services file at all (only an empty one). Linux. The page was not built. The minutes are an estimate.

**Video (section 2): no spoken line is wrong.**
