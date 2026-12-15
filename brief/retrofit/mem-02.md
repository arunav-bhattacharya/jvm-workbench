## mem-02 Allocation, TLABs and escape analysis

**Changed.** Four parts, as before, with the same subjects in the same order: TLABs (part 1, with the video), the
allocation counter (part 2), escape analysis (part 3), boxes, copies and strings (part 4). The opening and the closing
are gone. New: "Before you start" (mem-01), one figure for each part, a box for part 4, the analogy, "In your work",
the mistake. The worked example and the `value class` are now demos that run. The lab has five steps.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | A thread goes to the shared eden only when its own TLAB is full | system, isometric | own pieces inside one shared place (question 6 is the first "yes"). The text has only two numbers to compare, so no chart. |
| 2 | The first run costs more than the second, because it also pays for the setup | chart, bars | four numbers to compare (question 1) |
| 3 | The same `new` allocates 10 MB in round 0, and nothing from round 4 | chart, columns | a change over ten rounds (question 1) |
| 4 | A map with boxes allocates 300 times the bytes of a primitive array | chart, bars | five numbers to compare (question 1) |

Scene `tlab` (`brief/gen/iso/mem-02.js`): two workers with tables and parcels, and a wall of lockers (eden). The shortest
link on the phone shows 48 units of line. Missing object: shelves with boxes (the nearest object is `lockers`).

**Lab code** (`labs/memory/src/demo/.../l02/`; no stub, solution or test changed).

- New, with Kotlin twins: `SharedEdenDemo` (with and without TLABs), `HiddenAllocationDemo` (part 4), `LookupKeyDemo`
  (the worked example), `FileSizeDemo` (the comparison of a record and a `value class`).
- `EscapeDemo` and its twin: the argument `store`, so the learner does not edit the code.
- Solutions: 7 of 7 pass, two times, in a copy of the module with no `l07` (see `mem-01.md`). Stubs: 5 of 7 fail, and
  the two tests of the answers pass, as lab step 1 says.

**Measured** (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1, OpenJDK 25.0.5, G1, Kotlin 2.4.21; three runs of each Java
demo, one run of each twin; other work ran on the Mac at the same time).

- `TlabDemo` (`-Xmx256m`): 236 refills, `119M->1M`, the same in each run. Kotlin: 224 refills. JDK 21.0.13: 372.
- `SharedEdenDemo` (`-Xmx1g`): round 1 took 93 to 103 ms with TLABs, and 6.9 to 9.1 s with `-XX:-UseTLAB`.
- `AllocationCounterDemo`: 1,048,592; 7,456 and 0; 24,000; 100,480 to 100,720 and 48,000; -1.
- `EscapeDemo`: round 0 10.1 to 14.6 MB, the first zero in round 4, 4 and 6. Without escape analysis and with `store`: 32,000,000.
- `HiddenAllocationDemo`: the numbers of the figure, the same in three runs. Kotlin: 1,528,832 for the map.
- `LookupKeyDemo`: 769 to 632, 78 to 40, 59 to 24 (and 0 in one of three runs). `FileSizeDemo`: 480,024 and 0.

**From a source, and not from a run** (source code of JDK 25). The steps of the fast path, the limit of 64 elements, the
removal of locks, the limit of half a region (the lesson mem-04 measures it), `refill waste` in "Go deeper".

**Facts that changed.** 196 refills of 98 MB became 236 of 118 MB. The first zero moved from round 3 to round 4 or 6.
The old text gave 1,539,040 bytes for the map in both languages: Java has 1,209,912. The record key was 0 after C2:
now 24 in two runs of three, so the text gives both numbers.

**Removed.** `windowed` and `zip` in the list of usual lines: no demo line (the lab has `windowed`). The exercise about
280 KB before the lab: the demo gives the number (560,256 bytes for 20,000 values).

**Not tested.** Linux. "In your work" is advice. The minutes (55) are an estimate. The page was not built.

**Video (`videos/captions/Mem02Tlab.vtt`, section 0): spoken lines that give a different number now.**

- 33 "the thread had used about 98 MB in 196 refills": now 118 MB in 236. The size of a TLAB (500 KB) is the same.
- 34 "roughly 12,500 arrays per trip", 36 "Twelve and a half thousand boxes": now 13,000.
- 58 to 61 "Round 0: about 3.3 million bytes. Round 1: 1.6 million. Round 2: 262 thousand. Round 3: zero.": now 10.1
  million, 8.9 million, 262 thousand, 262 thousand, and zero from round 4. The video says "one JDK 25 run", so it is not false.
