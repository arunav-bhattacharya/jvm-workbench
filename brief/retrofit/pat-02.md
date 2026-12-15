## pat-02 Factory Method and Abstract Factory

**Changed.** Five parts in place of four: static factories (part 1), the pattern Factory Method with a
subclass and with a function (part 2, with the video), the `switch` with no `default` (part 3, it was the
second half of the old part 2), Kotlin factories and sealed results (part 4), Abstract Factory (part 5). The
opening, the closing and the aside are gone. New: "Before you start" (pat-01, fp-03), one figure for each
part, the analogy, "In your work", the mistake. Part 2 has an isometric scene (`brief/gen/iso/pat-02.js`,
scene `bakery`): a baker behind a counter, a customer, and a table with a loaf. The figure of the old part 4
(one family with two products) is now a table of references and trackers. The picture of the furniture maker
is gone, because the lesson keeps one picture. The video stays at section index 1. It also shows the
`switch`, which is now in part 3.

**Lab code** (all in `labs/patterns/src/demo/.../l02/`; no file in `main`, `solution` or `test` changed).

- New, with Kotlin twins: `CourierFamilies` (part 5 had no demo), `DeliveryFactories` (the worked example).
- `MessengerFactory` and its twin: the form with a subclass, and one line of output for it.
- `CompanionFactories` and its twin: the classes behind `Job()` and `MutableStateFlow(0)`.
- `:patterns:solutionTest` for `l02`: 9 of 9 pass. The stubs fail 9 of 9 with `NotImplementedError`, as lab
  step 1 says.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with
`--offline`; no output depends on time). The changes of the boxes and the two answers of the drill ran in a
copy of the lab module.

- `FactoriesInTheJdk`: `List12`, `ListN`, `RegularEnumSet` (7), `JumboEnumSet` (171). Kotlin `listOf`:
  `EmptyList`, `SingletonList`, `Arrays$ArrayList`.
- `PIGEON`: `MessengerFactory.java:14: error: ...` and `MessengerFactory.kt:12:41 ...`. With a last branch:
  `PIGEON -> fake: nothing sent`.
- `Closed`: the two messages of the box. With the branch, the program runs.
- A third method in the interface of the courier services: 2 errors in Java and in Kotlin. A new courier: 1.
- Two constructors with one `long`: `constructor Probe(long) is already defined`. A field of the type
  `RegularEnumSet`: `cannot find symbol`.

**Facts that changed.** `Character.UnicodeScript` has 171 constants on JDK 25 (the old text: 164 on JDK 21).

**From a source, and not from a run.** The limit of 64 constants (the source of `EnumSet`, JDK 25);
`DriverManager` and `ServiceLoader` (the source of JDK 25, and "Go deeper" says "Not measured"); the name of a
factory function (Kotlin coding conventions); `@Bean` (Spring documentation).

**Removed.** "Effective Java, item 1", and its list of names (`getType`, `newType`): no source was read. The
module words `provides` and `uses`: no run. `@Produces` of Quarkus. `@JvmOverloads`: the lesson on Builder has it.

**Not tested.** Spring. The page was not built: the figures were checked with `figshot.cjs` (0 problems, light
and dark). The minutes (65) are an estimate.

**Video (`videos/captions/Pat02Factory.vtt`): spoken lines that are now wrong.** None. Lines 36 to 38 say that
the demo prints `test notices -> fake: nothing sent`, and it does. The demo now prints one more line before it.
"Forty times a day" (line 16) is a joke of the video, and the lesson does not give it.

### Figures, second pass

The lesson has no isometric scene now, and `brief/gen/iso/pat-02.js` is deleted.

- Part 2: isometric scene -> compare. Reason: the same job with a subclass and with a function (question 3).

### Figures, third pass: tables in cards

- Part 1: table of classes -> flow. Reason: one question about the input picks the class (question 5).
- Part 3: table -> compare. Reason: the branch of `PIGEON` stops, or it goes to the fake messenger (question 3).
- Part 4: table of results -> flow. Reason: a text goes through two questions, and each way out is a result (question 5).
- Part 5: table of answers -> compare. Reason: the reference stays in one company, or it goes to the other one (question 3).
