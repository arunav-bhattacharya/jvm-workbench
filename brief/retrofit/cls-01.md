## cls-01 Class loading: loaders, delegation, linking and initialization

**Changed.** Six parts in place of four. The old part 3 had three concepts, so it is now three parts: the order of the
static lines (part 3), a failure that stays (part 4) and two static initializers that wait for each other (part 5). The
loaders (part 1), the three steps (part 2, with the video) and two loaders for one file (part 6) keep their order. The
opening, the closing and the aside are gone. New: "Before you start" (jmm-05, conc-06), one figure for each part, the
analogy, "In your work", the mistake. The lab has five steps. The minutes went from 35 to 75.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The app loader looks in your class path only after its two parents say no | sequence | four parties ask and answer, and the order is the point (question 4) |
| 2 | Only the read of `CAP` goes all the way to your start-up code | flow | one class goes through three stages, and each use stops at a different one (question 5) |
| 3 | The constructor reads the default one line before the default is set | compare, two panels | the same three lines in the wrong and the correct order (question 3) |
| 4 | The file comes back, and the JVM does not run the static initializer again | sequence | your code, the JVM and the static initializer talk in turns (question 4) |
| 5 | Each thread runs one class and waits for the class of the other thread | sequence | two threads and two classes, and the order decides (question 4) |
| 6 | One file, two loaders, two classes: an object of one does not pass as the other | system, isometric | one file between two loaders, an own copy in each, a way out with a gate (question 6 is the first "yes") |

Scene `loaders` (`brief/gen/iso/cls-01.js`): a drawing board (`board`), two stage managers (`person`), two tills
(`register`), a gate (`gate`). The shortest link on the phone shows about 46 units of line outside its mark. No missing
object.

**Lab code** (`labs/bytecode/src/demo/.../l01/`; no stub, solution or test changed). New, each with a Kotlin twin:
`StrayClassDemo`, `StepsLogDemo`, `LazyStepsDemo`, `CallSheetDemo`, `ScriptFileDemo`, `PluginLeakDemo`,
`InterfaceInitDemo`. `LoaderTour` (two languages) also asks each loader directly. `InitDeadlockDemo` (two languages) has
the option `-Pargs=one`. `InitPuzzle.java`: step 8 is a lambda and not a method reference, so the log shows the linking
of `Lazy` in step 8 and not before it. Its output did not change.
Solutions: 10 of 10 pass. Stubs: 8 of 10 fail, as lab step 1 says.

**Measured** (Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; with the Gradle commands, and the
Kotlin twins with the same results).

- `LoaderTour`: 937 loaded classes, and 994 for the twin. `StrayClassDemo`: the false `String` stays closed.
- `InitPuzzle` and `StepsLogDemo`: each line of part 2. A read of `MAX_CAST` does not load `Limits`.
- `LazyStepsDemo`: `VerifyError` at the first use, `NoClassDefFoundError` only in the branch with the missing class.
- `CallSheetDemo`: 0, and 60 after each of the two repairs. `ScriptFileDemo`: the third read fails with the file there.
- `ScriptFileDemo`, compiled for older versions: JDK 17.0.21 and 21.0.13 give the cause of the second error, JDK 11.0.33
  gives `null`.
- `InitDeadlockDemo`: three runs, and `jstack`. With one thread: 0 and 0. With `COUNT = 36` as a constant: 36 and 12.
- `TwoLoadersDemo`: 2, 0, 0. `PluginLeakDemo`: three runs. `InterfaceInitDemo`.

**From a source, and not from a run.** The shortcut of the built-in loaders with the module of a package
(`BuiltinClassLoader.java` of JDK 25). The list of the uses that initialize a class (JLS 12.4.1; the puzzle measures five
of them). Preparation and resolution as names of steps (JVMS chapter 5).

**Facts that changed.** "Since JDK 21 the error has a cause" was wrong: JDK 17.0.21 has it too. The number of loaded
classes (948 and 986 before). New: a read of a constant does not even load the class.

**Removed.** Hidden classes of lambdas in "Go deeper": this is a subject of cls-03. "560 and 645 classes for a Hello
World" and the CDS archive: subjects of the startup track. The hint at a lazy holder for a file: jmm-05 has it.

**Not tested.** Linux. Quarkus and other servers with more than one loader: "In your work" is advice, and the Quarkus guide
is only a link. The code of the worked example, steps 3 and 4, has no demo. The minutes (75) are an estimate. The page was
not built.

**Video (`videos/captions/Cls01Loading.vtt`, section 1): no spoken line is wrong.** The video stays at part 2.
