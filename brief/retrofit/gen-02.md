## gen-02 Bounds and constraints: upper bounds, where, T : Any

**Changed.** Five parts in place of four. The old second section had two concepts: the upper bound
with a type of your own (part 2, `heavier`, with a new demo `HeavierDemo`) and the bound
`Comparable<T>` (part 3, `maxOf2`, in `MaxDemo`). The other parts keep their subject: no bound
(part 1), the `where` clause (part 4), `T : Any` (part 5). The opening and the closing are gone.
New: "Before you start", one figure for each part (four flat ones and one scene), the analogy, the
mistake, "In your work". Part 2 has an isometric scene from the picture of the lesson, with
objects of `site/kit/things.js`: an open door with a sign (the bound), a caller and the body (two
people), and a table with one item (`brief/gen/iso/gen-02.js`). The worked example is now a demo
that runs, `SpanDemo`. Each compiler message in the text is the output of Gradle for a line that
the learner can turn on in a demo. The lab has five steps in place of six. The video stays at
section index 1, with the same subject (the sign "fruit only": `T : Fruit`).

**Lab code** (all in `labs/generics/src/demo/.../l02/demo/`; no file in `main`, `solution` or
`test` changed).

- New: `HeavierDemo.kt`, `HeavierDemoJava.java`. `Fruit`, `Apple`, `Lemon` and `heavier` moved here
  from `MaxDemo`. New: `Pebble` (a weight, and no `Fruit`), `heavierFruit` (no type parameter) and
  four wrong lines (Java: three).
- `MaxDemo.kt`, `MaxDemoJava.java`: `maxOf2` stays. New: `maxWith` (a `Comparator`, no bound),
  `Grams` (a natural order), and the wrong lines `sorted()` and `Collections.max` for two apples.
- `WhereDemo.kt`, `WhereDemoJava.java`: new `clampToZero` (a class and an interface as bounds), the
  Kotlin wrong line `pick` (for "Go deeper"), and the Java wrong line `classSecond` in place of
  `tooMany`.
- `NullBoundDemo.kt`, `NullBoundDemoJava.java`: new `SafeCache` (Kotlin: `K : Any, V : Any`; Java:
  `Objects.requireNonNull` in `put`), `orElse` (Kotlin), and wrong lines. The line "Can you tell
  those two apart?" is gone.
- `UnboundedDemo.kt`: a probe for the type of a plain `null`. `UnboundedDemoJava.java`: no change.
- New: `SpanDemo.kt`, `SpanDemoJava.java` (the worked example: `Span<T : Comparable<T>>`).
- `:generics:solutionTest` for `l02`: 9 of 9 pass. The stubs fail 9 of 9 (six with
  `NotImplementedError`, three with an `AssertionError`), as lab step 1 says.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21,
Gradle with `--offline`; each demo one run, because no output depends on time; each wrong line was
compiled in a copy of the lab module in the scratchpad folder `w/lab`; the output is in the
scratchpad folder `w/gen-02`).

- `UnboundedDemoKt`: `value=Gala, hash=2211823`, `value=180, hash=180`, `value=null, hash=0`, `a
  plain null prints as null`. `lengthOf`: `UnboundedDemo.kt:7:28 Unresolved reference 'length'.`
  `bigger`: `8:39 Candidate 'fun String.compareTo(other: String, ignoreCase: Boolean = ...): Int' is
  inapplicable because of a receiver type mismatch.` The probe: `expected 'Int', actual
  'Nothing?'`. Java: `cannot find symbol`, `symbol: method length()`, `T extends Object declared in
  method <T>lengthOf(T)`; `symbol: method compareTo(T)`.
- `HeavierDemoKt` (new): three lines, each with `Apple(name=Gala, grams=180)`. Wrong lines:
  `24:21 Argument type mismatch: actual type is 'String', but 'Fruit' was expected.` (two errors),
  `actual type is 'Pebble', but 'Fruit' was expected.` (two errors), `26:21 Initializer type
  mismatch: expected 'Apple', actual 'Fruit'.`, and the probe `expected 'Int', actual 'Fruit'`.
  Java: `inference variable T has incompatible bounds` with `upper bounds: Fruit` and `lower
  bounds: String` (and `Pebble`), and `incompatible types: Fruit cannot be converted to Apple`.
- `MaxDemoKt`: `180`, `Gala`, `2026-11-02`, `Grams(value=180)`, `Apple(name=Gala, grams=180)`.
  `maxOf2(1, "a")`: `actual type is 'String', but 'Int' was expected.` Two apples: `26:13 Cannot
  infer type for type parameter 'T'. Specify it explicitly.` and `26:20 ... actual type is 'Apple',
  but 'Comparable<uninferred T (of fun <T : Comparable<T>> maxOf2)>' was expected.` `sorted()`:
  `Candidate 'fun <T : Comparable<T>> Iterable<T>.sorted(): List<T>' is inapplicable because of a
  receiver type mismatch.` Java: `LocalDate later` gives `inference variable T has incompatible
  bounds`, `equality constraints: ChronoLocalDate`; `Collections.max` gives `no suitable method
  found for max(List<Apple>)` and `T#1 extends Object,Comparable<? super T#1>`.
- `WhereDemoKt`: `fig (3) then kiwi (4)`, `lime (4) then plum (4)`, `7`. `sortedLabel(42, 7)`:
  three errors, one is `16:25 Argument type mismatch: actual type is 'Int', but 'CharSequence' was
  expected.` `numberOrError`: `Only one of the upper bounds can be a class.` `pick`: `Type parameter
  cannot have any other bounds if it's bounded by another type parameter.` Java: `classSecond` and
  `numberOrError` each give `interface expected here`.
- `NullBoundDemoKt`: `apples -> null`, `figs -> null`, `apples -> none`, `figs -> null`, `orElse ->
  Gala`. `val bad`: `36:33 Type argument is not within its bounds: type parameter 'V (of class
  SafeCache<K : Any, V : Any>)' must be subtype of 'Any', but actual: 'String?'.` `safe.put("pears",
  null)`: `Null cannot be a value of a non-null type 'String'.` Java: the wrong line compiles, and
  the run ends with `NullPointerException: no null values` at `SafeCache.put`, line 19.
- `SpanDemoKt` (new): `180 g on the front shelf: true`, `4 November in the sale: true`, `270 g
  between 150 g and 250 g: false`, `IllegalArgumentException: start b is after end a`. `LooseSpan`:
  the same message as `bigger` (Java: `symbol: method compareTo(T)`). `Span(1, "z")`: `actual type
  is 'String', but 'Int' was expected.` (Java: `cannot infer type arguments for Span<>`).
- `javap` on `MaxDemoKt`: `<T extends java.lang.Comparable<? super T>> T maxOf2(T, T)`. On
  `WhereDemoKt`: `<T extends java.lang.Number & java.lang.Comparable<? super T>> T clampToZero(T)`.
  `javap -s` on `HeavierDemoKt`: the descriptor of `heavier` has `Fruit` three times.
- The drill answer (Kotlin and Java) compiles in the copy of the lab.

**Removed.**

- "For `describe(null)`, T is inferred as `Nothing?`." No probe shows the `T` of that call. The
  lesson gives the type of a plain `null`, from a probe.
- The lab step "delete `: Comparable<T>` from `maxOfAll` to see the error". The lab has a limit of
  five steps, and `bigger` in `UnboundedDemo` gives that error.
- The signature of `Collections.max` with `Object &`, and "the `Object &` part keeps the erased
  signature returning `Object`, as before Java 5". Not confirmed by a run. The lesson gives the
  bound that javac printed.
- The signature `fun <T : Comparable<T>> Iterable<T>.max(): T` in "Go deeper". The lesson gives
  the signature of `sorted()`, from a compiler message.
- "Lessons 4 to 6 of this track build up to reading that Java signature." Calendar words.
- The recap line on the limit ("a crate of apples and a crate of fruit"). It is the subject of the
  lesson on subtyping.
- `coalesce` as a text example in part 5 (now `orElse`, in the demo). The lab keeps `coalesce`.
- The Java wrong line `tooMany` (three bounds) and the line `Objects.requireNonNull(null, ...)`.
  `classSecond` and `SafeCache.put` show the same two facts with one cause each.
- The quiz question "Java: which bound declaration compiles?" Part 4 and one flashcard keep the
  rule. New: a question on `cheaper(a: Fruit, b: Fruit): Fruit`.
- "Make `Apple` a `Comparable<Apple>`" as a try step. `Grams` shows a natural order, and `maxWith`
  shows the `Comparator`.

**Not tested.** "`Any?` is the type of each value, null included" and "the default bound is
`Any?`" come from the Kotlin documentation (linked). The JDK version in which `StringBuilder` got
its natural order: the lesson says only that the call ran on the test Mac. The messages of
IntelliJ and of a different JDK or Kotlin version. The quiz fact from the lesson on type
parameters comes from the probe of that lesson. The page was not built: the figures were checked
with `figshot.cjs` (0 problems, light and dark), not on the page. The minutes (60) are an
estimate.

**Video `gen02-bounds` (Manim, `videos/captions/Gen02Bounds.vtt`): spoken lines that the lesson
no longer gives.**

- "The demo prints Gala, 180 grams." The demo prints `heavier: Apple(name=Gala, grams=180)`, and
  `heavier` is now in `HeavierDemo` (it was in `MaxDemo`).
- "It fails: actual type is Apple, but a Comparable was expected." The build gives `Cannot infer
  type for type parameter 'T'` first, and then `actual type is 'Apple', but 'Comparable<uninferred
  T ...>' was expected`.
- "Make Apple a Comparable of Apple, by weight, say." The lesson keeps `Apple` plain: `Grams` has
  the natural order, and `maxWith` takes a `Comparator`.
- "Last lesson, every box got a label", "The next lesson makes that word exact", "Later in this
  lesson, a where clause asks for two things": calendar words that the text does not have.
- Still correct: `describe` for Gala, 180 and null, `Unresolved reference 'length'`, the message
  about `compareTo` on `String`, the sign and its three roles, `actual type is 'String', but
  'Fruit' was expected`, two `Fruit` in and a `Fruit` out, the `Comparator`, the class with a
  weight that is turned away, and the quick check `maxOf2(1, "a")`.

### Figures, second pass

The lesson has no isometric scene in its parts now, and `brief/gen/iso/gen-02.js` is deleted.

- Part 2: isometric scene -> compare. Reason: the same callers and the same body, with no bound and with the bound (question 3).

### Figures, third pass (tables in cards)

- Part 3: table in cards -> compare. Reason: the place of the order is the cause: in the type, or in a second argument.
- Part 4: table in cards -> flow. Reason: a type passes two bounds one after the other, and an Int stops at the first.
- Part 5: table in cards -> compare. Reason: two states have arrows to one null, or to two answers.
