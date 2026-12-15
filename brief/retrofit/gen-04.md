## gen-04 Covariance with out: producers

**Changed.** Four parts, as before, with the same subjects: the producer and `out` (part 1, with
the video), the positions of `T` (part 2), `List<out E>` and `? extends` in Java (part 3), `out`
is not read-only (part 4). The opening and the closing are gone. New: "Before you start", one
figure for each part (one scene and three flat ones), the analogy, the mistake, "In your work".
Part 1 has an isometric scene from the picture of the lesson, with objects of
`site/kit/things.js`: the dispenser at the back (a cabinet with one open drawer, because the kit
has no dispenser), a customer who wants fruit, and a helper with a lemon
(`brief/gen/iso/gen-04.js`). The compile error of an invariant producer is now a line that the
learner turns on (`PlainDispenser`), not an edit of the `out` word by hand. The worked example is
now a demo that runs, `MachineDemo`, with a Java twin. Each compiler message in the text is the
output of Gradle for a line that the learner can turn on in a demo. The lab has five steps in
place of six. The video stays at section index 0, with the same subject.

**Lab code** (all in `labs/generics/src/demo/.../l04/demo/`; no file in `main`, `solution` or
`test` changed).

- New: `MachineDemo.kt`, `MachineDemoJava.java` (the worked example: `Machine<out T>` with the
  split of `lastServed`, the extension `nextOr`, and two wrong lines in each language).
- `ProducerDemo.kt`: new `PlainDispenser<T>` (the same interface with no `out`), `firstGrams`, one
  more line of output, and the wrong line `println(firstGrams(plainApples))`.
- `PositionsDemo.kt`: written again. `Producer<out T>` with wrong lines 1 and 2; `Holder<out T>`
  with a private member, `map`, `holds` with `@UnsafeVariance`, and wrong lines 3, 5 and 6; wrong
  line 4 (`class Mutable<out T>(var item: T)`). It prints two lines.
- `ListOutDemo.kt`: new `firstTwo` and `countNames` (for the output of `javap`).
- `ProducerDemoJava.java`, `PositionsDemoJava.java`, `ListOutDemoJava.java`,
  `ImmutableMythDemo.kt`, `ImmutableMythDemoJava.java`: no change.
- `:generics:solutionTest` for `l04`: 9 of 9 pass. The stubs fail 8 of 9 (six with
  `NotImplementedError`, two with `expected: "Dispenser<? extends Fruit>"` and `"Tray<? extends
  Fruit>"`; `callers cannot set lastServed` passes), as lab step 1 says. With `out` on the stub
  `Dispenser`: `Dispenser.kt:17:21 Type parameter 'T' is declared as 'out' but occurs in
  'invariant' position in type 'T? (of class Dispenser<out T>)'.`, as step 2 says. With `out` on
  the stub `Tray`: it compiles, as step 4 asks the learner to predict.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21,
Gradle with `--offline`; each demo one run, because no output depends on time; each wrong line was
compiled in a copy of the lab module in the scratchpad folder `w/lab`; the output is in the
scratchpad folder `w/gen-04`).

- `ProducerDemoKt`: `apple total: 330 g`, `first from anything: a paper bag`, `first from the plain
  dispenser: Gala`. The wrong line: `47:24 Argument type mismatch: actual type is
  'PlainDispenser<Apple>', but 'PlainDispenser<Fruit>' was expected.` With `fun refill(item: T) {}`
  in `Dispenser<out T>` (the drill): `10:22 Type parameter 'T' is declared as 'out' but occurs in
  'in' position in type 'T (of interface Dispenser<out T>)'.` Java: the two first lines;
  `Dispenser<Apple> cannot be converted to Dispenser<Fruit>`.
- `PositionsDemoKt`: `Holder<String> used as Holder<Any>: Gala`, `map: 4, holds(42): false`. Line
  1: `7:23 ... occurs in 'in' position in type 'T (of interface Producer<out T>)'.` Line 2: `8:18
  ... occurs in 'invariant' position`. Line 3 (`protected`): `'in' position`. Line 4 (`var` in the
  constructor): `'invariant' position`. Line 5: `occurs in 'in' position in type '(T (of class
  Holder<out T>)) -> Unit'.` Line 6: `Cannot access 'var hidden: T': it is private/*private to
  this*/ in 'workbench.generics.l04.demo.Holder'.` Java: `produced Gala`; `String cannot be
  converted to CAP#1`.
- `ListOutDemoKt`: `totalWeight(apples) = 330`. The wrong line: `18:32 Argument type mismatch:
  actual type is 'MutableList<Apple>', but 'MutableList<Fruit>' was expected.` Java:
  `totalWeightJava(apples) = 330`, `Kotlin's totalWeight(apples) from Java = 330`; each of the two
  wrong lines: `List<Apple> cannot be converted to List<Fruit>`.
- `javap -cp generics/build/classes/kotlin/demo workbench.generics.l04.demo.ListOutDemoKt`:
  `totalWeight(java.util.List<? extends ...Fruit>)`, `totalWeightMutable(java.util.List<...Fruit>)`,
  `java.util.List<...Fruit> firstTwo(java.util.List<? extends ...Fruit>)`,
  `countNames(java.util.List<java.lang.String>)`. On `ProducerDemoKt`:
  `totalGrams(...Dispenser<? extends ...Fruit>)`.
- `ImmutableMythDemoKt`: `took Gala, 1 left`, `after clear: 0 left`, `view after removeAt: 0 left`.
  The wrong line: `20:14 Receiver type 'MutableList<out Fruit>' contains out projection which
  prohibits the use of 'fun add(element: E): Boolean'.` Java: `took Gala, 1 left`, `after clear: 0
  left, and apples has 0`; `Apple cannot be converted to CAP#1`.
- `MachineDemoKt` (new): `next: Gala, last served: Gala`, `nextOr on the empty machine: Eureka`,
  `the apple machine is empty: true`. Wrong move 1: `8:20 ... occurs in 'invariant' position in
  type 'T? (of class Machine<out T>)'.` Wrong move 2: `13:30 ... occurs in 'in' position`. Java: the
  same three lines; `Machine<Apple> cannot be converted to Machine<Fruit>`, `Lemon cannot be
  converted to CAP#1`.

**Removed.**

- The try step "delete the word `out` from `Dispenser`, and read the error". The same error is now
  one wrong line with `PlainDispenser`, so the learner does not edit a declaration by hand.
- `@JvmWildcard` and `@JvmSuppressWildcards` in "Go deeper". No demo uses them.
- "Kotlin is strict about inferred types too", with `class E<in T>` and a public `use()` whose
  inferred return type is `T?`. No demo.
- The recap line on the limit ("a type that only takes `T` in needs the opposite promise"), and
  the closing question on the bin. They are the subject of the lesson on `in`.
- "`List.contains` uses `@UnsafeVariance`", and "`plus` and `getOrElse` are extension functions
  for this reason". Signatures of the standard library that no compiler message of the lab prints.
  The lesson shows `@UnsafeVariance` on `holds` of the demo, and the extension on `nextOr`.
- "So are an iterator, a page of search results, and a Java `Supplier`." No demo. The lesson
  names the read-only `List` and the types of the demos.
- "a `ClassCastException`, far from the refill". No run has a dispenser with a slot. The lesson
  says that the lemon goes to code that expects an `Apple`.
- "`protected` and `internal` members are checked like public ones." The demo has the `protected`
  case (line 3). No demo has the `internal` case.
- "Building the object puts a `T` in, but only once, while the real type is still known." A
  reason with no run. The lesson says that a constructor parameter compiles.
- The quotation from the Kotlin documentation on immutability. The lesson shows the runs of
  `ImmutableMythDemo`.
- "Lesson 5 covers `in`", "lesson 6 covers use-site projections in Kotlin", "lesson 10 ...".
  Calendar words, and subjects of later lessons. The lesson uses `MutableList<out Fruit>` in one
  demo and says only what that run shows.
- The sixth lab step. The old steps 3 and 4 are now step 3, and the old step 1 is shorter.
- The closing line "its callers pay with copies and casts". "In your work" now says that a caller
  gets a compile error, as the wrong line of `ProducerDemo` shows.
- The hint that `ArrayDeque.removeFirst()` throws on an empty deque. No run of the lab shows it:
  the solution checks `queue.isEmpty()` first, and the hint now says that.

**Not tested.** "The Kotlin documentation gives the interface as `List<out E>`" comes from the
Kotlin documentation (linked). The rule that Kotlin writes no wildcard for a return type and for a
final type argument: `javap` showed one case of each (`firstTwo`, `countNames`), and the
documentation is linked. "No class extends `String`" is a fact of the JDK, with no run. The drill
answer is the code of `ProducerDemo` and its Java twin, which compile. The messages of IntelliJ and
of a different JDK or Kotlin version. The page was not built: the figures were checked with
`figshot.cjs` (0 problems, light and dark), not on the page. The minutes (60) are an estimate.

**Video `gen04-out` (Manim, `videos/captions/Gen04Covariance.vtt`): spoken lines that the lesson
no longer gives.**

- "Actual type is Dispenser<Apple>, but Dispenser<Fruit> was expected." In the lab, the interface
  with no `out` is `PlainDispenser`, and the message names `PlainDispenser<Apple>` and
  `PlainDispenser<Fruit>`.
- "The lesson's ProducerDemo prints: apple total, 330 grams." Still the first line. The demo now
  prints two more lines.
- "T is declared out, but occurs in an in position." The lesson gives the full message of Kotlin
  2.4.21, `Type parameter 'T' is declared as 'out' but occurs in 'in' position in type ...`, for
  `consume(item: T)` in `Producer`. The `refill` of the video is the subject of the drill.
- "Inside Dispenser<out T>, which of these two lines compiles?" The lesson has `val latest` and
  `var current` in `Producer<out T>` of `PositionsDemo`.
- "Last lesson", "the substitution test from last lesson" and "The end of this lesson shows
  that": calendar words that the text does not have.
- Still correct: the dispenser with no slot, the substitution test, `out` as a promise on the
  declaration, 180 plus 150, the lever as a return type and the slot as a parameter, the reason
  why the compiler refuses a slot, the words covariance and producer, `? extends Fruit` and the
  javac message, declaration-site and use-site variance, "out does not mean read-only", and the
  answer of the quick check (`'invariant' position`).

### Figures, second pass

The lesson has no isometric scene in its parts now, and `brief/gen/iso/gen-04.js` is deleted.

- Part 1: isometric scene -> map. Reason: the claim is the direction of two subtype arrows between four types (question 7); the pair of gen-05 part 1.

### Figures, third pass (tables in cards)

- Part 2: table in cards -> anatomy. Reason: the direction of the T through each member is the rule.
- Part 3: table in cards -> anatomy. Reason: one function has two forms of its parameter, and each caller sees one.
- Part 4: table in cards -> flow of states. Reason: the shelf loses its items, and the reader sees that it changes.
