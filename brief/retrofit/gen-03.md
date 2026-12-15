## gen-03 Subtyping, and why List<String> is not List<Object>

**Changed.** Five parts in place of four. The old second section had two concepts: the rule that
the compiler refuses the second label (part 2, invariance) and the unchecked cast that moves the
failure to a read (part 3, the run of `InvarianceDemo`). The other parts keep their subject: class
and type (part 1), Java arrays (part 4), the read-only `List` (part 5). The opening and the closing
are gone. New: "Before you start", one figure for each part (four flat ones and one scene), the
analogy, the mistake, "In your work". Part 3 has an isometric scene from the picture of the
lesson, with objects of `site/kit/things.js`: a crate on a table (a parcel with a label), a helper
and a customer (two people), and a plate with the lemon (`brief/gen/iso/gen-03.js`). The worked
example is now a demo that runs, `FreeLemonDemo`. Each compiler message in the text is the output
of Gradle for a line that the learner can turn on in a demo. The lab has five steps in place of
six, and three hints in place of four. The video stays at section index 1, with the same subject
(a crate of apples is not a crate of fruit).

**Lab code** (all in `labs/generics/src/demo/.../l03/demo/`; no file in `main`, `solution` or
`test` changed).

- New: `FreeLemonDemo.kt`, `FreeLemonDemoJava.java` (the worked example: `addFreeLemon` with a
  `MutableList<Fruit>`, `namesOf` with a read-only `List<Fruit>`, and one wrong line).
- `InvarianceDemo.kt`, `InvarianceDemoJava.java`: one more line of output (`one crate, two labels:
  true`), and at the end the case of the title: a list of `String`, and the wrong line that
  assigns it to a `MutableList<Any>` (Java: `List<Object>`).
- `ClassVsTypeDemo.kt`: new `StringMap<V>` and the line `stock: {Gala=12}` (for "Go deeper").
  `ClassVsTypeDemoJava.java`: the comment no longer says "wrong moves", because `String narrowed =
  maybe;` compiles.
- `ReadOnlyListDemo.kt`: three lines with a `List<Nothing>` (for "Go deeper").
- `ArrayStoreDemo.java`: one more wrong line, `new List<String>[10]` (for "Go deeper").
- `ArrayStoreDemo.kt`, `ReadOnlyListDemoJava.java`: no change.
- `:generics:solutionTest` for `l03`: 11 of 11 pass. The stubs fail 11 of 11 (seven with
  `NotImplementedError`, four with `UnsupportedOperationException`), as lab step 1 says.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21,
Gradle with `--offline`; each demo one run, because no output depends on time; each wrong line was
compiled in a copy of the lab module in the scratchpad folder `w/lab`; the output is in the
scratchpad folder `w/gen-03`).

- `ClassVsTypeDemoKt`: `same runtime class:  true  (java.util.ArrayList)`, `MutableList::class ==
  List::class:  true`, `MutableList::class.java:  interface java.util.List`, `String? holds 'Gala',
  widened from String holds 'Fuji'`, `stock: {Gala=12}`. `val narrowed`: `28:26 Initializer type
  mismatch: expected 'String', actual 'String?'.` `String?::class`: `Type in a class literal cannot
  be nullable.` Java: `String narrowed = maybe;` compiles; `Class<List<String>> k = List.class`
  gives `Class<List> cannot be converted to Class<List<String>>`.
- `InvarianceDemoKt`: `one crate, two labels: true`, `the apple crate holds 2 items, and nothing
  failed yet`, `ClassCastException: class workbench.generics.l03.demo.Lemon cannot be cast to class
  workbench.generics.l03.demo.Apple (...)`, `varieties: [Gala]`. `val view`: `13:34 Initializer type
  mismatch: expected 'MutableList<Fruit>', actual 'MutableList<Apple>'.` `val anything`: `expected
  'MutableList<Any>', actual 'MutableList<String>'.` Without `@Suppress`: `w: ...:16:27 Unchecked
  cast of 'MutableList<Apple>' to 'MutableList<Fruit>'.` Java: the same four lines of output;
  `List<Apple> cannot be converted to List<Fruit>`, `List<String> cannot be converted to
  List<Object>`.
- `ArrayStoreDemo` (Java): `ArrayStoreException: workbench.generics.l03.demo.ArrayStoreDemo$Lemon`,
  `crate[0] is still Gala`. Wrong lines: `List<Apple> cannot be converted to List<Fruit>`, and
  `error: generic array creation`. Kotlin twin: `ArrayStoreException:
  workbench.generics.l03.demo.Lemon`, `crate[0] is still Gala`; `val refused`: `10:31 Initializer
  type mismatch: expected 'Array<Fruit>', actual 'Array<Apple>'.`
- `ReadOnlyListDemoKt`: `as List<Fruit>: [Apple(name=Gala)], first item is an Apple`, `weights:
  180, 150`, `no fruit: []`. Lines 1 to 4: `expected 'MutableList<Fruit>', actual
  'MutableList<Apple>'`, `expected 'Array<Any>', actual 'Array<Int>'`, `Unresolved reference 'add'
  on receiver of type 'List<Fruit>'.`, `expected 'List<Apple>', actual 'List<Fruit>'`. Java: line 1
  `List<Apple> cannot be converted to List<Fruit>`, line 2 compiles and runs, line 3 `Lemon cannot
  be converted to CAP#1`, line 4 `List<CAP#1> cannot be converted to List<Apple>`.
- `FreeLemonDemoKt` (new): `the crate: Gala, Fuji`, `the order: Gala, Fuji, Eureka`, `the crate
  still holds 2 apples`. The wrong line: `15:18 Argument type mismatch: actual type is
  'MutableList<Apple>', but 'MutableList<Fruit>' was expected.` Java: `List<Apple> cannot be
  converted to List<Fruit>`.

**Removed.**

- "Java made the other choice for arrays, back in Java 1.0" and "Java arrays said yes in 1996".
  History, with no run.
- "The guard costs a little on every store." Not measured.
- "You still meet covariant arrays from Kotlin: `Arrays.asList`, varargs and `toArray`." No demo.
- "`Array<out Any>` is the safe way to read an `Array<Int>`, which lesson 6 covers", "lesson 8 of
  this track shows why", "Lesson 10 uses `Nothing` to explain `emptyList()`". Calendar words, and
  subjects of later lessons.
- "Every Java generic type is invariant in the same way." The demos show it for `List`. The lesson
  says that a Java `List` follows the same rule.
- The words "reified" and "erased" in "Go deeper". The lesson says that an array keeps its element
  type and a list does not, and gives the javac message for `new List<String>[10]`.
- The quiz question with `Number[] nums = new Integer[2]; nums[0] = 2.5;` (now the array of the
  demo, with a lemon), and the question on `MutableList<List<String>>` (no demo; the lab test
  "nested arguments" keeps the subject).
- The recap line on the limit (`out` on your own types). It is the subject of the lesson on
  covariance.
- Step 3 of the old worked example ("check the result against the arrows of the figure"). The old
  figure is gone.
- The Kotlin warning with a lowercase first letter. Gradle prints `Unchecked cast of ...`.

**Not tested.** "Kotlin declares `List<out E>`" comes from the Kotlin documentation (linked). The
general rule that the JVM checks each store into an array of objects: the demos ran one store in
each language. The reason for `generic array creation` comes from The Java Tutorials (linked). The
drill answer is a set of lines that do not compile by design: each line is from a demo. The
messages of IntelliJ and of a different JDK or Kotlin version. The page was not built: the figures
were checked with `figshot.cjs` (0 problems, light and dark), not on the page. The minutes (60)
are an estimate.

**Video `gen03-invariance` (Manim, `videos/captions/Gen03Invariance.vtt`): spoken lines that the
lesson no longer gives.**

- "It prints: the apple crate holds 2 items, and nothing failed yet." The demo now prints one line
  before it: `one crate, two labels: true`.
- "It's the 12 in the box from lesson 1." The lesson names that lesson by its subject.
- "Every Java generic type works the same way." The lesson says it for a Java `List`.
- "The end of this lesson shows why that one is allowed" and "the next lesson is about writing
  that out yourself": calendar words that the text does not have.
- Still correct: the substitution test, one crate with two labels, the two compiler messages,
  the unchecked cast with a warning, the `ClassCastException` at a read with no cast in the source,
  the case with `String`, `Object` and 42, the word invariance, the read-only `List<Fruit>` as the
  fix, and the quick check.

### Figures, second pass

The lesson has no isometric scene in its parts now, and `brief/gen/iso/gen-03.js` is deleted.

- Part 3: isometric scene -> sequence. Reason: a write and a later read on one list with two names (question 4).
- Part 5: table -> compare. Reason: the two list types behind the same crate show why one is safe; the wrong lines are in the numbered list (question 3).
