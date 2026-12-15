## gen-07 Star projection: when you don't know the type

**Changed.** Five parts: `List<*>` (part 1, with the video), the declaration decides (part 2),
`MutableList<Any?>` or `MutableList<*>` (part 3), the raw type (part 4), check the list and then each
element (part 5). The opening and the closing are gone. New: "Before you start", one figure for each
part (one scene and four flat ones), the analogy, the mistake, "In your work". Part 1 has an isometric
scene from the picture of the lesson (`brief/gen/iso/gen-07.js`, scene `unlabeled`): a box with no label
(`parcel` with `label: false`) and two helpers. No object was missing. The lab has five steps in place
of six. The video stays at section index 0, with the same subject.

**Lab code** (all in `labs/generics/src/demo/.../l07/demo/`; no file in `main`, `solution` or `test`
changed).

- New, each with a Java twin: `RawListDemo` (part 4; `addRaw` moved here from `StarVsAnyDemoJava`, and
  `rawBox()` gives a raw list to Kotlin), `RenderDemo` (the worked example), `MoreStarsDemo` ("Go deeper").
- Changed, with the twins: `StarListDemo`, `StarRulesDemo`, `StarVsAnyDemo`, `IsCheckDemo` (an unchecked
  cast and the late `ClassCastException` are new).
- `:generics:solutionTest` for `l07`: 9 of 9 pass. The stubs fail 9 of 9, as lab step 1 says.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle
with `--offline`; one run of each demo, because no output depends on time; the wrong lines were
compiled in a copy of the lab module in the scratchpad).

- `StarListDemo`: the two names, the three weights, `first = Gala, emptied 2 names and 3 weights`.
  Messages at `26:19`, `27:19`, `28:22`. Java: also `after add(null): [null]`.
- `StarRulesDemo`: `peek(dispenser) = Gala, peek(box) = 180`, `compost: Eureka`, `same bin: true,
  someBox.item = 180`. Messages at `37:18`, `38:18`, `39:18`. Java: also `compost: null`.
- `StarVsAnyDemo`: `drawer = [pencil, 3, null, price tag]`, `countItems(varieties) = 1,
  countItems(drawer) = 4`, `a = [Gala], b = [Gala]`. Message at `25:17`; with `MutableList<*>`, at `5:14`.
- `RawListDemo`: `varieties = [Gala, 42]`, a `ClassCastException` line, `box = [Gala, 42], its first item
  as Any?: Gala`. Messages at `20:14`, `21:28` (`(MutableList<Any?>..List<*>?)`), `24:46`. With `val box:
  MutableList<*>`, `box.add(42)` stops (`16:13`).
- `IsCheckDemo`: the five lines of the lesson. Message at `27:20`. The warning without `@Suppress` at `30:27`.
- `RenderDemo`, `MoreStarsDemo`: the output of the lesson. Messages at `25:23`, `31:54`, `32:60`.
- The Kotlin and the Java answer of the drill compiled, and the Kotlin one ran.

**Facts that changed.**

- Old: a raw `List` from Java is a `List<*>` in Kotlin, and Kotlin cannot put a wrong element into it.
  Measured: its type is the range `(MutableList<Any?>..List<*>?)`, and `box.add(42)` compiles and runs.
  The repair is the type `MutableList<*>` on the variable.

**From a source, not a run.** The text says so for the declaration of `Map<out K, V>.get` (`Maps.kt`, the
sources of the Kotlin 2.4.21 standard library). The three rules of part 2 are from the messages and from
the Kotlin documentation.

**Removed.**

- "Raw types exist for code from before Java 5", and pattern matching "final since Java 16" with its
  JEP: no run, and not a subject of the lesson.
- The words of the Kotlin documentation, that a star is much like a raw type and safe.
- The remarks on class literals (`Map::class.java`, `KClass<out List<Int>>`). The lesson on class
  literals and type tokens has that subject.
- The advice to read a delivery note into a class of your own with a library.
- The calendar words, the sixth lab step and the fourth hint.

**Not tested.** The messages of IntelliJ and of a different JDK or Kotlin version. The page was not
built: the figures were checked with `figshot.cjs` (0 problems, light and dark). The minutes (60) are an
estimate. One observation that is not in the lesson: after `weights as List<Int>`, the check `weights is
List<Int>` compiles, because of the smart cast. So the wrong line of `IsCheckDemo` is before the cast.

**Video `gen07-in`: spoken lines.** No line is wrong. One difference in form: the voice says "first is
Gala, emptied 2 names and 3 weights", and the demo prints `first = Gala, ...`.

### Figures, second pass

The lesson has no isometric scene in its parts now, and `brief/gen/iso/gen-07.js` is deleted.

- Part 1: isometric scene -> anatomy. Reason: one type and its members, open or closed (question 2).

### Figures, third pass (tables in cards)

- Part 2: table in cards -> no figure. Reason: the text has a list with the same three rows; the claim sentence is in the text now.
- Part 3: table in cards -> compare. Reason: the same two lists come to two functions, and one list stops.
- Part 4: table in cards -> compare. Reason: the 42 goes three steps with a raw List and stops at the first step with List<?>.
