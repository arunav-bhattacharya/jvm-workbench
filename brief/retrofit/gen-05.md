## gen-05 Contravariance with in: consumers

**Changed.** Five parts in place of four: the consumer and `in` (part 1, with the video), one
`Comparator<Fruit>` for two lists (part 2), function types (part 3), the positions of `T` and the
sign rule (part 4), PECS (part 5). The old part on function types had two concepts, so the sign rule
is now a part of its own, and the old paragraph on `fun last(): T` moved there. The opening and the
closing are gone. New: "Before you start", one figure for each part (one scene and four flat ones),
the analogy, the mistake, "In your work". Part 1 has an isometric scene from the picture of the
lesson, with objects of `site/kit/things.js`: the compost bin at the back (`bin`), a helper who needs
a bin for apples, and a helper with a lemon (`brief/gen/iso/gen-05.js`). The compile error of an
invariant consumer is now a line that the learner turns on (`PlainBin`), not an edit of the `in`
word. The worked example and the drill answer are now demo code that runs. The lab has five steps in
place of six. The video stays at section index 0, with the same subject.

**Lab code** (all in `labs/generics/src/demo/.../l05/demo/`; no file in `main`, `solution` or
`test` changed).

- New: `SignDemo.kt` and `SignDemoJava.java` (positions: `SortingBin<in T>` with lines 1 to 5,
  `Chute<out T>` with lines 6 and 7), `BellDemo.kt` and `BellDemoJava.java` (the worked example),
  `ComparableDemo.kt` and `ComparableDemoJava.java` ("Go deeper").
- `BinDemo.kt`, `BinDemoJava.java`: a lemon in the compost bin, `PlainBin`, `throwOutPlain`, two
  wrong lines each.
- `ComparatorDemo.kt`, `ComparatorDemoJava.java`: `lightest` and `lightestStrict`, two wrong lines each.
- `HandlerDemo.kt`: a second wrong line; `SortingBin` moved to `SignDemo.kt`. `HandlerDemoJava.java`:
  comments only.
- `PecsDemo.kt`, `PecsDemoJava.java`: `stockUp`, the answer of the drill.
- `:generics:solutionTest` for `l05`: 8 of 8 pass. The stubs fail 8 of 8, as lab step 1 says. With
  `in` on the stub `CollectingBin`: `Bin.kt:20:21 Type parameter 'T' is declared as 'in' but occurs in
  'out' position in type 'List<T (of class CollectingBin<in T>)>'.`, as step 3 and hint 1 say.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle
with `--offline`; one run of each demo, because no output depends on time; the wrong lines were
compiled in a copy of the lab module in the scratchpad, some of them together in one compile).

- `BinDemoKt`: the four `compost` lines (Gala 180, Fuji 150, Fuji 140, Eureka 120) and `plain bin:
  Gala`. `51:28 Argument type mismatch: actual type is 'PlainBin<Fruit>', but 'PlainBin<Apple>' was
  expected.` `54:26 Initializer type mismatch: expected 'Bin<Fruit>', actual 'Bin<Apple>'.` Java: the
  four `compost` lines; `Bin<Fruit> cannot be converted to Bin<Apple>`; `Lemon cannot be converted to
  CAP#1`.
- `ComparatorDemoKt`: `[Fuji 150 g, Gala 180 g]`, `[Eureka 95 g, Eureka 120 g]`, `forApples compares
  Gala with Fuji: 1`, `lightest: Fuji, lightestStrict: Fuji`. `28:35 ... expected 'Comparator<Apple>',
  actual 'Comparator<Fruit>'.` `31:21 ... expected 'Apple', actual 'Fruit'.` Java: `Comparator<Fruit>
  cannot be converted to Comparator<Apple>`; `inference variable T has incompatible equality
  constraints Fruit,Apple`.
- `HandlerDemoKt`: `scale: Gala, 180 g`, `price card for Fuji`. `14:34 ... expected '(Fruit) -> Unit',
  actual '(Apple) -> Unit'.` `17:38 ... expected '(Fruit) -> String', actual '(Apple) -> Any'.` Java:
  `Consumer<Fruit> cannot be converted to Consumer<Apple>`, `Function<Fruit,String> cannot be converted
  to Function<Apple,Object>`.
- `SignDemoKt`: `the bin holds 470 g`. Lines 1 to 4: `'in' but occurs in 'out' position`. Line 5:
  `'invariant' position`. Lines 6 and 7: `'out' but occurs in 'in' position`. Java: `top of the bin:
  Gala`; `CAP#1 cannot be converted to Apple`.
- `PecsDemoKt`: `shelf = [Eureka, Gala, Fuji], anything = [a paper bag, Gala, Fuji]`, `arrived: Fuji`,
  `arrived: Gala`, `bag = [Fuji, Gala], crate = [Eureka, Eureka]`. `33:21 ... actual type is
  'MutableList<Apple>', but 'MutableList<in Fruit>' was expected.` Java: also `slots = [Gala, Fuji]`;
  `inference variable T has incompatible bounds`.
- `BellDemoKt`, `ComparableDemoKt` and their twins: the output and the messages of the lesson.
- `javap` on the demo classes: `throwOut(List<Apple>, Bin<? super Apple>)`, `Comparator<Fruit>
  getByWeight()` with the type `java.util.Comparator`, `listen(Function1<? super E, kotlin.Unit>)`,
  `<T extends java.lang.Comparable<? super T>> T maxOf2(T, T)`.

**Facts that changed.**

- Old: a ranking helper that forgets the `in` "accepts only a comparator of the exact element type".
  In Kotlin, `lightestStrict(apples, byWeight)` compiles: `List` is covariant, so `T` is `Fruit`, and
  the result is a `Fruit`. The Java form does not compile. The lesson gives the two results.

**From a source, not a run** (the text says so): `sortedWith(comparator: Comparator<in T>)` and
`Function1<in P1, out R>` (sources jar of the Kotlin 2.4.21 standard library); `List.sort(Comparator<?
super E>)` and the signature of `Collections.copy` (`src.zip` of OpenJDK 25.0.5); PECS, Effective Java
item 31 (the Kotlin documentation quotes it; the book was not read).

**Removed.**

- "`Collections.sort`, `Stream.sorted` and the `TreeMap` constructor all take a `Comparator<? super
  E>`". The lesson shows one signature, `List.sort`.
- C# and Scala ("where Kotlin borrowed them"). No run, and not a subject of the lesson.
- "Kotlin APIs meant for Java callers often take a Java functional interface." An opinion with no run.
- The table of five members with the two columns `out T` and `in T`. The figure of part 4 shows the
  `in` column, and lines 6 and 7 show the mirror.
- The separate `Fruit` records of the old worked example. The bell is now `BellDemo`, with the fruit of the lab.
- The calendar words ("the last lesson", "lesson 3 of this track", "the next lesson").

**Not tested.** The messages of IntelliJ and of a different JDK or Kotlin version. The page was not
built: the figures were checked with `figshot.cjs` (0 problems, light and dark). The minutes (65) are an
estimate.

**Video `gen05-in` (Manim, `videos/captions/Gen05Contravariance.vtt`): spoken lines that the lesson
no longer gives.**

- "Actual type is Bin<Fruit>, but Bin<Apple> was expected." In the lab, the interface with no `in` is
  `PlainBin`, and the message names `PlainBin<Fruit>` and `PlainBin<Apple>`.
- "BinDemo prints: compost, Gala, 180 grams. Compost, Fuji, 150 grams", and "one more Fuji, 140 grams".
  Still the first three lines. The demo now prints two more.
- "Let me add a function, last, that returns the last item." In the lab, the function is `peek()` in
  `SortingBin<in T>` of `SignDemo`, in part 4. The message is the same: `'in' but occurs in 'out'
  position`.
- "A real compost bin gets tipped out every week." The lesson says that each person can look in.
- "Last lesson" and "Just like last time": calendar words that the text does not have.
- Still correct: the substitution test, the direction of the arrow, the pot for apple sauce, the
  words contravariance and consumer, `? super Apple` and the javac message, and the answer of the
  quick check.

### Figures, second pass

The lesson has no isometric scene in its parts now, and `brief/gen/iso/gen-05.js` is deleted.

- Part 1: isometric scene -> map. Reason: the claim is the direction of two subtype arrows between four types (question 7); the pair of gen-04 part 1.

### Figures, third pass (tables in cards)

- Part 2: table in cards -> flow. Reason: two lists go through one comparator and change their order.
- Part 4: table in cards -> anatomy. Reason: the direction of the T is the rule; the mirror of gen-04 part 2.
- Part 5: table in cards -> flow. Reason: the T goes from the producer to the consumer, and the direction gives the word.
