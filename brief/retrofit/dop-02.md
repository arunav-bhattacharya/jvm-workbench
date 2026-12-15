## dop-02 Sealed types: hierarchies the compiler can check

**Changed.** Five parts in place of four. Part 1 has the same subject at index 0, so the video stays there. The old part
about `final`, `sealed` and `non-sealed` is now two parts: the three words (part 2), and the sealed class that is not
abstract (part 3). The packages are part 4, and the switch with no `default` is part 5. The opening and the closing are
gone. New: "Before you start" (dop-01, pat-09), "In your work", the mistake, and a figure for each part. The worked
example is now a demo that runs, and the comparison is cut from a demo.

**Figures** (the seven questions of "Choose the figure").

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | A sealed interface refuses the class that is not in its list | Compare | Question 3: the same four classes below two interfaces, and one arrow stops |
| 2 | Each branch says what can come below it, and only one is open | Map | Question 7: how the types relate. No piece of text, no two versions, no order, no place |
| 3 | Without `abstract`, the parent itself is a third value | Compare | Question 3: the same values and the same two cases. One value has no case, or it does not exist |
| 4 | Two packages are too far apart, until one module holds them | Compare | Question 3: the same two files without and with `module-info.java`. Question 6 fits too, but question 3 comes first |
| 5 | With a `default`, the new subtype goes past you to the desk | Compare | Question 3: the way from the build to the desk, through you or past you |

No part has question 6 as its first "yes", so the lesson has no isometric scene.

**Lab code** (no file in `main`, `solution` or `test` changed).

- New, with Kotlin twins, in `labs/modernjava/src/demo/.../l02/demo/`: `ConcreteParent` (from `NonSealedDemo`, with the
  third value printed) and `MachineEvents` (the worked example).
- Changed: `NonSealedDemo` has only the open branch now, and prints `PartnerItem.isSealed(): false`.
- New folder `labs/modernjava/javac/stray-subtype/` (three Java files, the commands are at the top of `Donate.java`):
  the check of the JVM, for "Go deeper". Java only, because it is about class files.
- `:modernjava:solutionTest` for `l02`: 7 of 7 pass. The stubs fail 7 of 7. With `LibraryItem.java` finished and
  `Loans.java` not, 4 of 7 pass, as lab step 2 says. `BoardGame` gives two errors in `Loans.java`.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; each Gradle and `javac`
command of the text one time as written; the edits of the boxes, the drill and the quiz lines in a copy of the lab).

- All demo lines and all messages of `javac` and `kotlinc` in the text.
- `permits` left out: four names. `Donate` in Kotlin in the same package: compiles.
- `InRepair`: two errors in Java and two in Kotlin. `reminderDays` compiles and gives `0`.
- The JVM: `IncompatibleClassChangeError: Failed listed permitted subclass check`.
- A Kotlin sealed type from Java: closed for target 21, open for target 11.

**Facts that changed.** The old text gave the message `class B cannot implement sealed interface S` for the check of the
JVM. JDK 25 says `Failed listed permitted subclass check: class Donate is not a permitted subclass of Request`.

**From a source, and not from a run** (read on 15 December 2026).

- `missing patterns:` in the errors of JDK 27: the message file of `javac` at the tag `jdk-27-ga`.
- "By default, avoid `default`", "a permissible and compatible evolution", and the advice to write down why a type is
  sealed: guide of the OpenJDK team, August 2026.
- A sealed class of Kotlin is always abstract, and the rule for direct subclasses: Kotlin documentation.
- Sealed types since JDK 17: `Source.java` of JDK 25.

**Removed.**

- The JEP numbers, and the JEP page as a source: `openjdk.org` refused the read.
- The long text about an old program that meets a new subtype: it is a part of dop-03.

**Not tested.** "In your work" is advice. The page was not built: the figures were checked with `figshot.cjs`
(0 problems, light and dark). The minutes (65) are an estimate.

**Video (`videos/captions/Dop02Sealed.vtt`): spoken lines that are now wrong.** None.
