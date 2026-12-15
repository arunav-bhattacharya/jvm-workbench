## gen-08 Type erasure and reified type parameters

**Changed.** Five parts in place of four: erasure and the cast (part 1), `inline` and `reified` (part 2,
with the video), the caller must know the class (part 3), `Class<T>` for Java callers (part 4), the
limits (part 5). The table of three rules of the old part 2 is now part 3. The opening and the closing
are gone. New: "Before you start", one figure for each part (one scene and four flat ones), the analogy,
the mistake, "In your work". Part 1 has an isometric scene from the picture of the lesson
(`brief/gen/iso/gen-08.js`, scene `clerk`): the clerk at a counter at the back, a box with a label, and
a box with no label. No object was missing. The compare block is now the check for one class
(`ReifiedDemo`), because the old one gave the solution of the lab. The worked example is now a demo that
runs (`LoadDemo`). The lab has five steps in place of six. The video stays at section index 1, with the
same subject.

**Lab code** (all in `labs/generics/src/demo/.../l08/demo/`; no file in `main`, `solution` or `test`
changed).

- New, each with a Java twin: `ForwardDemo` (part 3), `LoadDemo` (the worked example), `SignatureDemo`
  ("Go deeper").
- Changed, with the twins: `ErasureDemo` (three wrong lines), `ReifiedDemo` (`isOnlyInline` is a wrong
  line, in place of an edit of `isA`), `ClassTokenDemo` (`labelOf`, and the key `Int::class.java`, which
  the learner repairs), `LimitsDemo` (the late `ClassCastException`, and a `String?`).
- `:generics:solutionTest` for `l08`: 7 of 7 pass. The stubs fail 7 of 7, as lab step 1 says. With
  `this as? T` and no other change, the warning `Unchecked cast of 'Any?' to 'T (of fun <T>
  Any?.asOrNull)'.` and the `ClassCastException` of one test came, as lab step 2 says.
- The full `:generics:solutionTest`: 97 tests, 0 failed.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle
with `--offline`; one run of each demo, because no output depends on time; the wrong lines were
compiled in a copy of the lab module in the scratchpad).

- `ErasureDemo`: `same class: true (java.util.ArrayList)`, `the cast passed, size = 2`,
  `ClassCastException at the read: ...`. Messages at `23:35`, `26:42`, `27:21`; the warning at `11:41`.
- `ReifiedDemo`: the four lines of the lesson. Messages at `27:55`, `28:6`.
- `ForwardDemo`: `countOf<Apple>(delivery) = 2`, `countOf(delivery, Lemon::class.java) = 1`. Messages at
  `19:64`, `15:21`, `21:65`.
- `ClassTokenDemo`: `apple = Gala, lemon = Eureka, blank = '', box of Lemon`, `Int::class.java = int,
  javaObjectType = class java.lang.Integer`, `IllegalArgumentException: no default for Integer`. With the
  key `Int::class.javaObjectType`: `defaultOf<Int>() = 0`. Java: `cannot be applied to given types`,
  `cannot find symbol`.
- `LimitsDemo`: `lists of names? [[180, 150], [Gala]]`, the late exception, `classOf("Gala") = String`,
  `maybe = Fuji`. Messages at `27:40`, `23:21` (and `23:13`). Java: `NullPointerException from getClass()
  on null`, `<identifier> expected`.
- `LoadDemo`: the output of the lesson. Message at `14:66`, with four other messages on that line.
- `SignatureDemo`: `the declaration: java.util.List<java.lang.String>`, `the object:
  java.util.Collections$SingletonList`, `an array: class java.lang.String`. Message at `16:33`. Java:
  `generic array creation`.
- `javap`: `checkcast java/lang/String` after `List.get`; `instanceof Apple` in `main` and no call of
  `isA`; `ACC_SYNTHETIC`, `Intrinsics.reifiedOperationMarker` and `java/lang/Object` in `defaultOf()`;
  `ldc class .../Lemon` in `main`.
- The Kotlin answer of the drill ran, and the Java answer compiled. The code of quiz 4, quiz 5 (the
  correct option) and the warm-up ran. In a probe, `5 as T` with a reified `String` threw at the cast.

**Facts that changed.**

- Old: "`classOf<Nothing>(TODO())`" was the line for `Nothing`. It is now wrong line 2 of `ForwardDemo`,
  with the same message.
- Old: the compiler puts `List` in the check, with no warning. Measured again: correct in Kotlin 2.4.21.
- No old fact was wrong.

**From a source, not a run** (the text says so): the `::class` message was a warning in Kotlin 2.3
(KTLC-370 in the compatibility guide of Kotlin 2.4, read on the day of the change).

**Removed.**

- "A `T : Comparable<T>` becomes `Comparable`" in the class file. This lesson has no run for it.
- `emptyArray<T>()` and `typeOf<T>()` as reified functions. The lesson on class literals and type tokens
  has `typeOf`.
- `T::class` with a nullable bound is allowed. It is correct in a probe, and it is a detail with no task.
- The `asPairOf` example of the Kotlin documentation. `LimitsDemo` shows the same problem.
- "It has been passing the class by hand since Java 5", and the remark on Jackson, which fills a list
  with maps: no run and no source was read.
- `KClass<T>` as a token. The lesson on class literals and type tokens has that subject.
- The parser table as the compare block. The learner writes it in the lab.
- The calendar words ("as lesson 1 warned", "the next lesson").

**Not tested.** The messages of IntelliJ and of a different JDK or Kotlin version, Kotlin 2.3 included.
The Java tutorial on erasure is in `sources` as a further page, and no fact is from it. The page was not
built: the figures were checked with `figshot.cjs` (0 problems, light and dark). The minutes (60) are an
estimate.

**Video `gen08` (section index 1): spoken lines that the lesson no longer gives.**

- "The demo prints: same class at run time, true." The demo now prints `same class: true
  (java.util.ArrayList)`.
- "Remove reified, keep inline, and compile it." Still correct, with the same message. In the lab, it is
  the wrong line `isOnlyInline`, and not an edit of `isA`.
- "Then, as you've heard before": a calendar word.
- Still correct: the results of the delivery, the messages for `reified` with no `inline` and for an
  ordinary `T`, `filterIsInstance` with the two lists, `nameOf<Lemon>()`, and the quick check.

### Figures, second pass

The lesson has no isometric scene in its parts now, and `brief/gen/iso/gen-08.js` is deleted.

- Part 1: isometric scene -> flow. Reason: the type argument goes through stages, and the cast at the read is now in the picture (question 5).

### Figures, third pass (tables in cards)

- Part 2: table in cards -> compare. Reason: two calls have arrows to one body, or each one has its own copy.
