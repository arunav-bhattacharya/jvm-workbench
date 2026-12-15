## pat-06 Composite, Bridge and Flyweight

**Changed.** Six parts in place of four. The old part 1 had two concepts, so the copy of the list is now part 2. The old
part 3 is now two parts: the shared objects of the JDK (part 4) and a pool with threads (part 5). Composite is part 1 (with
the video), Bridge is part 3, and the shared box with its orders is part 6. The opening and the closing are gone. New:
"Before you start" (pat-02, pat-04, conc-11), a figure for each part, the analogy, "In your work", the mistake, boxes for
parts 5 and 6. The video stays at section index 0.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The big box adds three answers, and one of them comes from a box | Anatomy, flat | Question 2: one box and its parts. Question 1 is "no": the reader adds the numbers and does not compare them. |
| 2 | With no copy, champagne goes into a box that is already sold | Compare, flat | Question 3: the same box with and without the copy. |
| 3 | A third channel costs two classes for the pairs, and one with a bridge | Compare, flat | Question 3: the same notices with two plans. Two numbers only, so no chart. |
| 4 | With 127, two variables point to one object, and with 128 to two | Compare, flat | Question 3: the same two lines of code with two values. |
| 5 | Two threads look before one of them puts, so each one builds an object | Sequence, flat | Question 4: two threads take turns on one pool, and the order makes the error. |
| 6 | Two orders point at one box, and the names are outside it | System, isometric | Question 6: the text is about what is inside the shared object and what is outside it. No turns, no stages, no second version. |

Scene `shared` (`brief/gen/iso/pat-06.js`): a box on a table, and two order slips. Shortest phone link: 76 units, with no mark.

**Lab code** (all in `labs/patterns/src/demo/.../l06/`; no file in `main`, `solution` or `test` changed).

- New, with Kotlin twins: `PoolRace` (get and put against `computeIfAbsent`), `SharedBoxDemo` (the name in the box and
  in the order), `NoticeSplit` (the worked example, which had no code in the labs).
- `:patterns:solutionTest` for `l06`: 8 of 8 pass. The stubs fail 8 of 8. With only `Goods.kt` written (in a copy),
  5 of 8 pass, as lab step 3 says.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with
`--offline`). Only `PoolRace` changes from run to run. The changes of the boxes ran in a copy of the lab module.

- `CompositeDemo`: 1000 and 2000 cents; with champagne after the copy is gone; two errors for a third type.
- A box 1,000 levels deep gets a price, and 100,000 levels give `StackOverflowError`.
- `BridgeDemo`: four lines, and six with a postcard.
- `FlyweightDemo`: five lines; `instances built: 2` without the pool. `Long` 2,500 from two maps gives `false`, and 100 gives
  `true`. With `-XX:AutoBoxCacheMax=2000`, 1000 is shared.
- `PoolRace`, 1,000 codes: 1,001 to 1,012 objects in eight runs with eight threads, 1,001 to 1,013 in six runs with two
  threads, and 1,000 each time with `computeIfAbsent`.
- `SharedBoxDemo`: `Ben, Ben`, then `Ana 1000, Ben 2000`.
- A private canonical constructor of a record does not compile. `copy()` of a Kotlin data class with a private
  constructor works, with a warning. `===` on `Long?` gives a warning.

**Facts that changed.** None is wrong. New: the extra objects of the pool are few (1 to 13 of 1,000), so a short test can miss them.

**From a source, and not from a run.** "Always cache values in the range -128 to 127" and "may cache other values"
(`Integer.java` of JDK 25). One object for each currency (`Currency.java`; the demo shows it for EUR).

**Removed.** The history of Composite in *Design Patterns* (`Component` with `add` and `remove`): no source that I can read. The
string deduplication of G1: no run, and not a subject of the title. The Java lines with two maps of grams are now one sentence.

**Not tested.** The page was not built: the figures were checked with `figshot.cjs` (0 problems, light and dark).
The minutes (65) are an estimate.

**Video (`videos/captions/Pat06Composite.vtt`): spoken lines that are now wrong.** None. All its numbers are still in
`CompositeDemo`. The champagne scene now belongs to part 2, but the video stays at part 1.
