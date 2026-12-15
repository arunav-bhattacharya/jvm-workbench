## boot-03 GraalVM native image and the closed world

**Changed.** Six parts in place of four. The video stays at part 1 (section 0). The opening and the closing are gone. New: "Before you
start", the analogy, "In your work", the mistake. No GraalVM is on the test Mac and nothing was downloaded, so each fact about a real
native image comes from the documentation, and the text says so. The demos are models with a normal JVM.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | A class that only data names is in the binary only if you list it | compare, two panels | the same program in two versions (question 3) |
| 2 | The native image answers its first request after 581 ms, and the JVM after 4,417 | chart, bars | three or more numbers (question 1) |
| 3 | One entry names the class and each member that the code uses | anatomy | the parts of one thing (question 2) |
| 4 | The same two interfaces in another order make another class | compare, two panels | the same list in two orders (question 3) |
| 5 | Static code in the build gives each start the same value | compare, two panels | the same class, two moments of init (question 3) |
| 6 | none | no figure, code | an annotation and the entry that it makes |

No isometric scene: question 6 is not the first "yes" for a part.

**Lab code** (`labs/startup/src/demo/.../l03/`; no stub, solution or test changed).

- New, with Kotlin twins: `ClosedWorldDemo` (with the small program in `world/`, Kotlin `worldkt/`) and `AccessorNamesDemo`.
- `BuildTimeInitDemo` and its twin are new inside: one process writes the static objects to a file, and later starts read them.
- Solutions: 10 of 10 pass. Stubs: 8 of 10 fail, as the lab says.

**Measured** (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21). The output of the five demos, in both languages. The change
in the try of part 1 (`new YearReport()`) was made, run and taken back. No timing in this lesson is from the Mac.

**From a source, and not from a run.** GraalVM documentation: metadata and its keys, class initialization, the agent, memory of the
build, PGO. Quarkus: 4,417, 1,859 and 581 ms; 13,265, 12,389 and 5,411 requests per second; 304, 240 and 95 MiB (Quarkus 3.34.3, JDK 25.0.2, GraalVM CE, 4 CPUs); its annotations.

**Facts that changed.** Quarkus 4 is released, and it accepts only `reachability-metadata.json`. The old text named 3.40.1.1 as the latest release.

**Removed** (no run and no source read now). "More than 300 classes for Hello World" and "twofold". The message of `NativePRNG`. The
name Substrate VM. The epsilon collector. Image bundles. `serializable` for proxies. The compare with JEP 544.

**Not tested.** A real native image, the agent, Quarkus, Linux. The minutes (60) are an estimate. The page was not built.

**Video (`videos/captions/Boot03ClosedWorld.vtt`, section 0).** No line is wrong, and its numbers are the same. Line 9 calls a lesson by its number.
