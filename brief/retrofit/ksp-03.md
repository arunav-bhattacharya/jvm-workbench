## ksp-03 Reading declarations, types and annotations

**Changed.** Five parts in format 2, in place of four. The old part 4 is now part 4 (a Java class) and part 5 (the visitor). The opening, the
closing and the bold rules are gone. The video stays at section index 1. The minutes: 60.

**Figures.** No isometric scene: in no part is question 6 the first "yes".

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | One file becomes a tree of declarations, with no code from the bodies | anatomy | the parts of one thing (question 2) |
| 2 | One type has a name, type arguments and a mark for null | anatomy | the parts of one thing (question 2) |
| 3 | The source has some values, and KSP gives all of them | compare | what you wrote against what you get (question 3) |
| 4 | none | | Kotlin and Java with the same properties: a table |
| 5 | `accept` calls the function for the kind of the node | sequence | calls in time (question 4) |

**Lab code.** No stub, solution, test or app file changed. New demos in `labs/ksp/src/demo/.../l03/demo/`: `FactsDemo.kt`,
`FactsDemoJava`, `TreeDemoJava`, `ShapeDemoJava`, `LabelDemoJava`. Solutions: 5 of 5 pass. Stubs: 4 of 5 fail; the check for an
object passes also on the stub.

**Measured** (Apple M2 Max with 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, KotlinPoet 2.4.0, kctfork 0.14.0, Gradle 9.8.2).

- The outputs of the four demos and their Java twins, and each change that a box asks for.
- A Java `Integer` gives `Int!`.
- A visitor that has only `visitPropertyDeclaration` prints nothing when it starts at the file.
- `KSVisitorVoid()` compiles with a deprecation warning.
- The annotation read as an object gives `@Room`, but its class value `packWith` throws `KSTypeNotPresentException`: the class is not
  compiled yet. javac throws `MirroredTypeException`.

**From a source, and not from a run.** `resolve()` is "one of the most expensive operations in the KSP API" (KSP documentation). The page on
the Java annotation API compared to KSP.

**Facts that changed.** None of the old facts was wrong. "Faster than Java's processors" is gone: it was not measured.

**Removed.** The remark on `Function1<Int, Unit>` for a function type. The rule to compare the short name of an annotation first, as a paragraph:
the given function of the lab still does it.

**Not tested.** The cost of `resolve()`. Linux. The page was not built. The minutes are an estimate.

**Video (section 1): no spoken line is wrong.**
