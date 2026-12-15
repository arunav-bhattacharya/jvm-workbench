## gen-11 Generics workshop: a type-safe container and event bus

**Changed.** Five parts in place of four: `Either` with `Nothing` (part 1), the display case (part 2), the
board of bells (part 3), the typed key (part 4, with the video), the key with no `out` (part 5, the second
half of the old part 4). The opening and the closing are gone. New: "Before you start", one figure for
each part (one scene and four flat ones), the analogy, the mistake, "In your work". Part 3 has an
isometric scene from the picture of the lesson (`brief/gen/iso/gen-11.js`, scene `door`): a door at the
back, a box, and the sign-writer. The kit has no board of bells; the scene does not need it. The compare
block is the display case, because the board gave the solution of the lab. The worked example is now a
demo that runs (`DeliveryDemo`). The drill uses `mapLeft`, because the learner writes `map` in the lab.
The lab has five steps in place of six. The video stays at section index 3.

**Lab code** (all in `labs/generics/src/demo/.../l11/demo/`; no file in `main`, `solution` or `test`
changed).

- New, each with a Java twin: `CastListenerDemo` (part 3), `LeakyKeyDemo` (part 5, from `TypedKeysDemo`),
  `DeliveryDemo` (the worked example), `BellWalkDemo` ("Go deeper").
- Changed, with the twins: `EitherDemo` (the same object, a wrong line), `StoreroomDemo` (comments),
  `BellBoardDemo` (`entry` with `noinline`, three wrong lines; Java: a wrong line), `TypedKeysDemo` (two
  keys with the name "weights").
- `:generics:solutionTest` for `l11`: 13 of 13 pass. The stubs fail 13 of 13. After lab step 1, two
  pass. After step 2, six. After step 3, ten. With no `out` on `DisplayCase`, one fails.
- The full `:generics:solutionTest`: 97 tests, 0 failed.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle
with `--offline`; one run of each demo, because no output depends on time; the wrong lines were
compiled in a copy of the lab module in the scratchpad).

- `EitherDemo`: `the same object? true` (Java `false`). Message at `34:16`. With no `out`: six errors.
  Java: `Right<L,R> cannot be converted to Either<L2,R>`.
- `StoreroomDemo`: the items 2, 7, c-1 and 9. Message at `37:46`. With no `out`: three errors.
- `BellBoardDemo`: the three lines of the lesson. Messages at `16:22`, `25:77`, `39:32`.
- `CastListenerDemo`: `sign for Gala`, then `Lemon cannot be cast to class ...Apple`. With no `@Suppress`,
  the warning `Unchecked cast` came.
- `TypedKeysDemo`: `varieties = [Gala, Fuji], total = 330 g`, `equal keys? false`. Message at `35:24`.
- `LeakyKeyDemo`: `Integer cannot be cast to class java.util.List`, in the two languages. With no `out`:
  `21:24`.
- `DeliveryDemo`: `sign for Gala`, `stock: 180 g more`, `last problem: no weight for Fuji`.
- `BellWalkDemo`: `[sign-writer]`, and `[sign-writer, stock-keeper]`.
- The key with only a name (quiz 4) ran in a probe, and the read of the list failed.

**Facts that changed.**

- Old: all the subclasses of a sealed interface are in the same file. Correct: the direct subclasses are in
  the same package (Kotlin documentation, sealed classes).

**From a source, not a run.**

- The rule for sealed subclasses (the text names the Kotlin documentation).
- `Result<out T>` has one type parameter (the source jar of the standard library, 2.4.21).

**Removed.**

- `flatMap`, the libraries with a full `Either` (Arrow), the write-only view `Intake<in T>`, and a key with a
  default value: ideas for later, with no run.
- `KClass.allSuperclasses`: it needs `kotlin-reflect`. `BellWalkDemo` uses Java reflection.
- "Java callers need `JvmClassMappingKt.getKotlinClass`": no run.
- "The Kotlin documentation gives the same advice" (split the interface), and the name "interface
  segregation": no source was read.
- The reified `listen` and the board with a map: the learner writes them in the lab.
- The calendar words and the lesson numbers.

**Not tested.** A different JDK or Kotlin version. The page was not built: the figures were checked with
`figshot.cjs` (0 problems, light and dark). The minutes (60) are an estimate.

**Video `gen11-workshop` (section index 3): spoken lines that the lesson no longer gives.**

- "Back in the first lesson", "the lesson on type tokens": calendar words.
- "Remember the card index": the lesson now says "a label on a drawer".
- `LeakyKey` is now in part 5 (`LeakyKeyDemo`), and not in `TypedKeysDemo`. The output is the same.
- Still correct: each output, the two messages, and the quick check.

### Figures, second pass

The lesson has no isometric scene in its parts now, and `brief/gen/iso/gen-11.js` is deleted.

- Part 3: isometric scene -> flow. Reason: one delivery goes through a check with two ways out (question 5).

### Figures, third pass (tables in cards)

- Part 1: table in cards -> compare. Reason: two names point to one object, or to two.
- Part 2: table in cards -> anatomy. Reason: the display case is a part of the storeroom, and an item goes in or out.
- Part 5: table in cards -> compare. Reason: the key and the value must fit one T, and with out this T is Any.
