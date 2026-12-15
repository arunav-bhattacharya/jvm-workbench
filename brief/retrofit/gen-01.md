## gen-01 Generics from zero: type parameters

**Changed.** Six parts in place of four. The old first section had two concepts: the cast from
`Any` that fails at the read (part 1), and the type parameter that moves the check to the write
(part 2, with a new demo, `TypedBoxDemo`). The old second section had two: the fill of the blank
for a class (part 3), and the generic function (part 4, with a new demo, `GenericFunDemo`). Type
inference is part 5, and the Java raw type is part 6. The opening and the closing are gone. New:
"Before you start", one figure for each part (five flat ones and one scene), the analogy, the
mistake, "In your work". Part 1 has an isometric scene from the picture of the lesson, with
objects of `site/kit/things.js`: the back room and the clerk (two people), a wall of boxes with
one lit box, and the counter (`brief/gen/iso/gen-01.js`). The worked example is now a demo that
runs, `StoreroomDemo`. Each compiler message in the text is the output of Gradle for a line that
the learner can turn on in a demo. The lab has five steps (the old steps 1 and 5 are now the first
and the last step) and the same three hints. The video stays at section index 1, with the same
subject (`Box<T>`: a blank on the label that the caller fills).

**Lab code** (all in `labs/generics/src/demo/.../l01/demo/`; no file in `main`, `solution` or
`test` changed).

- New: `TypedBoxDemo.kt` and `TypedBoxDemoJava.java` (the storeroom with a `Box<String>`, and one
  wrong line in a comment).
- New: `GenericFunDemo.kt` and `GenericFunDemoJava.java` (`firstOrNull`, `countBy` with two type
  parameters, `Jar.refill` with a type parameter of the method, and two wrong lines).
- New: `StoreroomDemo.kt` and `StoreroomDemoJava.java` (the worked example: `Storeroom<T>` with
  `put`, `get` and `getOrPut`, and one wrong line).
- `BoxDemo.kt`, `BoxDemoJava.java`: `firstOrNull` and its wrong line moved to `GenericFunDemo`.
  New: `count.replace(30)`, and a line that prints the class of each box at run time.
- `InferenceDemo.kt`, `InferenceDemoJava.java`: one more value, `alsoNone` (the type on the
  variable). New for "Go deeper": `emptyShelf<_, Int>`, `listOf<Any>` and the probes 7 to 9
  (Java: `typed`, `anything` and probe 9).
- `RawTypeDemo.java`, `RawTypeDemo.kt`: two more lines of output (the class of an element of a
  `List<Integer>`, the class of an `int[]`), and the wrong lines `List<int> grams` (Java) and
  `varieties.add(42)`.
- `AnyBoxDemo.kt`, `AnyBoxDemoJava.java`: no change.
- `:generics:solutionTest` for `l01`: 9 of 9 pass. The stubs fail 9 of 9 with
  `NotImplementedError`, as lab step 1 says.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21,
Gradle with `--offline`; each demo one run, because no output depends on time; each wrong line was
compiled in a copy of the lab module in the scratchpad folder `w/lab`, so that the module of the
other writers stayed green; the output is in the scratchpad folder `w/gen-01`).

- `AnyBoxDemoKt`: `restock() returned. Nothing has failed yet.`, the `ClassCastException`
  (`Integer` to `String`), and `signFor(AnyBoxDemo.kt:13)`. Java: `signFor(AnyBoxDemoJava.java:18)`.
  The same as the old lesson.
- `TypedBoxDemoKt` (new): `restockTyped() returned.`, `Today's apple: Fuji`. With `box.value = 12`:
  `TypedBoxDemo.kt:8:15 Assignment type mismatch: actual type is 'Int', but 'String' was
  expected.` Java: line 14, `incompatible types: int cannot be converted to String`.
- `BoxDemoKt`: `variety was Gala, now Fuji`, `count was 12, now 30`, `at run time: variety is a
  Box, count is a Box` (new). Wrong lines: `Argument type mismatch: actual type is 'String', but
  'Int' was expected.` and `Initializer type mismatch: expected 'Box<String>', actual 'Box<Int>'.`
  Java: `String cannot be converted to Integer`, and `cannot infer type arguments for Box<>`.
- `GenericFunDemoKt` (new): four lines (`Gala`, `null`, `{G=2, F=1}`, `200 g`). Wrong lines:
  `expected 'String', actual 'String?'` and `expected 'String?', actual 'Int?'`. Java: the first
  wrong line compiles and ends with `NullPointerException: Cannot invoke "String.length()" because
  "name" is null`; the second gives `inference variable T has incompatible bounds`.
- `InferenceDemoKt`: `compiled: 13 values`. Probes 1 to 5: `List<Int>`, `List<Number &
  Comparable<*>>`, `List<String?>`, `Map<String, Long>`, `List<String>`. Probe 6: `Cannot infer
  type for type parameter 'T'. Specify it explicitly.` Probes 7 to 9 (new): `MutableMap<String,
  Int>`, `List<Comparable<*> & Serializable>`, `List<Any>`. Java probes: `List<Integer>`,
  `List<INT#1>`, `List<String>`, `Map<String,INT#1>`, `ArrayList<String>`, `List<Object>`.
- `RawTypeDemo`: the two `Note:` lines of javac, `size = 2, nothing failed yet`, `GALA`, the
  `ClassCastException`, `a List<Integer> holds java.lang.Integer`, `the class of an int[] is
  int[]`. `List<int>`: `unexpected type`, `required: reference`, `found: int`. `varieties.add(42)`:
  `int cannot be converted to String`. `javap -c` on the class: `checkcast java/lang/String` after
  `Iterator.next` (new). Kotlin twin: the same three first lines, `a List<Int> holds
  java.lang.Integer`, `the class of an IntArray is int[]`; without `@Suppress`: `w: Unchecked cast
  of 'MutableList<*>' to 'MutableList<Any?>'.`
- `StoreroomDemoKt` (new): `shelf 2: Apple(variety=Gala, grams=180)`, `back corner: null`,
  `shelf 3: Apple(variety=Fuji, grams=150)` two times. Wrong line: `actual type is 'Lemon', but
  'Apple' was expected.` Java: `Lemon cannot be converted to Apple`. With `fun <T> getOrPut`: two
  errors, one is `actual type is 'T#1 (of fun <T> getOrPut)', but 'T#2 (of class Storeroom<T>)' was
  expected.`
- The drill answer (Kotlin and Java) compiles in the copy of the lab.

**Removed.**

- "The function with the bug isn't in the trace at all." The demo prints only the first frame.
- "The read might come hours later." No demo. The lesson says that the read can be in a different
  module.
- "The compiler messages come from kotlinc; Gradle and IntelliJ print the same text with a capital
  first letter." The lesson gives the text of Gradle. IntelliJ was not tested.
- The Java comments `Map<String, Number & Comparable<...> & ...>` and "another intersection, of
  Serializable, Comparable and more" for `List.of(1, "a")`. javac printed `Map<String,INT#1>`, and
  its message for the second probe names no type.
- "I use the first form inside expressions and the second for properties." An opinion with no
  use for the learner.
- "`this.<String>helper()`" and "in Java 8 and later you rarely need it, because of target
  typing". Not tested.
- "A list of a million weights costs a million small objects." Not measured. The lesson gives the
  class of an element (`java.lang.Integer`) and the class of an `IntArray` (`int[]`).
- "`new Box("Gala")` is a raw type" in the compare block. The compare block is now a copy of the
  two lab files, and the raw type is in `RawTypeDemo`.
- "The limit: an unbounded `T` promises nothing." It is the subject of part 1 of the lesson on
  bounds.
- The try step that asked for an edit of three lines of `AnyBoxDemo`. `TypedBoxDemo` shows the
  result with one line.
- The quiz choice "Either of the two above" (a choice must not name its place), the quiz question
  with `List raw = new ArrayList()` (now the case of `RawTypeDemo`), and the old question from the
  lesson on race conditions (a new one, on `count++`).
- The source "Calling Kotlin from Java". No fact of the lesson comes from it.

**Not tested.** The statements "`Any` is the type of each value that is not null", "Java keeps raw
types for code from before Java 5" and the letters `T`, `E`, `K`, `V` come from the documentation
(linked). The Storeroom of `Any` in step 1 of the worked example is a sketch that is not in the
lab. The messages of IntelliJ and of a different JDK or Kotlin version. The quiz fact on `count++`
comes from the lesson on race conditions: no run for this lesson. The page was not built: the
figures were checked with `figshot.cjs` (0 problems, light and dark), not on the page. The minutes
(65) are an estimate.

**Video `gen01-from-zero` (Manim, `videos/captions/Gen01FromZero.vtt`): spoken lines that the
lesson no longer gives.**

- "The counter did nothing wrong, and the function with the bug isn't even in the trace." The
  lesson gives only the first frame, `signFor(AnyBoxDemo.kt:13)`.
- "In a bigger program, that read could come hours later." The lesson says "in a different
  module".
- "Three: a plain T promises nothing, and the next lesson fixes that." The lesson no longer has
  this limit, and the line names "the next lesson".
- Still correct: the three lines of `AnyBoxDemo` with line 13, `Any` and `Object`, the label with
  a gap, the two messages for `box.value = 12` (the lesson gives them with a capital first letter,
  as Gradle prints them), `count.replace("Fuji")` and its message, `variety was Gala, now Fuji`,
  the place of `<T>` in a Kotlin and in a Java function, one class `Box` at run time, and the quick
  check with `Initializer type mismatch: expected 'Box<String>', actual 'Box<Int>'`.

### Figures, second pass

The lesson has no isometric scene in its parts now, and `brief/gen/iso/gen-01.js` is deleted.

- Part 1: isometric scene -> sequence. Reason: a writer and a reader take turns on one box, and the order is the bug (question 4).
- Part 5: table -> none. Reason: the list in the text has the same five types (no_figure).

### Figures, third pass (tables in cards)

- Part 2: table in cards -> compare. Reason: the 12 goes three steps in one box and stops at the first step in the other.
