## jmm-05 Lazy init done right: double-checked locking and holders

**Changed.** Six parts in place of four. The video stays at section index 0, with the same subject (a
double check with no `volatile` gives out a table that is not `null` and not complete). That part keeps
its simulator as its figure, with new text. New parts: "A lock in each call is correct, and it is slow
only under load" (index 2, the cost of a `synchronized` getter, measured) and "A failed build breaks a
holder class for good" (index 4, in the old lesson one paragraph of the holder part). The old lesson had
no run of its own for the broken double check: it used only the recorded results of jcstress, and it
said that the fault shows on ARM. The lesson now has a demo that shows half-built tables on the test
Mac, and it says where they show (C1 code) and where not. The opening, the closing and the aside are
gone. The text says "link" for a happens-before pair. The sentence "true since Java 5 (JSR-133)" and
the reference to *Effective Java* item 83 are gone: no source was read for them in this redo. New:
"Before you start", five kit figures (a three-row cause and result figure, bars from runs, a sequence,
two grids), a measured guess, a measured step in the worked example, measured numbers in the compare
note. The lab has five steps in place of six.

**Lab code.** New demos, Java and Kotlin, in `labs/jmm/src/demo/{java,kotlin}/workbench/jmm/l05/`:

- `BrokenDclDemo`: two threads ask 2,097,152 double-checked lazies for a table, each lazy at the same
  time, and count the tables with a field at its default value. One lazy has a plain field, one has a
  `volatile` field. Five rounds, about 2 s.
- `LockCostDemo`: 8 threads (or `-Pargs=1` for one thread) make 10,000,000 calls each of three getters:
  a `synchronized` method, a `volatile` double check, a holder class.
- `FailedBuildDemo`: a build that fails at call 1 and passes at call 2, through a double check and
  through a holder class. The Kotlin twin uses `by lazy` and an `object`.

No other lab file changed (`DclDemo`, `HolderIdiomDemo`, `LazyModesDemo`, the stubs, the test and the
solution are as they were).

**Measured** (the test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5).

- `BrokenDclDemo`, default (Gradle), 3 launches of 5 rounds: 0 half-built tables with the plain field in
  each of 15 rounds. `BrokenDclDemoKt`, 3 launches: 0 in 15 rounds. `volatile` field: 0 in each round of
  each launch below.
- `java -XX:TieredStopAtLevel=1 BrokenDclDemo.java` (C1 only), 3 launches: 402, 77, 236, 95, 194; then
  453, 221, 290, 208, 456; then 492, 103, 362, 177, 126. Tables seen: `rows=0 firstIssuer=Northwind
  Bank` and `rows=3 firstIssuer=null`. The Kotlin twin with the same flag (run from the class folder), 3
  launches: 228 to 785 in a round, and one table `rows=0 firstIssuer=null`.
- `java -XX:-TieredCompilation BrokenDclDemo.java` (C2 only), 3 launches: 0 in 15 rounds. `-Xint`, 1
  launch: 0 in 5 rounds. **The same pattern as in jmm-04: on this ARM Mac, the fault shows in C1 code
  only.** With the default setting, jmm-04 found a small number of half-built objects (0 to 3 in a
  round); this demo found none in 30 rounds.
- `DclDemo`, 3 launches of 3 rounds, and `DclDemoKt`, 1 launch: `table loaded 1 time(s), threads saw 1
  distinct table(s)`. Scratch copies, 3 launches each: with the second check deleted, 8 loads and 8
  tables in each round; with `volatile` deleted, 1 load and 1 table in each round; with no lock, 8 loads
  and 8 tables.
- `LockCostDemo`, 3 launches of 3 runs, 8 threads: `synchronized` method 1,957 to 3,349 ms, `volatile`
  double check 24 to 33 ms, holder class 27 to 46 ms. With `-Pargs=1`, 9 runs: 66 to 71 ms, 16 to 28 ms,
  25 to 26 ms. Kotlin twin, 9 runs with 8 threads: 1,729 to 2,639 ms, 26 to 34 ms, 26 to 40 ms; 3 runs
  with 1 thread: 56 to 70 ms. The times of the two fast getters are near the limit of this kind of
  loop; the lesson says so.
- `HolderIdiomDemo` and `HolderIdiomDemoKt`, 1 run each: `EagerBins built` after step 1, `LazyBins
  built` after step 3, `EnumBins.INSTANCE built` (Kotlin: `BinTable built`) after step 5. `javap -p` of
  the Kotlin object: `public static final ... INSTANCE` and a static initializer.
- `FailedBuildDemo`, 2 runs: double check `IllegalStateException: the printer is off`, then `got a
  printer`; holder class `ExceptionInInitializerError`, then `NoClassDefFoundError: Could not initialize
  class workbench.jmm.l05.FailedBuildDemo$HolderTill$Holder`. `FailedBuildDemoKt`, 1 run: the same for
  `by lazy` and an `object`. Scratch: on JDK 25 the `NoClassDefFoundError` has a cause,
  `ExceptionInInitializerError: Exception java.lang.IllegalStateException: the printer is off [in
  thread "main"]`.
- `LazyModesDemoKt`, 3 launches: `SYNCHRONIZED` 1 run and 1 value; `PUBLICATION` 8 runs and 1 value;
  `NONE` 8 runs and 6, 8, 7 values. `LazyModesDemoJava`, 3 launches: the same, `NONE` 8, 8, 6 values.
  Scratch copies with `sleep(0)`, 5 launches each: Kotlin `PUBLICATION` 2 or 3 runs, `NONE` 2 runs and 2
  values; Java `PUBLICATION` 5 to 8 runs, `NONE` 1 or 2 runs.
- `javap -p` of a class with `val printer by lazy`: `private final kotlin.Lazy printer$delegate`.
  `javap -p` of `kotlin.SynchronizedLazyImpl` (stdlib 2.4.21): `private volatile java.lang.Object
  _value`.
- Compare block, scratch test (8 threads, one key, a connect of 50 ms, 3 runs): `getOrPut` ran connect 8
  times and each thread got one client; `computeIfAbsent` 1 time; `computeIfAbsent` with a `lazy` in the
  map 1 time.
- Worked example, scratch test (200 threads, a download of 300 ms, 3 runs): the plain check made 200
  downloads (310 to 312 ms); the `volatile` double check made 1 download (307 to 310 ms). With one
  failed download: call 1 threw `IllegalStateException`, call 2 returned the rules, 2 downloads.
- Lab: the stubs fail 6 tests of 6 (three with `UnsupportedOperationException: TODO`, one with no
  `volatile` field, `tables built expected: 1 but was: 8`, `connections opened for issuer-9 expected: 1
  but was: 6`). `:jmm:solutionTest --tests 'workbench.jmm.l05.*'` passes 6 of 6, in two runs.

**From a source, read in this redo.**

- jcstress `Singleton_07_BrokenNonVolatileDCL` (the comment in the file): on AArch64, 1,124,329 +
  665,052 = 1,789,381 results with `null-data` of 2,328,486,344; with a `final` data field, no such
  result on x86_64 and AArch64. These are the numbers of the old lesson; they agree with the file.
- JLS 12.4.1 (when a class is initialized) and 12.4.2 (the initialization lock, the erroneous state,
  `NoClassDefFoundError`). JLS 8.9 (three mechanisms that keep an enum to its constants).
- Kotlin `LazyJVM.kt` and `Lazy.kt` (master): `SynchronizedLazyImpl` is a double check on a `@Volatile`
  field with a marker object; the documentation of the three modes; "it will attempt to reinitialize
  the value at next access".
- Kotlin documentation of `ConcurrentMap.getOrPut` and the Javadoc of
  `ConcurrentHashMap.computeIfAbsent` (Java SE 25).
- JEP 502 (JDK 25), JEP 526 (JDK 26) and JEP 531 (JDK 27, third preview): status and summary only.

**Not tested.** No machine code was read, so "C1 code shows the fault" is a result of flags and not of
a disassembly. No x86 computer. jcstress was not run. The preview API for lazy constants was not run.
The code pairs of the text, the compare block, the worked example and the drill were not compiled as
they stand (the demos, and scratch classes of the same shape, ran). No framework. The theoretical case
of two plain reads of the field in the broken getter (`return table` can read `null`) is not in the
lesson and was not seen.

**Video lines** (`videos/captions/Jmm05Dcl.vtt`). No line gives a number that the runs or the source
contradict: "about 2.3 billion times" and "about 1.8 million times" agree with the jcstress file, and
"eight loads, eight different tables" and "remove volatile ... nothing" agree with the runs. Lines that
now differ from the lesson:

- "On an Intel laptop, the missing edge almost never shows. Only a stress tester, ideally on ARM, can
  catch it." and "Intel and AMD machines rarely show the swap": on the ARM test Mac, the default setting
  gave 0 half-built tables in 30 rounds, and the fault showed only with the C1 compiler. No x86 run
  exists for this redo.
- "many objects have only final fields" as the reason that the broken version seems to work: the lesson
  gives the measured reason (the demo that counts tables cannot see the fault, and C2 code did not show
  it).
- The word "edge" ("The fast path needs an edge"): the lesson says "link".
- "like the envelope that arrived before its pages" and "like the museum's OPEN sign" refer to other
  videos.

### Figures, second pass

- Part 5 (index 4), round 2. Was: cards with words in rows and columns. Now: compare (question 3). Reason: call 2 gets to a second build, or stops at the class; a grid of words is not a figure.
- Part 6 (index 5), round 2. Was: cards with words in rows and columns. Now: chart with squares to count (question 1). Reason: the runs and the values are numbers on one scale of 8; a grid of words is not a figure.
