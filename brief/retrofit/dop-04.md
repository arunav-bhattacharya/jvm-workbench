## dop-04 Data-oriented programming, and Project Valhalla

**Changed.** Six parts in place of four. Part 1 has the same subject at index 0, so the video stays there. The old part
about Valhalla is now three parts: identity today (part 4), Project Valhalla (part 5), and the value class of Kotlin
(part 6). The opening and the closing are gone. New: "Before you start" (dop-01, dop-02, dop-03), the analogy, "In your
work", the mistake, and a figure for each part. The code of the edge and the worked example are now demos that run. The
warm-up counts shapes; the question about the JDK of the value records is in the quiz.

**Figures** (the seven questions of "Choose the figure").

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The class allows 48 shapes, and 3 of them make sense | Chart | Question 1: the reader compares 48 and 3 |
| 2 | A reply goes through one function, and only good ones come to the desk | Flow | Question 5: one reply goes through stages |
| 3 | With functions, a new rule is cheap, and a new type costs one edit in each function | Compare | Question 3: the same table of types and rules, cut into rows (classes) or columns (functions) |
| 4 | The array has three references, and they go to two equal records in two places | System, isometric | Question 6: the claim is about the place of the objects. Questions 1 to 5 are no: no sizes, no text with parts, one version, no turns, no stages |
| 5 | A flat array has the data in its slots, and not references to objects | Compare | Question 3: the same array in two versions |
| 6 | The same `Isbn` is a `String` in a parameter and an object in a list | Compare | Question 3: one value in two places, with no object or with one |

The scene is `brief/gen/iso/dop-04.js`, with the objects `board` (3 slips) and `parcel` with its flip. No object was
missing.

**Lab code** (no file in `main`, `solution` or `test` changed).

- New, with Kotlin twins, in `labs/modernjava/src/demo/.../l04/demo/`: `EdgeDemo` (part 2 and the comparison) and
  `VanReports` (the worked example).
- New: `labs/modernjava/preview/ValueRecord.java`, for the box of part 5. JDK 25 refuses it. **It was not run with
  JDK 28**, and the file and the text say so.
- `:modernjava:solutionTest` for `l04`: 10 of 10 pass. The stubs fail 10 of 10. With `HoldModel.kt` finished and
  `HoldReplies.kt` not, 3 of 10 pass, as lab step 2 says. `Transferring` gives one error, in `screenMessage`.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; each command of the text
one time as written; the edits of the boxes and the drill in a copy of the lab or in a scratch folder).

- All demo lines, and all messages of `javac` and `kotlinc` in the text.
- `Lost` in the list: two errors with two functions, three errors with three. A new method in an interface with three
  records: three errors (scratch folder).
- `value record` with JDK 25 and `--enable-preview`: an error at the word `value`. Without the word: `a == b: false`.
- `javap` on `IdentityDemoKt`: `describeIsbn-3aCjwxg(java.lang.String)`.

**From a source, and not from a run** (read on 15 December 2026).

- JEP 401 and JEP 539 are integrated and will be in JDK 28. Types that refuse `null` are a draft: page of Project Valhalla.
- No identity, flattening, scalarization, the limit of 64 bits, generic code: page "Value Objects" of the project.
- `VALUE_OBJECTS` is in `PreviewFeature.java` of the branch `jdk28`, and not at the tags `jdk-25-ga` and `jdk-27-ga`.
- 23 March 2027: `make/conf/version-numbers.conf` of the branch `jdk28`.
- The article of Brian Goetz, June 2022. The places where a value class is boxed: Kotlin documentation.

**Removed.**

- The date of the integration (31 July 2026), "28 classes of the JDK become value classes", and the
  `IdentityException` for an `Integer`: not checked again, and not necessary for the part.
- The plans for carrier classes and `with`: dop-01 has them in "Go deeper".
- "Kotlin's notes leave room for value classes of Valhalla": the documentation page does not say it.
- The quotes from the design note of 2019. The words product type and sum type are in "Go deeper".
- The quiz question about the value class: it is part 6 and a flashcard now.

**Not tested.** Value records on JDK 28, and any effect on memory or speed. "In your work" is advice. The page was not
built: the figures were checked with `figshot.cjs` (0 problems, light and dark). The minutes (70) are an estimate.

**Video (`videos/captions/Dop04Parse.vtt`): spoken lines that are now wrong.** None.
