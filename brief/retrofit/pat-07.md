## pat-07 Strategy and Template Method

**Changed.** Six parts in place of four. The old part 2 had two concepts: pin the old code (part 2), and select a map or a
`switch` (part 3). The old part 3 had two also: the plan itself (part 4), and the hook in a constructor (part 5). Strategy
is part 1 (with the video), and execute around is part 6. The opening and the closing are gone. New: "Before you start"
(fp-02, pat-02, pat-05), a figure for each part, the analogy, "In your work", the mistake, boxes for parts 2, 4 and 6. The
worked example and the compare block are now demos that run. The video stays at section index 0.

**Figures.** No part has an isometric scene: question 6 is never the first "yes", and no part is about a place.

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The second rule decides only between equal prices | Compare, flat | Question 3: the same three offers with two rules. Question 1 is "no": the reader compares the order and not the sizes of the numbers. |
| 2 | One division in place of two costs the customer one cent more | Compare, flat | Question 3: the same price, old code and short code. Two numbers only, so no chart. |
| 3 | The switch fails in the build, and the map fails at the first customer | Compare, flat | Question 3: the same change in two versions of the code. |
| 4 | The base class has the steps, and the subclass fills one blank | Flow, flat | Question 5: one call goes through three steps. The text has one version and no turns. |
| 5 | The base class asks for the name before the subclass has it | Sequence, flat | Question 4: two parts of one object call each other, and the order makes the error. |
| 6 | The steps stay the same, and a lambda replaces the subclass | Compare, flat | Question 3: the same steps in two forms. |

**Lab code** (all in `labs/patterns/src/demo/.../l07/`; no file in `main`, `solution` or `test` changed).

- New, with Kotlin twins: `PinDemo` (old price code against two new versions), `TemplateDemo` (two subclasses, and a list
  from `AbstractList`), `AroundDemo` (log and attempts around a library), `BackoffDemo` (the worked example).
- `:patterns:solutionTest` for `l07`: 8 of 8 pass. The stubs fail 8 of 8. With only `DeliveryPrices.java` written (in a
  copy), 5 of 8 pass, as lab step 3 says.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with
`--offline`). All outputs are the same in each run. The changes of the boxes ran in a copy of the lab module.

- `StrategyDemo`: three orders, and three more with Gull Express.
- A comparator that counts its calls: the sort of 0 to 99 starts with 52, 78, 82, 3, with no exception (Java).
- `PinDemo`: 1 of 30 parcels is different (238 and 239), 0 with 1,000 g in place of 999 g, and 2,550 of 30,006 with each
  weight from 0 to 5,000 g.
- `RouterDemo` with `DRONE`: the two build errors, and the two exceptions of the map.
- `TemplateDemo`: the log lines, and the two build errors for a second `execute`.
- `TemplateHookDemo`: `via null` in the two languages, with no warning from kotlinc. Correct after the repair. With the
  field set before `super()`, Java 25 gives `booking via Pedal Post`, and `-source 21` refuses it.
- `AroundDemo`: one start line with the log outside, and two with the log inside. `javap` shows that `bookOrNull` in Kotlin
  makes no function object.
- `BackoffDemo`: 27 of 27 waits are the same.

**Facts that changed.** None is wrong. The old lesson did not run the worked example, and now it runs.

**From a source, and not from a run.** The rule for open members in a constructor, `noinline` and `crossinline` (Kotlin
documentation). The stable sort and `get` with `size` for an `AbstractList` also have a run.

**Removed.** The year of the book *Design Patterns*, and Michael Feathers as the source of "characterization test": no source
that I can read. The thread-pool and `groupingBy` examples are now one sentence each. "Two threads corrupt each other" is
now a measured sort with one thread. `sortedWith`, `maxByOrNull`, `partition` as strategies: this is in fp-04. An inline
block that calls a suspend function: no run.

**Not tested.** The page was not built: the figures were checked with `figshot.cjs` (0 problems, light and dark).
The minutes (70) are an estimate.

**Video (`videos/captions/Pat07Strategy.vtt`): spoken lines that are now wrong.** None. Its offers, orders and the fourth
courier are still in `StrategyDemo` and in the first box.
