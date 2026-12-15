## mem-06 Reading GC logs and sizing the heap in containers

**Changed.** Six parts in place of four. Part 1 is one log line (with the video, section 0). Part 2 is the rule for a pause.
Part 3 is new: the live set and a leak, with a run. Part 4 is the rotation of the files. Part 5 is the heap in a container,
and part 6 is the kill by the kernel. The opening and the closing are gone. The aside on Docker and Kubernetes is one
sentence in part 6.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The last number of the line is the time that your users wait | anatomy | one piece of text and its parts (question 2) |
| 2 | none | no figure | the log is the thing to look at, and the reader marks its lines. The figure of mem-05, part 2 shows stops and concurrent work at one scale. |
| 3 | With a limit, the heap falls back. With no limit, it only goes up. | chart, two lines | the reader compares the numbers after 65 and 81 collections (question 1) |
| 4 | The oldest file goes away, so the log never fills your disk | flow | one file goes through four stages (question 5) |
| 5 | none | no figure, a table | five limits with the same two properties |
| 6 | A heap as large as the limit leaves no room for the other parts | compare, two panels | the same program with two heaps, under one limit (question 3, before question 6) |

No isometric scene: question 6 is not the first "yes" for a part.

**Lab code** (`labs/memory/src/demo/.../l06/`; no stub, solution or test changed).

- New, with Kotlin twins: `GcLineDemo`, `LiveSetDemo`, `KilledDemo`, `MemoryBannerDemo` (the comparison).
- `GcLogFileDemo`: the old one read the files by number, so on this fast Mac it showed a wrong first and last line. It now
  sorts by the date of the first line, and prints the collections in each file.
- `FootprintDemo`: it read `/proc`, so it printed "not available" on macOS. It now asks `ps`, and runs with a full and with
  an almost empty heap.
- `HeapSizingDemo`: two more limits (256 MB and 64 GB), the size of a reference, and a message on JDK 27.
- Solutions: 11 of 11 pass. Stubs: 11 of 11 fail, as lab step 1 says.

**Measured** (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; each Java demo three times or
more, each twin one time or more; other work ran on the Mac at the same time).

- `GcLineDemo`: first pause 48M to 4M, 1.1 to 1.9 ms (six runs). In the three runs of the final version, lines with a time
  102 to 118, with a sum of 165 to 190 ms; pauses 88 to 100, with a sum of 125 to 143 ms.
- The same classes on JDK 21.0.13: `(Evacuation Failure)` with no reason.
- `LiveSetDemo`: the peak is 126 to 127 MB, the low point 27 to 29 MB. With no limit: 209 MB at the end. Kotlin: 134, 35 and
  31, 210.
- `GcLogFileDemo`: files of 40,965 to 41,039 bytes, about 25 collections each. The first collection that is left: 27, 50, 76.
  Kotlin: 106. With `gc*`, 14 to 23 lines for one young collection (one had 11, because the file starts in its middle).
- `HeapSizingDemo`: the table of part 5, the same in each run and in Kotlin.
- `FootprintDemo`: 378 MB with a full heap, 114 to 115 MB with an almost empty one. Kotlin: 379 and 115.
- `KilledDemo` (four runs): exit codes 137, 0, 1, and 315, 224, 39 MB. Kotlin: 317, 226, 41 MB.
- Flags with JDK 21.0.13, 25.0.5 and 27.0.1: `InitialRAMPercentage`, `InitialHeapSize`, `MaxRAM`, `-XX:+PrintGCDetails`
  (25), `-Xmx` with `MaxRAMPercentage` (25), `-XX:+ExitOnOutOfMemoryError` (25, exit code 3, no shutdown hook).

**From a source, and not from a run.** `UseContainerSupport` and the Linux output of `-XshowSettings:system` (`java.md` of
JDK 25 for the first; the second one was only run on macOS). The OOM killer and `memory.max` (kernel document on cgroup v2).
`OOMKilled` with exit code 137 (Kubernetes). "The JVM writes over the oldest file" (seen in the demo, and
`logFileOutput.cpp`). The numbers of the worked example are examples, and the text says so.

**Facts that changed.**

- A limit of 256 MB gives a heap of 128 MB here. The old text said 126 MB.
- The number after a young pause is not the live set: in `LiveSetDemo` it was 127 MB, with 21 MB of live data. The old text
  said that a higher number after a young pause means a leak. The lesson now says: look at the low points.
- Nothing needed a `Pause Full` in the load of the demo on this Mac. The old text had two.
- The number 0 is not always the oldest file.

**Removed.** The numbers of the old machine (`cgroupv1`, 13.35 GB). `docker inspect` and the `docker run` step: no Docker
ran here. `-Xlog:os+container=debug`. JDK 26 for the change of `InitialRAMPercentage` and `MaxRAM` (the text gives JDK 27,
which we ran). "More young pauses in the first seconds on JDK 26". `ActiveProcessorCount` (it is in mem-05).

**Not tested.** A real container, Linux, the real OOM killer. The minutes (70) are an estimate. The page was not built.

**Video (`videos/captions/Mem06Gclog.vtt`, section 0).** These lines do not agree with the lesson now:

- 61 to 109 and 113 to 153: the numbers of a different run. Now `0.053s`, `48M->4M(256M)`, `1.058ms`, and a cycle of
  3.185 ms with five pauses of 4.2 ms in total. The rule and the count (five) are the same.
- 193 "ten to fifteen lines per pause": now 14 to 23.
- 213 and 217 "like gc.log.0", "the oldest one is thrown away": true, but the lesson adds that the number 0 is not always the
  oldest file.
- 229 to 237 "29M to 2M", "120 to 245 MB", "2 Pause Full lines, and 7 to 13 lines with Evacuation Failure": the demo does not
  print these now. The old demo gave 0 `Pause Full` and 32 to 36 failures on this Mac.
- 269 to 273 "If that floor keeps rising, something is filling the heap": true for the low points only. Dead objects in old
  regions also make the number rise.
