## cls-06 Generating and transforming classes with the ClassFile API

**Changed.** Seven parts in place of four. The old part 1 is now the first ten bytes (part 1, with the video) and the
constant pool (part 2). The old part 2 is part 3. The old part 3 is now the builders (part 4) and `verify` (part 5). The old
part 4 is now the transform (part 6) and the choice of the library (part 7). The opening, the closing, the aside and the bold
rules are gone. New: "Before you start" (cls-02, cls-03, cls-05), one figure for each part, "In your work", the mistake. The
lab has five steps, and a new end: remove the extra step for `Long`, and read the message. The minutes: 75.

**Figures.** No isometric scene: in no part is question 6 the first "yes".

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | Bytes 7 and 8 give the Java version: 69 minus 44 is 25 | anatomy | one array and its fields (question 2) |
| 2 | A `Long` has nine bytes and takes two numbers | anatomy | four entries and their bytes (question 2) |
| 3 | A model is a list of elements, and an element can be a model | anatomy, a tree | one class and its parts (question 2) |
| 4 | `build` gives you bytes, and not a class | flow, 5 stages | one thing goes through stages (question 5) |
| 5 | The two versions have correct types, and only one is correct | compare, two panels | the same method with and without `ldiv` (question 3) |
| 6 | For each element: keep it, replace it, or write nothing | compare, two columns | the class before and after (question 3) |
| 7 | On JDK 25, the JDK writes its own classes with the ClassFile API | compare, two panels | the same demo on two JDKs (question 3) |

**Lab code.** No stub, solution or test changed. New in `labs/bytecode/src/demo/.../l06/`, each in Java and Kotlin:
`FadeStep`, `JdkWriterDemo`, `JarVersionsDemo`. New in `labs/bytecode/preview/`: `ClassFileLimits` (`.java` and `.kt`).
`ClassFileForge` (both) now also prints the major version and the error of the JVM for `Broken`. The comments of the Kotlin
files have one command, and the jar goes to `bytecode/build`. The programs in `preview` do not run with Gradle: the labs
compile with `release 21`, which does not have the package. `java File.java` and `kotlinc` run them.
Solutions: 7 of 7 pass. Stubs: 7 of 7 fail, as lab step 1 says.

**Measured** (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5 and 21.0.13, kotlinc 2.4.21; each command one time, as written).

- `ClassFileHeader` and its twin, also with JDK 21; with JDK 17, the `UnsupportedClassVersionError` of the worked example.
- `xxd` and `javap -v` of `FadeStep`. The solution without the extra step for `Long`: `unknown constant pool tag 0 at index
  56` for `FadeStep`. For `ClassFileHeader`, which has no `Long`, it gave the correct names.
- `ClassFileTour`, `ClassFileForge`, `ClassFileLimits`, each with its Kotlin twin. `ClassFileTour` on JDK 21: the error.
- `ClassFileForge` with `60_000L`, with no `ldiv`, and with no `andThen`. `withVersion(65, 0)` gives 65.
- `JdkWriterDemo` with `-Xlog:class+load`: 20 and 0 on JDK 21, 0 and 138 on JDK 25. `FadeStep`: 109.
- `ldc(32L)` in Kotlin: `Argument type mismatch`. `JarVersionsDemo` and its twin.

**From a source, and not from a run.** JDK 23 for the proxies and JDK 24 for the lambdas: the imports of `ProxyGenerator` and
`InnerClassLambdaMetafactory` at the tags jdk-22-ga to jdk-25-ga, read now. Final in JDK 24 (JEP 484). The table for the
verifier, and threads (the documentation of the package). The statement on newer Java versions (Byte Buddy README). "A poor
choice" (JVM specification).

**Facts that changed.** A transform that changes nothing does not give the same file: the size is the same, and two attributes
change places. For the class `Broken`, the error comes from `defineClass` of `MethodHandles.Lookup`, and not later. The counts
of `ClassFileTour` are new, because cls-02 changed `StackDemo`. The change to minutes is now in part 4.

**Removed.** The preview history in JDK 22 and 23: JDK 25 does not need it. The numbers of the jars of Byte Buddy for Java 5
and 8: a detail. "ASM is gone from the JDK source": replaced by the count of 0 loaded classes.

**Not tested.** Linux. A jump in a generated method. Models with more than one thread. "In your work" is advice, and no build
tool ran with an old ASM. The drill has no demo of its own. The minutes (75) are an estimate. The page was not built.

**Video (`videos/captions/Cls06Classfile.vtt`, section 0): no spoken line is wrong.** "Entry 7 is a Long, a thousand. The next
line is entry 9" is true for `StackDemo` and for `FadeStep`. The video stays at part 1.
