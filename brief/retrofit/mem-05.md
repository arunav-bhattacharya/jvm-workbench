## mem-05 Low-pause collectors: ZGC, Shenandoah, and choosing a GC

**Changed.** Six parts in place of four. The old part 1 had two concepts, so it is now two parts: how ZGC moves objects
(part 1, with the video, section 0) and how to read its log (part 2). The old part 2 is now the costs (part 3) and the five
collectors (part 4). The choice (part 5) and Epsilon (part 6) follow in the old order. The opening and the closing are
gone. New: "Before you start" (mem-04, mem-01, mem-03), the analogy, "In your work", the mistake.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The first load repairs the reference, so the next load is quick | sequence | a thread, a field and a table talk in turns, and the order matters (question 4) |
| 2 | The collection took 7 ms, and your threads stopped for 0.012 ms | anatomy | one collection and its parts, at its scale (question 2) |
| 3 | A full heap before the end of the collection makes a thread wait | compare, two panels | the same collection with much and with little heap (question 3). The text explains why a thread waits, so the numbers stay in the text. |
| 4 | ZGC stopped the program for less than 1 ms of one second of work | chart, bars | five numbers (question 1). The accent is on the number, because its bar is too short. |
| 5 | none | no figure, two tables | six items with the same two properties, and flags for each JDK |
| 6 | The map makes a new object for each upload, and goes far over the budget | chart, bars | four numbers against a limit (question 1) |

No isometric scene: question 6 is not the first "yes" for a part.

**Lab code** (`labs/memory/src/demo/.../l05/`; no stub, solution or test changed).

- New, with Kotlin twins: `LiveDataDemo`, `HeadroomDemo`, `ReferenceSizeDemo`, `GcReportDemo` (the comparison).
- `EpsilonDemo` and its twin: they also run the map version with G1, and they measure the total with a heap of 1 GB.
- Solutions: 7 of 7 pass. Stubs: 7 of 7 fail, as lab step 1 says.

**Measured** (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; each Java demo three times or
more, each twin one time; much other work ran on the Mac at the same time).

- `LiveDataDemo` (`-Xmx3g`, 5, 50, 200 MB alive): G1 1.7 to 11.8, 18.5 to 27.4, 66 to 91 ms. ZGC 0.007 to 0.298 ms.
- `ZgcDemo` (`-Xmx1g`): 35 to 38 collections in 199 to 213 ms, 121 to 130 pauses in 0.54 to 0.63 ms. Kotlin with much
  other work: one collection of 65 ms, with three pauses of 0.032 ms.
- `HeadroomDemo` (four runs): 0 stalls with 4 GB and 2 GB, 0 to 16 with 1 GB, 8 to 151 with 512 MB, 307 to 473 with
  256 MB. The longest: 24 to 67 ms with 256 MB.
- `ReferenceSizeDemo`: 40 bytes (G1, Shenandoah), 48 (ZGC), 40 (ZGC with compact headers). The same in each run.
- `CollectorCompareDemo` (`-Xmx512m`), all pauses: Serial 121 to 125, Parallel 109 to 114, G1 138 to 157, Shenandoah 7.9
  to 9.9, ZGC 0.5 to 0.7 ms. CPU: 1,055, 1,742 to 1,808, 1,702 to 1,937, 1,234 to 1,267, 1,219 to 1,223 ms.
- `EpsilonDemo`: 1,416K, 64,217K, 118M, 290M. Kotlin: 4,837K, 80,914K, 151M, 367M.
- Flags, with JDK 21.0.13, 25.0.5 and 27.0.1: the default collector with one processor and with two, `ZGenerational`,
  `ShenandoahGCMode=generational`, and the order of the flags of Epsilon.

**From a source, and not from a run.** The colored pointer, the barrier and the forwarding table (JEP 439, `zBarrier.hpp`
and `zAddress.hpp` of JDK 25). 1,792 MB for the default collector (`os.cpp`). "At some throughput cost", `ZUncommit` and
`ZUncommitDelay` (`java.md`). JDK 23 for the default of `ZGenerational` (`gc_globals.hpp` of JDK 23). JDK 24 for the
experimental mode of Shenandoah (`shenandoahGenerationalMode.hpp` of JDK 24).

**Facts that changed.**

- "The two concurrent collectors use the most CPU" is not true here: G1 and Parallel used more on 12 cores.
- JDK 27 does not start with `-XX:+ZGenerational`. The old lesson knew only the warning of JDK 25.
- The allocation stalls of `ZgcDemo` with `-Xmx96m` are gone: one thread on this Mac gave 0 to 2. `HeadroomDemo` has eight.
- "At least 120 MB" for the map version is now measured: 290 MB.

**Removed.** The five lines of Shenandoah from one log. JEP 376 (the stacks). "From 8 MB to 16 TB". A test of the cost of the load
barrier: we wrote one (a ring of 1,000 objects), and the times of five collectors overlapped (1.0 to 3.4 ns), so no number
is in the lesson.

**Not tested.** Linux, a container, a heap larger than 4 GB. The minutes (70) are an estimate. The page was not built.

**Video (`videos/captions/Mem05Zgc.vtt`, section 0): no spoken line is false.** It says "a JDK 25 run on a busy 4-core
machine". These lines give a different number now:

- 47 to 55 "852 MB down to 176, in 0.071s", "0.011, 0.015 and 0.020 ms", "0.046": now 854 to 120 MB, 0.007 s, 0.004, 0.006
  and 0.002 ms, 0.012 ms.
- 72 "In a 96 MB heap, the demo logged 22 of them in one run, and 30 in the next": now `HeadroomDemo`, 307 to 473 with 256 MB.
