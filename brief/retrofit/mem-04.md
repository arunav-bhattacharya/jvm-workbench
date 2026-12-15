## mem-04 How garbage collectors work: generations and G1

**Changed.** Five parts, as before, with the same subjects in the same order, so the two videos stay at part 1 (section 0)
and part 4 (section 3). The opening and the closing are gone. New: "Before you start" (mem-02, mem-03), a box for part 3,
the analogy, "In your work", the mistake. Three claims that had no run are now measured: the cost of survivors, the cards
that a young collection reads, and what helps against evacuation failures. The lab has five steps.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The same 2.9 MB moves at each collection, and ends in the old generation | flow | one group of objects goes through stages (question 5). The number is the same in each stage, so there is nothing to compare. |
| 2 | The pause follows the bytes that stay alive, and not the garbage | chart, bars | four numbers (question 1) |
| 3 | A young collection reads only the cards that your code marked | chart, bars | three numbers (question 1). The accent is on the number, because its bar is too short. |
| 4 | A photo of 3 MiB takes four regions, and the last one is almost empty | system, isometric | regions have a place, and the photo is in four of them (question 6 is the first "yes") |
| 5 | G1 marks while your program runs, and cleans the old regions in later pauses | flow | one cycle goes through five stages (question 5) |

Scene `regions` (`brief/gen/iso/mem-04.js`): one floor with 16 regions (`O.box`), and no links. Missing object: a floor
with marked areas. A plain block was the last choice.

**Lab code** (`labs/memory/src/demo/.../l04/`; no stub, solution or test changed).

- New, with Kotlin twins: `SurvivorCostDemo`, `CardScanDemo`, `StoreUploadDemo` (the comparison).
- `G1CycleDemo` and its twin: the arguments `log` (the first 80 lines) and `room` (four settings). With no argument, it
  does the same as before.
- Solutions: 15 of 15 pass, two times, in a copy of the module with no `l07` (see `mem-01.md`). Stubs: 14 of 15 fail, as
  lab step 1 says. The change of the box in part 4 (16 bytes less) was run in the copy: `36->0`.

**Measured** (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1, OpenJDK 25.0.5, G1, Kotlin 2.4.21; each Java demo three
times or more, each twin one time; other work ran on the Mac at the same time).

- `GenerationsDemo` (`-Xmx256m`): 2,912,864 bytes at age 1, 2,911,128 at ages 2 and 3, threshold 2 at GC(3), old 2->12.
- `SurvivorCostDemo` (`-Xmx3g -Xmn600m`): 2.9 to 3.7, 10.3 to 12.1, 27.0 to 30.6, 57.1 to 91.8 ms for 5, 50, 100, 200 MB.
- `SafepointDemo`: 3.3 to 8.7 microseconds to stop, 1.9 to 12.7 ms for the collection.
- `CardScanDemo`: 267, 277, 10,267 cards in each run. Kotlin: 391, 401, 10,391.
- `HumongousDemo` (`-Xmx1g`): 48->0. Region size from `-Xlog:gc+init`: 1 MB (1g, 2g), 4 MB (8g), 32 MB (40g).
- `G1CycleDemo` (four runs): 36 to 42 cycles, 42 to 52 mixed, 68 to 84 failures, 0 to 2 full GCs. `room` (three runs):
  75 to 87, 73 to 82 (goal 20 ms), 18 to 23 (512 MB), 0 (1 GB).
- `StoreUploadDemo`: 3,147,112 and 1,032 bytes. Kotlin: 6,301,336 and 9,112.
- The log in "Go deeper" is from a direct run of the service of `GenerationsDemo` with `-Xlog:gc*`, one time.

**From a source, and not from a run** (source code of JDK 25; for the default collector, JDK 27). The barrier for the
marking, 45%, 85%, 5% and 8 pauses, the default goal of 200 ms, the rule for the region size, G1 as the default.

**Facts that changed.** The numbers of the old runs (4 cores, 3.4 GB default heap): 106M->8M is now 161M->20M, 1.75 MB is
2.9 MB, 28 humongous regions are 48, "2 to 10 old regions" is 2 to 12. "A heap of two to three times the live data" is
gone: with the same cache, 512 MB still had failures, and 1 GB had none.

**Removed.** The code of a recursive mark and sweep (the lab writes it, with no recursion). JEP 522 (openjdk.org gives 403
to a program). The text of the failure line in JDK 21.

**Not tested.** Linux. JDK 21. `-XX:G1HeapRegionSize`. The minutes (70) are an estimate. The page was not built.

**Videos: spoken lines that give a different number now.** The videos say "in one JDK 25 run", so they are not false.

- `Mem04Generations.vtt` 18 and 19 "106 MB before, 8 MB after, 98 of the 106 were garbage": now 161, 20 and 141.
- `Mem04Generations.vtt` 38, 41 "1,755,920 bytes are age 1", "1,754,832 bytes are age 2": now 2,912,864 and 2,911,128.
- `Mem04Generations.vtt` 44 and 46 "the 8 MB of survivor space", "from 2 regions to 10": now 10 MB, and 2 to 12.
- `Mem04Generations.vtt` 58 to 64 "500 MB eden" and "forty times as much": the copy is 40 times, the measured pause 20 times.
- `Mem04G1Regions.vtt` 34 "The 3.4 GB default heap on the lesson's machine got 2 MB regions": now 8 GB and 4 MB.
- `Mem04G1Regions.vtt` 51 and 52 "28 to 0", "Seven dead photos": now 48 to 0, and 12 photos.
