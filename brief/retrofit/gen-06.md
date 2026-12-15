## gen-06 Use-site variance: type projections

**Changed.** Five parts: projection (part 1, with the video), the out-projection (part 2), the
in-projection (part 3), the mapping to `? extends` and `? super` (part 4), declare or project (part 5).
The opening and the closing are gone. New: "Before you start", one figure for each part (one scene and
four flat ones), the analogy, the mistake, "In your work". Part 1 has an isometric scene from the
picture of the lesson (`brief/gen/iso/gen-06.js`, scene `crate`): a crate at the back, a helper who only
takes and a helper who only puts. Missing object in `site/kit/things.js`: an open crate of fruit. The
scene uses `parcel`. The lab has five steps in place of six. The video stays at section index 0, with
the same subject.

**Lab code** (all in `labs/generics/src/demo/.../l06/demo/`; no file in `main`, `solution` or `test`
changed).

- New, each with a Java twin: `MappingDemo` (part 4; `Collections.fill` moved here from
  `WriteViewDemo`), `UnpackDemo` (the worked example), `CaptureDemo` ("Go deeper").
- Changed, with the twins: `ArrayCopyDemo` (`copyPlain`, an array of lemons, three wrong lines),
  `ReadViewDemo` (`clear()` through the view, four lines), `WriteViewDemo`, `ChooseDemo` (five lines).
- `:generics:solutionTest` for `l06`: 7 of 7 pass. The stubs fail 7 of 7, as lab step 1 says. With
  `List<out Number>` in `sumAll`, the warning of lab step 3 comes at `31:26`.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle
with `--offline`; one run of each demo, because no output depends on time; the wrong lines were
compiled in a copy of the lab module in the scratchpad).

- `ArrayCopyDemo`: `window: Gala, Fuji`. `31:15 ... actual type is 'Array<Apple>', but 'Array<Fruit>'
  was expected.` `20:15 Receiver type 'Array<out Fruit>' contains out projection which prohibits the use
  of 'fun set(index: Int, value: T): Unit'.` `34:21 ... 'Array<Lemon>', but 'Array<Fruit>' ...`. Java:
  `window: [Gala, Fuji]`, `ArrayStoreException: workbench.generics.l06.demo.Apple`.
- `ReadViewDemo`: `apples: 330 g, lemons: 120 g`, `after removeAt through the view: [Fuji]`, `after
  clear through the view: []`. Messages at `7:15`, `8:22`, `24:36`; the redundant warning at line 29.
- `WriteViewDemo`: `apples = [Fuji, Gala], fruit = [Eureka, Gala, Gala], anything = [a paper bag, Gala,
  Gala]`. Messages at `7:27`, `22:13`. With a plain `MutableList<Apple>`, two calls stop (`16:13`, `17:13`).
- `MappingDemo`: `after copy: [Gala, Fuji, Eureka]`, `after fill: [Fuji, Fuji, Fuji]`. Messages at
  `16:30`, `19:29`. Java: `totalGrams from Java: 330`, `first is Eureka`, `fruit = [Eureka, Gala]`.
- `ChooseDemo`: `Gala Fuji`. Messages at `11:74`, `29:30`, `34:29`, `35:6`; the warning at `33:27`.
- `UnpackDemo`: `unpacked 330 g`, `floor = [Eureka, Gala, Fuji], delivery = []`. Message at `30:27`.
- `CaptureDemo`: `after swap: [Fuji, Gala]`, `after view[0] = view[1]: [Gala, Gala]`,
  `ArrayStoreException: java.lang.Integer`. Messages at `22:15`, `25:35`.
- `javap`: `totalGrams(List<? extends Fruit>)`, `restock(List<? super Apple>, int)`,
  `plainArray(Fruit[])`, `outArray(Fruit[])`, `inArray(Object[])`.
- The Kotlin and the Java answer of the drill compiled, and the Kotlin one ran (`[x, 1, 2, 7, 7]`).

**Facts that changed.**

- A new fact: `view[0] = view[1]` on a `MutableList<out Fruit>` compiles in Kotlin 2.4.21, because the
  value has the captured type of the same list. `javac` refuses the same line. So "nothing goes in
  through `out`" is now "no new value goes in".

**From a source, not a run.** The text says so for the raw list in `Collections.swap` (`src.zip` of
OpenJDK 25.0.5). The signatures of `Collections.copy` and `Collections.fill` are from the same file; the
two methods are in a run.

**Removed.**

- "Every Java array has been covariant since Java 1.0": no source was read for the version.
- "The JDK has hundreds of wildcards" and "Forget one, and your own tests still pass": no measurement.
- The remark on `List<*>` and raw types in the quiz. The lesson on star projection has that subject.
- The attribution of the copy example to the Kotlin documentation.
- The calendar words ("two lessons ago", "the next lesson").

**Not tested.** The messages of IntelliJ and of a different JDK or Kotlin version. The page was not
built: the figures were checked with `figshot.cjs` (0 problems, light and dark). The minutes (60) are an
estimate.

**Video `gen06-in`: spoken lines that the lesson no longer gives.**

- "Actual type is Array<Lemon?>, but Array<Fruit> was expected." The demo now has an `Array<Lemon>`, and
  the message says `Array<Lemon>`.
- "Every Java array has been covariant since Java 1.0." The lesson does not give the version.
- "Two lessons ago": a calendar word.
- "That's the next part of this lesson" (about the in-view). The in-view is part 3. Part 2 is the out-view.
- Still correct: the first message (`Array<Apple>`), `window: Gala, Fuji`, the message for `set`,
  `ArrayStoreException`, `clear` through the view, the redundant warning, and the quick check.

### Figures, second pass

The lesson has no isometric scene in its parts now, and `brief/gen/iso/gen-06.js` is deleted.

- Part 1: isometric scene -> compare. Reason: the first draft and the version with `out`, with the same call (question 3).

### Figures, third pass (tables in cards)

- Part 2: table in cards -> flow. Reason: two crates can be behind one parameter, and this is the cause of the closed add.
