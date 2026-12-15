## pat-01 Patterns in a modern language, and Singleton

**Changed.** Five parts in place of four: what a pattern is (part 1), the race of the null check (part 2,
with the video), `enum`, `object` and the holder (part 3), double-checked locking and `by lazy` (part 4),
the instance that you pass in (part 5). The old part 2 had the race and the three Java forms, and the old
part 3 had `object` and `lazy`. The opening, the closing and the aside are gone. New: "Before you start"
(conc-03, jmm-05), one figure for each part, the analogy, "In your work", the mistake. Part 3 has an
isometric scene (`brief/gen/iso/pat-01.js`, scene `holder`): a door at the back, two clerks, and a book for
the price list. The worked example is now a demo that runs. The video stays at section index 1. It also
shows the holder, double-checked locking and the instance that you pass in, which are now in parts 3 to 5.

**Lab code** (all in `labs/patterns/src/demo/.../l01/`; no file in `main`, `solution` or `test` changed).

- New, with Kotlin twins: `FirstUse` (the moment of the build for each form), `SecondInstance` (reflection
  and serialization), `PassItIn` (two tests and one global list), `DeliveryChargeDemo` (the worked example).
- `LazyRaceDemo` and its twin: the argument `fast` (a load of 0 ms, 1,000 rounds).
- `LazyModes` and its twin: a load that fails at the first read.
- `:patterns:solutionTest` for `l01`: 10 of 10 pass, in three runs. The stubs fail 7 of 10, as lab step 1
  says. With only `Contention` written (in a copy), 3 of 10 fail, as lab step 3 says.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with
`--offline`). Java and Kotlin gave the same results.

- `LazyRaceDemo`: 8 runs of the constructor and 8 objects, the holder 1 and 1, in four runs. With `fast`:
  130, 141 and 176 wrong rounds of 1,000 (Kotlin: 134, 148, 181).
- `LazyModes`, three runs: `SYNCHRONIZED` 1 and 1, `PUBLICATION` 8 and 1. The added line `NONE`: 8 runs,
  6 to 8 objects. After a failed load: 2 runs, the value 450.
- `FirstUse`, `SecondInstance`, `PassItIn`: the lines of the lesson. `DeliveryChargeDemo`: 600, 750, 400, and
  1 read of the file, in three runs.
- `javap -p` of the Kotlin `object`: a private constructor and `public static final OrderNumbers INSTANCE`.
- A Java call of a companion function with no `@JvmStatic`: `cannot find symbol`. With it, the call compiles.
- The two answers of the drill, and the edit of the box in part 5, ran in a copy of the lab module.

**Facts that changed.**

- Old: `NONE` gives 8 objects. Measured: 6 to 8.
- Old: with no sleep, three runs gave 1 constructor run, and the gap is "a few microseconds". Now: 130 to
  181 wrong rounds of 1,000. The size of the gap is not measured.
- Old: "a companion object is initialized when its class is loaded". Now measured: its `val` is built at the
  first call of a companion function.
- Old: an enum is made "at startup". Measured: at the first use of the enum.

**From a source, and not from a run.** The 23 patterns, 1994, C++ and Smalltalk (Wikipedia); "the preferred
approach" (the comment in the source code of *Effective Java*); one instance of `Runtime` (its
documentation); `StableValue` and `LazyConstant` (JEP 502, 526, 531, and the text says "Not measured");
Visitor (the design note). The half-built tables come from the runs of jmm-05.

**Removed.** The list of patterns with State, Visitor, Builder, Proxy, Composite, Bridge, Mediator and
Flyweight by name: each has its own lesson in this track. `readResolve()`: no run. The table text on
"cheap, pure computations". The order "in which I reach for them".

**Not tested.** Spring and Quarkus ("In your work", part 5). The page was not built: the figures were checked
with `figshot.cjs` (0 problems, light and dark). The minutes (65) are an estimate.

**Video (`videos/captions/Pat01Singleton.vtt`): spoken lines that are now wrong.**

- Lines 93 and 96: "run the racy version three times, and it prints: constructor ran 1 time" and "shrank to a
  few microseconds". The box now uses the argument `fast`, and the result is a number of wrong rounds.
- The town hall is the picture of the video. The lesson has a room with one door, and names the town hall in part 2.

### Figures, second pass

The lesson has no isometric scene now, and `brief/gen/iso/pat-01.js` is deleted.

- Part 3: isometric scene -> sequence, in the form of the race figure. Reason: two threads take turns on one class (question 4).
- Part 4: chart -> flow. Reason: no figure showed the two checks of double-checked locking; the three rows of the chart are in the table (question 5).

### Figures, third pass: tables in cards

- Part 1: table of four patterns -> compare of 127 and 128. Reason: the list in the text has the forms; two variables point to one object or to two (question 3).
- Part 2: table of steps -> sequence. Reason: two threads take turns on one field (question 4).
- Part 3: table of steps -> sequence. Reason: thread B waits for the class that thread A started (question 4).
- Part 5: table of results -> compare. Reason: two tests use one price list or two (question 3).
