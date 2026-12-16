## ksp-04 Generating code with KotlinPoet

**Changed.** Five parts in format 2, in place of four. The placeholders have a part of their own (3). The opening, the closing and the bold rules
are gone. The video stays at section index 1. The minutes: 60.

**Figures.** No isometric scene: in no part is question 6 the first "yes".

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | none | | five classes with the same properties: a table |
| 2 | Each spec becomes one part of the printed file | anatomy | the parts of one thing (question 2) |
| 3 | none | | four placeholders with the same properties: a table |
| 4 | A symbol becomes a name, then a spec, then a file | flow | one thing goes through stages (question 5) |
| 5 | none | | one message of the compiler tells it |

**Lab code.** No stub, solution, test or app file changed. New demos in `labs/ksp/src/demo/.../l04/demo/`: `PlaceholderDemo.kt`,
`PlaceholderDemoJava`, `TemplateBuilderDemoJava`, `PoetBuilderDemoJava`. Solutions: 5 of 5 pass. Stubs: 5 of 5 fail.

**Measured** (Apple M2 Max with 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, KSP 2.3.14, KotlinPoet 2.4.0, kctfork 0.14.0, Gradle 9.8.2).

- The text template: 2 of 5 classes compile, each with a warning. KotlinPoet: 5 of 5 compile.
- The Java template fails for `int` and for a nested class.
- The outputs of the placeholders. A property with the name `fun` gets backticks.
- The real build writes 7 builders, and the two MoveDay programs print the same 6 lines.
- The template has 23 lines, and the functions with KotlinPoet about 48.

**From a source, and not from a run.** `TypeParameterResolver` (KotlinPoet, page on KSP). Square deprecated JavaPoet on 2020-10-10, and
Palantir continues it in a fork (the two READMEs).

**Facts that changed.**

- The old count was "one of five clean". The lesson now says 2 of 5 compile, each with a warning.
- "Faster than Java's processors" is gone: it was not measured.

**Removed.** The JavaPoet code (the library is not in the lab, so no run is possible). The Java twins now build the text with the JDK only.

**Not tested.** JavaPoet. A generic class with `TypeParameterResolver`. Linux. The page was not built. The minutes are an estimate.

**Video (section 1): no spoken line is wrong.** JavaPoet as the "older sibling" is from a source only, and the `MethodSpec` example on the
screen is not in the page any more.
