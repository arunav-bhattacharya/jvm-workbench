## gen-10 Advanced generics: recursive bounds, T & Any, @UnsafeVariance

**Changed.** Six parts: the recursive bound (part 1, with the video), `self()` and not a cast (part 2),
`T & Any` (part 3), `@UnsafeVariance` (part 4), function types and aliases (part 5), `Nothing` (part 6).
The opening and the closing are gone. New: "Before you start", one figure for each part (one scene and
five flat ones), the analogy, the mistake, "In your work". Part 1 has an isometric scene from the picture
of the lesson (`brief/gen/iso/gen-10.js`, scene `form`): a form on a board at the back, and two helpers.
The nearest object for a paper form is `board`. The worked example is now a demo that runs
(`PickupDemo`). The compare block is `contains` in the two languages, because a builder block gave the
solution of the lab. The lab has five steps in place of six. The video stays at section index 0.

**Lab code** (all in `labs/generics/src/demo/.../l10/demo/`; no file in `main`, `solution` or `test`
changed).

- New, each with a Java twin: `SelfCastDemo` (part 2), `NothingDemo` (part 6), `PickupDemo` (the worked
  example), `AliasDemo` ("Go deeper").
- Changed, with the twins: `SelfTypeDemo`, `NonNullDemo` (three wrong lines), `UnsafeVarianceDemo`
  (`setOf(42L)`, two wrong lines), `FunctionTypesDemo` (the alias and its variance, an alias in a class;
  `Nothing` moved out). `NotNullTransformer.java` did not change.
- `:generics:solutionTest` for `l10`: 8 of 8 pass. The stubs fail 8 of 8. With the builders written, four
  pass, as lab step 3 says.
- The full `:generics:solutionTest`: 97 tests, 0 failed.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle
with `--offline`; one run of each demo, because no output depends on time; the wrong lines were
compiled in a copy of the lab module in the scratchpad).

- `SelfTypeDemo`: `static type PlainBuilder, run-time class PlainGiftBoxBuilder`, `gift box, 1200 g, red
  ribbon`. Message at `33:48`.
- `SelfCastDemo`: the `ClassCastException` (`CastPickup` to `CastGiftBox`), `the same object? false`.
  Message at `33:85`. With the correct name: `Unresolved reference 'ribbon'` at `22:41`.
- `NonNullDemo`: `first = Gala, shown = no note`, `transformed = GALA`. Messages at `31:33`, `27:37`,
  `32:28`. Java: `NullPointerException`.
- `UnsafeVarianceDemo`: `contains(150): true, contains(2.5): false`, `setOf(42L).contains(42): true`
  (Java `false`), the `ClassCastException`. Messages at `33:30`, `37:43`.
- `FunctionTypesDemo`: `<1250>`, `count Gala`, `count Fuji`, `weigher: 180`. Messages at `35:36`, `13:23`.
- `NothingDemo`: `grams = 180`, `one object? true`, `name = null`, `IllegalArgumentException`. With
  `Unit`: `Initializer type mismatch: expected 'Long', actual 'Any'.`
- `PickupDemo`: `Pickup(grams=2500, time=17:30)`, `IllegalStateException`. Message at `4:87`.
- `AliasDemo`: `crate Orchard Hill`, `crate C-7`, `[String, String]`. Message at `20:22`.
- `javap`: `firstNotNullValue` gives a plain `T` with the annotation `NotNull`;
  `java.lang.Enum<E extends Enum<E>>`.
- The class `Cache` of quiz 3 compiled in a probe, and a lemon went in.

**Facts that changed.** No old fact was wrong.

**From a source, not a run** (the text says so).

- The main use of `T & Any`, and that pure Kotlin code needs it rarely (Kotlin documentation, generics).
- An alias in a class is stable in Kotlin 2.3.0 (the release page). The code ran in 2.4.21.
- The functions with `@UnsafeVariance` (the source jar of the standard library, 2.4.21).

**Removed.**

- The builder as the compare block: the learner writes it in the lab.
- The calendar words and the lesson numbers.

**Not tested.** A different JDK or Kotlin version. The page was not built: the figures were checked with
`figshot.cjs` (0 problems, light and dark). The minutes (70) are an estimate.

**Video `gen10` (section index 0): spoken lines that the lesson no longer gives.**

- "expected GiftBoxBuilder, actual PickupBuilder": the demo now says `actual 'DraftPickup'`.
- "the same trick as the first lesson": calendar words.
- `Liar` and the cast are now in part 2 (`SelfCastDemo`). The outputs are the same.
- Still correct: the two chains, the messages, the static type and the run-time class, the quick check.

### Figures, second pass

The lesson has no isometric scene in its parts now, and `brief/gen/iso/gen-10.js` is deleted.

- Part 1: isometric scene -> compare. Reason: the same chain with the first try and with the repair (question 3).

### Figures, third pass (tables in cards)

- Part 2: table in cards -> compare. Reason: the same mistake goes to the run, or stops at the build.
- Part 3: table in cards -> anatomy. Reason: one set of values is inside the other, and null is outside.
- Part 4: table in cards -> compare. Reason: the argument stops at contains, or goes into the list with add.
