## cls-02 Reading bytecode: javap, the operand stack and Kotlin's output

**Changed.** Six parts in place of four. The old part 3 is now the constant pool (part 3) and the descriptors (part 4). The
old part 4 is now the companion and the getters (part 5) and the default arguments (part 6). `javap` (part 1) and the
operand stack (part 2, with the video) keep their place. The opening, the closing and the bold rules are gone. New:
"Before you start" (cls-01, conc-03, gen-08), one figure for each part, the analogy, "In your work", the mistake. The lab
has five steps. The minutes went from 35 to 70.

**Figures.** No isometric scene: in no part is question 6 the first "yes". Code and rules about types stay flat.

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The two compilers differ in one place: how they load the number 1,000 | compare, two panels | the same method from two compilers (question 3). The text shows only the output of `javac`. |
| 2 | Two values of type `long` fill four slots of the pile | flow | one pile changes its state, in five steps (question 5) |
| 3 | Entry 15 leads to three texts: the class, the name and the types | anatomy | one entry and the parts that it points to (question 2) |
| 4 | The letter `J` alone is the second parameter, and no name is there | anatomy | one text and its parts (question 2) |
| 5 | The getter of a plain `val` is in the other class, where Java does not look | anatomy | one companion object, and the class that each of its members goes to (question 2) |
| 6 | The mask 2 says that only the second argument is missing | anatomy | one call with four values, and the bits of one of them (question 2) |

**Lab code** (`labs/bytecode/src/demo/.../l02/`; no stub, solution or test changed). `StackDemo` (Java and Kotlin) has a
new method `nextCue` at the end, so the pool numbers of the video (`#7`) are the same. New: `DefaultArgs.kt` with
`DefaultArgsJava.java`, and `ImportCast` (Java and Kotlin), which stops with an exception on purpose.
Solutions: 7 of 7 pass. Stubs: 6 of 7 fail, as lab step 1 says.

**Measured** (Apple M2 Max, macOS 27.0.1, OpenJDK 25.0.5, kotlinc 2.4.21; each command of the text one time).

- Each instruction, entry, descriptor and size of the text, with `javap -c`, `-v`, `-s` and `-p`.
- `count++` on a static field: four instructions from `javac`, and six from `kotlinc`.
- `seconds` with `+ 30`: the two new instructions of `javac`, the three of `kotlinc`, and 430 seconds.
- The class-file versions 65 (labs), 69 (`javac` 25 with no flag) and 52 (`kotlinc` with no flag).
- `DefaultArgsJava`: the four masks. `DefaultArgsKt`: the masks 3, 2 and 1 in the bytecode.
- `ImportCast`: the trace. The twin stops in the caller, with `getProperty(...) must not be null`.
- `ana.setLines(5)`: the compiler stops with `cannot find symbol`. Two methods with `List<String>` and `List<Integer>`:
  `name clash`. The code of the drill, from the two compilers.
- A method that puts a `String` on the pile and runs `ireturn`: loaded, then `VerifyError: Bad type on operand stack`.

**From a source, and not from a run.** "A poor choice" for the two numbers of a `Long` entry (JVMS 4.4.5). What reads
`kotlin.Metadata` (the page of the annotation). The errors that a wrong entry gives, part 3 (JVMS 5.4.3; the second one is
measured in cls-01).

**Facts that changed.** `count++` in Kotlin is not four instructions. The trace of the worked example comes from a demo
that the learner can run, with `Actor` and not `Performer`.

**Removed.** Inline functions and `reified` in "Go deeper": kt-01 and gen-08 have them. `StringBuilder` or
`invokedynamic` for a template: cls-03 has it. The entry for `invokedynamic`: cls-03. The option
`-Xstring-concat=inline`: no run.

**Not tested.** Linux. The repaired code of the worked example, step 4, has no demo. "In your work" is advice. The minutes
(70) are an estimate. The page was not built.

**Video (`videos/captions/Cls02Stack.vtt`, section 1): no spoken line is wrong.** "On a static field, it compiled to four
cards" is true for `javac`. "The last lesson" for the verifier is cls-01. The video stays at part 2.
