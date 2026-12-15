## gen-09 KClass, Class and type tokens

**Changed.** Six parts: a class and a full type (part 1, with the video), `KClass<out T>` from a value
(part 2), `isInstance`, `cast` and `.java` (part 3), the library `kotlin-reflect` (part 4), a `KType` as a
key (part 5), the super type token in Java (part 6). The opening and the closing are gone. New: "Before
you start", one figure for each part (one scene and five flat ones), the analogy, the mistake, "In your
work". Part 5 has an isometric scene from the picture of the lesson (`brief/gen/iso/gen-09.js`, scene
`drawer`): a cabinet with an open drawer, and two cards. The nearest object for a card is `ticket`. The
compare block is `typeOf` and `TypeRef`, and the worked example is `BuildTokenDemo`, because the old ones
gave the solution of the lab. The lab has five steps in place of six. The video stays at section index 0.

**Lab code** (all in `labs/generics/src/demo/.../l09/demo/`; no file in `main`, `solution` or `test`
changed).

- New, each with a Java twin: `ShelfKeyDemo` (part 5), `BuildTokenDemo` (the worked example),
  `TypeDetailsDemo` ("Go deeper").
- Changed: `ClassVsTypeDemo` and its twin (a wrong line), `ClassOfValueDemo` (four wrong lines) and its
  twin, `ClassApiDemo.kt` (comments), `TypeTokenDemo` and its twin (the super type token, a wildcard,
  `javaType`). `ReflectDemo` did not change.
- `:generics:solutionTest` for `l09`: 7 of 7 pass. The stubs fail 7 of 7. After lab step 2, two tests
  pass. After lab step 3, five pass.
- The full `:generics:solutionTest`: 97 tests, 0 failed.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle
with `--offline`; one run of each demo, because no output depends on time; the wrong lines were
compiled in a copy of the lab module in the scratchpad).

- `ShelfKeyDemo`: `by class: cards = 1`, `by type: cards = 2`, and `null` for `Shelf<Apple>?` and
  `Shelf<Fruit>`. With the key `Apple::class`: cards = 2. Message at `34:38`.
- `TypeTokenDemo`: `java.util.List<java.lang.String>`, `java.util.List<T>`, the `Map` with `? extends`.
  Message at `29:13`.
- `TypeDetailsDemo`: `INVARIANT`, `OUT`, `[*]`, and `false, one class? true`.
- Messages: `ClassVsTypeDemo` `25:13`; `ClassOfValueDemo` `24:31`, `25:30`, `26:20`, `27:20`;
  `ClassApiDemo` `30:15`.
- `-Preflect`: `ClassVsTypeDemo`, `ReflectDemo` and `TypeTokenDemo`. The jar has 3,808,541 bytes.

**Facts that changed.** No old fact was wrong.

**From a source, not a run** (the text says so).

- `kotlinc` adds `kotlin-reflect`, and Gradle does not (Kotlin documentation, reflection).
- `TypeReference` of Jackson (its API page).
- The name "typesafe heterogeneous container" (the article of Neal Gafter on super type tokens).

**Removed.**

- "The first use of reflection loads and reads metadata, and costs time": no run.
- The `TypeToken` of Gson, and "the Kotlin module of Jackson needs `kotlin-reflect`": no source was read.
- How the compiler builds the object of `typeOf`, and the item number in "Effective Java".
- The calendar words and the lesson numbers.

**Not tested.** A different JDK or Kotlin version. The API pages of `typeOf` and `KClass` were not
opened, and no fact is from them. The page was not built: the figures were checked with `figshot.cjs`
(0 problems, light and dark). The minutes (65) are an estimate.

**Video `gen09-tokens` (section index 0): spoken lines that the lesson no longer gives.**

- "In the last lesson", "Today": calendar words.
- The lost shelf is now in part 5, and not in part 1.
- Still correct: each output, and the message `Only classes are allowed`.

### Figures, second pass

The lesson has no isometric scene in its parts now, and `brief/gen/iso/gen-09.js` is deleted.

- Part 5: isometric scene -> compare. Reason: the same two shelves in two maps with different keys (question 3).

### Figures, third pass (tables in cards)

- Part 1: table in cards -> anatomy. Reason: a type has three parts, and each object covers a different width of it.
- Part 2: table in cards -> table in the text. Reason: the expressions have one property, the type, and no relation.
- Part 4: table in cards -> compare. Reason: a question goes to a library, and without the jar it stops.
