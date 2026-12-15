## pat-03 Builder and Prototype

**Changed.** Six parts in place of four: named arguments (part 1), the builder (part 2), the DSL (part 3),
the copy that shares a list (part 4, with the video), a template that is safe (part 5), `copy()` and a private
constructor (part 6). Parts 4 to 6 were one long part. The opening, the closing and the aside are gone. New:
"Before you start" (pat-02, fp-03), one figure for each part, the analogy, "In your work", the mistake. Part 4
has an isometric scene (`brief/gen/iso/pat-03.js`, scene `board`): a board with the one list, and two order
forms. The picture of the sandwich counter is gone, because the lesson keeps one picture. The video stays at
section index 3. It also shows the safe copy and the private constructor, which are now in parts 5 and 6.

**Lab code** (all in `labs/patterns/src/demo/.../l03/`; no file in `main`, `solution` or `test` changed).

- New, with Kotlin twins: `LabelDemo` (seven arguments, names, a rule for two fields, `@JvmOverloads`),
  `SafeCopy` / `SafeCopyJava` (`clone()`, the list of the caller, an own copy).
- `RecordBuilderDemo.java`: one comment.
- `:patterns:solutionTest` for `l03`: 13 of 13 pass. The stubs fail 12 of 13, as lab step 1 says. With only the
  compact constructor (in a copy), 10 of 13 fail, as lab step 2 says.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with
`--offline`; no output depends on time). The changes of the boxes and the two answers of the drill ran in a
copy of the lab module.

- `LabelDemo`: `FRAGILE THIS-WAY-UP x2` for the wrong call. Java sees constructors with 2 to 7 parameters of the
  Kotlin class, and only the one with 7 when `@JvmOverloads` is not there.
- `DslScope`: with the marker, the compiler error of the box. Without it, `driver=oops`.
- `CopyTrap`: the three lines of the text. The warning at the call says "error in language version 2.5".
  `@ConsistentCopyVisibility` gives the error of the box, and a check in `init` stops the copy.
- `SafeCopy`: the same five lines in Java and in Kotlin. Without `List.copyOf`, the template gets `sneaky`.
- `javac`: a call of `clone()` on a `Cloneable` gives `cannot find symbol`. A private compact constructor in a
  public record gives `attempting to assign stronger access privileges; was public`.

**Facts that changed.**

- The old text said that a read-only `List` in Kotlin makes sharing harmless. It does not, if the caller keeps
  a `MutableList`. The new text says it, and `SafeCopy` shows it.

**From a source, and not from a run.** The status of JEP 468, "Candidate" (the JEP page). `Cloneable` has no
method `clone` (the Java API, and a compile error).

**Removed.** "Effective Java, item 2" and its hierarchical builder: no source was read, and gen-10 has the
recursive bound. Gradle and kotlinx.html as examples of a DSL: no run. `HttpClient.newBuilder()` and
`Thread.ofVirtual()` as examples of a builder: not necessary. The term "telescoping constructor".

**Not tested.** The page was not built: the figures were checked with `figshot.cjs` (0 problems, light and dark).
The minutes (70) are an estimate.

**Video (`videos/captions/Pat03Prototype.vtt`): spoken lines that are now wrong.**

- Line 51, "a read-only List in Kotlin" as "a list that can't change". It is read-only for the code that has
  the type `List`. A caller with a `MutableList` can still change it.
- Line 65, "Kotlin 2.4 only warns, at the line that calls copy". It also warns at the class.
- Lines 38 to 42 have a form with a list that is clipped to it. The lesson has a form and a board. The two
  pictures say the same thing, so this is not an error.

### Figures, third pass: tables in cards

- Part 1: table -> compare. Reason: the second `true` goes to one parameter or to the other one (question 3).
- Part 3: table -> compare. Reason: the line stops at the edge of the inner block, or it goes to the outer block (question 3).
- Part 5: table -> compare with three panels. Reason: two owners point to one list or to two (question 3).
- Part 6: table -> compare. Reason: `copy()` goes past the check, or through it (question 3).
