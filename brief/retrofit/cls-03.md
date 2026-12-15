## cls-03 invokedynamic: how lambdas and string concatenation compile

**Changed.** Six parts in place of four. The old part 2 (a lambda) is now the two things in the class file (part 2) and the
captured value (part 3). The old part 3 is now the recipe of a text (part 4) and records with type switches (part 5). The
link at the first run (part 1, with the video) keeps its place, and the calls by hand are part 6. `MutableCallSite` moved
to "Go deeper". The opening, the closing and the bold rules are gone. New: "Before you start" (cls-02, fp-02, gen-08), one
figure for the parts 1 to 5, the analogy, "In your work", the mistake. The lab has five steps. The minutes went from 35 to 75.

**Figures.** No isometric scene: in no part is question 6 the first "yes". In part 1, three parties talk in turns
(question 4 comes first).

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | At the second run, the JVM asks nobody: the line has its link | sequence, 3 parties | the code, the JVM and the factory talk in turns (question 4) |
| 2 | The class file has the body and the instruction, and the JDK makes the class | anatomy | one lambda and its parts (question 2) |
| 3 | A captured value gives each run of the line its own object | compare, two panels | the same three runs, with and without a captured value (question 3) |
| 4 | The recipe has a slot for each value and the fixed text between them | anatomy | one recipe and its parts (question 2) |
| 5 | A record gives the full object to the JDK, and a data class reads its own fields | compare, two panels | the same method from two compilers (question 3) |
| 6 | no figure | table in the text | six arguments with a value, a meaning and an origin are facts in rows (question 7). Six cards with no relation are a grid of words. Who calls whom is already in figure 1, and the hidden class is in figure 2, so a drawing of it repeats them. |

**Lab code** (`labs/bytecode/src/demo/.../l03/`; no stub, solution or test changed). New, each in Java and Kotlin:
`FirstUseDemo`, `CaptureCostDemo`, `CueRunnerDemo`, `SwitchDemo`.
Solutions: 6 of 6 pass. Stubs: 6 of 6 fail, as lab step 1 says.

**Measured** (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, kotlinc 2.4.21; each command of the text one time).

- `FirstUseDemo`, three times: the first `delay` 773, 934 and 888 microseconds, the second 1.2, 1.3 and 0.9, the third 0.4
  to 0.5. Two classes for two lines. Kotlin, four times: the first 1,469 to 1,686. With six runs: also two `load` lines.
- `CaptureCostDemo`, four times: 0, 16 and 0 bytes. Kotlin, two times: 0 and 16. With `five` as a local variable: 16 and 16.
- `IndyTour` and its twin: the names of the classes, hidden or not, the same object or not, `ClassNotFoundException`.
- The instructions and the bootstrap tables of `IndyTour`, `IndyTour$Cue`, `KCue`, `CueRunnerDemo`, `SwitchDemo` and the
  twins, with `javap`. `javac --release 8`: the `StringBuilder` chain. `kotlinc` with no target: measured for cls-02.
- `ByHandDemo`, and with one slot in the recipe: `StringConcatException ... recipe wants 1 arguments, but signature
  provides 2`. With three slots, JDK 25.0.5 prints "wants 2": the number in the message is not exact, so the box removes a slot.
- A last type with the captured value in it: `LambdaConversionException: Incorrect number of parameters` (hint 2).

**From a source, and not from a run.** The bootstrap method can run in several threads, and one answer stays (package
`java.lang.invoke`, read now). The identity of a lambda is not predictable (`LambdaMetafactory`). The aim of the recipe,
and JDK 9 (JEP 280). Lambdas with `invokedynamic` by default in Kotlin 2.0 ("What's new").

**Facts that changed.** The old lab hint had the message `Type mismatch`; JDK 25.0.5 gives `Incorrect number of
parameters`. The body of `delay` is `lambda$delay$0`, and not `lambda$delay$1`. "Runs once for each call site" has the
exception for several threads.

**Removed.** `InnerClassLambdaMetafactory` with ASM in JDK 23 and the ClassFile API in JDK 24: a subject of cls-06. "As
fast as a lambda" for a call by hand against `Method.invoke`: no run. The history of Java 7 and 8 for this instruction: the
video says it. The JIT compiler that compiles through a `ConstantCallSite`: no run. The Kotlin rules for serializable
lambdas and `toString`: not a subject of the title.

**Not tested.** Linux. Other JDK versions. The claim that the JVM gives arguments 1 to 3 is from the documentation. "In
your work" is advice. The minutes (75) are an estimate. The page was not built.

**Video (`videos/captions/Cls03Indy.vtt`, section 0): no spoken line is wrong.** Two lines are not in the text and were not
measured: the JIT compiler "can compile straight through it", and Java 7 with Java 8. "How many times? Once" is true for
one thread. The video stays at part 1.
