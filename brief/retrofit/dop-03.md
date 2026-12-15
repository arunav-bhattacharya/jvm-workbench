## dop-03 Pattern matching with switch and record patterns

**Changed.** Six parts in place of four. Parts 1 and 2 have the same subjects at the same index, so the video stays at
index 0. The old part 3 (guards, order and dominance) is now part 3 (the order) and part 4 (the case with no guard).
The old part 4 (null and the remainder) is now part 5 (null) and part 6 (the old program and the new subtype). The
opening and the closing are gone. New: "Before you start" (dop-02, dop-01), the analogy, "In your work", the mistake,
and a figure for each part. The worked example is now a demo that runs.

**Figures** (the seven questions of "Choose the figure").

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | Without the magazine line, the chain fails at the desk and the switch at the build | Compare | Question 3: the same three stations, and the path stops at a different one |
| 2 | One case opens the line and its two points, and gives four names | Anatomy | Question 2: one piece of text and its parts |
| 3 | The same book gets 42 days or 7 days, and only the order is different | Compare | Question 3: one book and the same cases in two orders. Question 1 is no: there are only two numbers |
| 4 | (no figure) | Table | Three places with the same two answers are rows with the same properties. The table is in the text, and the part has `no_figure` |
| 5 | `Point from` takes a `null`, and `Point(var a, var b)` does not | Compare | Question 3: the same line comes to two forms of one case, and the `null` goes in or stops |
| 6 | The new status has no case, so it goes to the hidden one | Compare | Question 3: the new list next to the old switch |

No part has question 6 as its first "yes", so the lesson has no isometric scene.

**Lab code.** New, with a Kotlin twin, in `labs/modernjava/src/demo/.../l03/demo/`: `ShelvingRules` (the worked
example, with the old answers next to the new ones). No other file changed. `:modernjava:solutionTest` for `l03`: 8 of 8
pass. The stubs fail 8 of 8. Lab step 4: with the two cases in the wrong order, only "rule order matters" fails.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; each command of the text
one time as written; the edits of the boxes, the drill and the quiz lines in a copy of the lab or in a scratch folder).

- All demo lines, and all messages of `javac` and `kotlinc` in the text.
- The dominated cases, the two cases for `Pair`, and a type test in a guard: `javac` 25 (the dominated ones also 21.0.13).
- `typeSwitch`, `MatchException` and `NoWhenBranchMatchedException` in the class files, with `javap`.
- The five commands of `javac/remainder`. The same experiment in Kotlin, in the scratch folder: the old `when` throws
  `kotlin.NoWhenBranchMatchedException`.
- `-Xname-based-destructuring=name-mismatch`: two warnings from `kotlinc` 2.4.21.
- `UnnamedPatterns.java` with JDK 25 and the error with 21.0.13. `PrimitivePatterns.java` with and without the option.

**From a source, and not from a run** (read on 15 December 2026).

- The option for names in destructuring is experimental: Kotlin documentation.
- `Objects.requireNonNull` before the switch is preferred: guide of the OpenJDK team, August 2026.
- `_` since JDK 22: `Source.java` of JDK 25 (read for dop-02). The text has the runs with 21 and 25.

**Removed.**

- `case _ when ...` and the bug number JDK-8385488: no source was readable. `javac` 25 accepts the case in a run.
- "Primitive patterns are a preview in each JDK from 23 to 27 and in the builds of 28": the text says only what JDK 25 did.
- The `missing patterns:` lines of JDK 27: they are in dop-02.
- The version numbers of Kotlin for guards (2.2) and for destructuring by name (2.3.20), and the JEP numbers.
- The generic `Result<T>` as text: it is still in the demo `RecordPatterns`.

**Not tested.** "In your work" is advice. The page was not built: the figures were checked with `figshot.cjs`
(0 problems, light and dark). The minutes (70) are an estimate.

**Video (`videos/captions/Dop03Exhaustive.vtt`): spoken lines that are now wrong.** None.
