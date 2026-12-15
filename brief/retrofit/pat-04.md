## pat-04 Adapter and Facade

**Changed.** Four parts, with the same subjects and the same order as before: the adapter (part 1, with the
video), the function as an adapter (part 2), the facade (part 3), ports and adapters (part 4). The opening, the
closing and the aside are gone. New: "Before you start" (pat-02, pat-01), one figure for each part, the analogy,
"In your work", the mistake, a demo and a box for part 4. Part 3 has an isometric scene
(`brief/gen/iso/pat-04.js`, scene `reception`): a desk with a clerk, a guest, a stove, a car and a telephone. The
table with five patterns is now a list with four patterns in "Go deeper". The comparison is now the function
of part 2. The video stays at section index 0.

**Lab code** (all in `labs/patterns/src/demo/.../l04/`; no file in `main`, `solution` or `test` changed).

- New, with Kotlin twins: `PortsDemo` (one desk, two programs, one lambda), `DistanceDemo` (the worked example,
  which had no code in the labs).
- `:patterns:solutionTest` for `l04`: 10 of 10 pass. The stubs fail 10 of 10 with
  `UnsupportedOperationException`, as lab step 1 says. With only the adapter written (in a copy), 5 of 10 pass,
  as lab step 2 says.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with
`--offline`; no output depends on time). The changes of the boxes and the two answers of the drill ran in a
copy of the lab module.

- `XmlAdapterDemo`: the three lines. With no `catch`: the `javac` error of the box, and in Kotlin
  `caller sees IOException: courier office closed: 503`.
- `ExtensionAdapters`: 2500, 680 and 10000 grams, 227 for half a pound, and `unknown unit OZ`. `javap` shows
  `public static final Product toProduct(SupplierItem)`.
- `FrontDeskDemo`: `still reserved: [flour]`, and `[flour, sugar]` with no `catch`.
  `illegal record component name notify`.
- `PortsDemo`: seven lines, the same in the two languages. A fourth type of answer stops the build in the desk.
- `DistanceDemo`: 410, no price, 400.
- `Arrays.asList` in `jshell`: the array changes, and `add` throws `UnsupportedOperationException`.

**Facts that changed.** None.

**From a source, and not from a run.** Alistair Cockburn and the name hexagonal architecture (his page). Eric
Evans and the anti-corruption layer (Azure Architecture Center). The word "bridge" for `InputStreamReader`
(Java API).

**Removed.** The status messages of the courier (the old comparison): the code was not in the labs. The pool of
20 connections and the courier with 120 ms: no run and no source. The class adapter, the delegation with `by`
(pat-05 has it) and `Collections.enumeration`: not necessary here. Bridge in the list of patterns: pat-06 has it.

**Not tested.** The page was not built: the figures were checked with `figshot.cjs` (0 problems, light and dark).
The minutes (55) are an estimate.

**Video (`videos/captions/Pat04Adapter.vtt`): spoken lines that are now wrong.** None. The demo still prints the
three lines that the video reads.

### Figures, second pass

- Part 4: compare -> isometric scene `ports`. Reason: the desk is in the middle and the adapters are at the edge, so the parts have a place (question 6).

### Figures, third pass: tables in cards

- Part 1: table -> sequence. Reason: the shop, the adapter and the library talk in turns (question 4).
- Part 2: table -> flow of the fields. Reason: the quantity and the unit become one field; the three products are in the output block (question 5).
