## dop-01 Records: transparent carriers for data

**Changed.** Six parts in place of four. Part 1 has the same subject at index 0, so the video stays there. The old
part 2 is now two parts: the compact constructor (part 2) and deserialization (part 3). The old part 3 is also two
parts: the list in the record (part 4), and the methods that read the fields (part 5). Part 6 is the old part 4. The
opening, the closing and the box "Can a component have any name?" are gone; the names are in "Go deeper". New: "Before
you start" (fp-08, pat-03), the analogy, "In your work", the mistake, and a figure for each part. The worked example is
now a demo that runs, and the comparison is cut from a demo.

**Figures** (the seven questions of "Choose the figure").

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The old class forgets the shelf in three places, and the record in none | Compare | Question 3: one class in two versions. Each place has two slots, and the old class has three empty ones |
| 2 | The fields get their values last, so your code can still change them | Flow | Question 5: one value goes through stages |
| 3 | When bytes come back, a record runs its constructor, and a class does not | Compare | Question 3: the same bytes take two ways, past the constructor or into it |
| 4 | The crate stays in bucket 15, and the set looks in bucket 5 | Compare | Question 3: before and after. The two numbers are names of buckets, not sizes |
| 5 | A mask in the accessor is not on the way to the log | Compare | Question 3: one field with two ways out, and the mask moves from one way to the other |
| 6 | The renewal is a second record, and the two records share one list | Compare | Question 3: the loan before and after |

No part has question 6 as its first "yes", so the lesson has no isometric scene.

**Lab code** (all in `labs/modernjava/src/demo/.../l01/demo/`; no file in `main`, `solution` or `test` changed).

- New, with Kotlin twins: `TamperedStream` (from `CompactConstructorDemo`, with an ordinary Java class added),
  `FieldsNotAccessors` (from `ShallowDemo`, with the mask in `toString` and the array added), `MembershipDemo`.
- Changed: `CompactConstructorDemo` and `ShallowDemo` are shorter, and `ShallowDemo` prints the bucket numbers.
  `WitherDemo` prints `first` and `renewed` with the same list.
- `:modernjava:solutionTest` for `l01`: 8 of 8 pass. The stubs fail 8 of 8, as lab step 1 says.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; each Gradle command of the
text one time as written; the edits of the boxes, the drill and the quiz lines in a copy of the lab).

- All demo lines of the text. The bucket numbers 15 and 5 are the same in Java and Kotlin.
- Messages of `javac`: `field declaration must be static`, `cannot assign a value to final variable shelf`, the eight
  names of components, the private compact constructor, the two errors of JDK 21.0.13 for `FlexibleConstructor.java`.
- `kotlinc`: `'val' cannot be reassigned.`, the warning about `copy()` of a private constructor.
- `javap` on the record: one `invokedynamic` each for `equals`, `hashCode` and `toString`, with `section;shelf`.
- The syntax `w with { ... }` gives a syntax error in `javac` 25.
- Lab step 5: with the mask in `digits()`, two of the eight tests fail.

**From a source, and not from a run** (read on 15 December 2026).

- A copy from the accessors must be equal, and deserialization calls the canonical constructor: Javadoc of `Record`.
- Records since JDK 16: `Source.java` of JDK 25. `@JvmRecord` is not binary compatible: Kotlin documentation.
- JEP 468 is "on hold", and carrier classes: design note of Brian Goetz, January 2026. "O(2^n) withers": his draft of
  August 2020. `openjdk.org` refused the read of the JEP pages, so the JEP pages are not sources of this lesson.
- The rule for final fields in the quiz: the lesson jmm-04.

**Removed.**

- `synchronized` on a record: the demo still prints it, and the subject is in dop-04.
- The status "Candidate" of JEP 468: the page was not readable. The text has "on hold" from the note.
- "A record can implement interfaces, but it can't extend a class": a short fact with no use here.
- Destructuring with record patterns: it is in dop-03.

**Not tested.** JSON libraries. "In your work" is advice. The page was not built: the figures were checked with
`figshot.cjs` (0 problems, light and dark). The minutes (70) are an estimate.

**Video (`videos/captions/Dop01Records.vtt`): spoken lines that are now wrong.** None. The last lines about a record
`Masked` are the guess of the lesson. The video says "in small letters" and "stamping", which the text does not have.
