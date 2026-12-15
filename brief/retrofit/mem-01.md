## mem-01 Where objects live: heap, stacks, metaspace and object headers

**Changed.** Four parts, as before, with the same subjects in the same order: the memory areas (part 1), the layout of
an object (part 2, with the video), compressed references (part 3), compact headers (part 4). The opening, the closing
and the aside are gone. The aside (code that reads fields with `Unsafe`) is now in part 4. New: "Before you start"
(vt-02, conc-03), one figure for each part, the analogy, "In your work", the mistake. The lab has five steps.

**Figures.** No isometric scene: in no part is question 6 the first "yes".

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | `-Xmx256m` limits only the first bar, and 161 of the 417 MB are outside it | chart, bars | six sizes to compare (question 1, before "have a place") |
| 2 | The JVM puts `width` directly after the header, and the object ends at byte 40 | anatomy | one object and its parts (question 2) |
| 3 | One more GB of largest heap makes the same list 24% larger | chart, bars | four sizes to compare (question 1) |
| 4 | The compact header makes a `Long` 8 bytes smaller, and an `Integer` keeps its size | compare | the same objects with two headers (question 3). The sizes are in the table of the text. |

**Lab code** (`labs/memory/.../l01/`).

- **Wrong before, on a Mac:** `LayoutDemo`, its Kotlin twin and `ObjectSizeTest` did not end. JOL 0.17 attaches a
  debugger (the Serviceability Agent) to its own JVM, and macOS stops the process (state `T`). Seen in 4 of 4 runs. The
  three files now set `jol.skipHotspotSAAttach` to `true`. The sizes are the same. No stub and no solution changed.
- New, with Kotlin twins: `ProcessMemoryDemo` (NMT of a child JVM), `MapFootprintDemo` (the worked example),
  `MarkWordDemo` ("Go deeper").
- Solutions: 8 of 8 pass, in a copy of the module with no `l07`. In the repository, `:memory:solutionTest` does not
  compile: `l07/UploadCache.java` (solution) has `removeEldestEntry(Map.Entry<String, Entry>)`, and `Entry` is
  `Map.Entry` there. That unit is not part of this redo, so it did not change.
- Stubs: 8 of 8 fail with `UnsupportedOperationException`, as lab step 1 says.

**Measured** (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1, OpenJDK 25.0.5, G1, Kotlin 2.4.21; with the Gradle commands).

- `ProcessMemoryDemo`, three runs: total 417.0, 416.9, 418.1 MB; heap 256, direct 64, GC 58, class archive 13.6,
  code 7.9 to 8.0, stacks 4.5. The Kotlin twin: 417.1 MB.
- `LayoutDemo` with default flags, `-Xmx31g`, `-Xmx32g`, `-Xmx40g`, `-XX:-UseCompressedOops`,
  `-XX:ObjectAlignmentInBytes=16`, `-XX:+UseCompactObjectHeaders`: each number of the text.
- `MapFootprintDemo`: 144.4 and 96.4 bytes for each entry; with compact headers 120.4 and 72.4. `MarkWordDemo`: 2 runs.
- JDK 21.0.13: the default layout is the same, and the flag for compact headers stops the JVM.
- `Arena.allocate`: `labs/memory/jdk25/ArenaDemo.java`, 32 MB in the area `Other`.

**From a source, and not from a run.** The default of `UseCompactObjectHeaders` in JDK 24, 26 and 27 (`globals.hpp` of
each release). "4 bytes for each object on average", and the stack of 1 MB on Linux x64 (manual of JDK 25). The 22 bits
of the class and the 4 bits of the age (`markWord.hpp`). JEP 519 is only a link: the site gave no page to the tool.

**Facts that changed.** The process: 388 MB became 417 MB, because the heap of this run was 256 MB and not 216. The
stack is 2 MB on this Mac. The largest heap by default was 8,192 MB.

**Removed.** The bit layout of the mark word on JDK 21, and the bits for Valhalla: too deep for this lesson. The printout
of JOL: the figure of part 2 shows it. "The same objects grow by about a fifth": now the measured 24% of one list.

**Not tested.** Linux. "In your work" is advice. The minutes (55) are an estimate. The page was not built.

**Video (`videos/captions/Mem01ObjectLayout.vtt`, section 1): spoken lines that are now wrong.** None. Each number of the
video is also a result of the new runs.
