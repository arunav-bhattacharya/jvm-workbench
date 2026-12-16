## perf-04 CPU caches, false sharing and @Contended

**Changed.** Six parts in place of four. The video stays at part 2 (section 1). New: part 3 (how far apart), with a new demo. `@Contended` is
now a part of its own (part 5), with a demo. The worked example uses the output of JOL for two counters. The minutes: 65.

**Figures.** No isometric scene: question 6 is not the first "yes" for a part.

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The two counters are neighbors in one cache line | anatomy | one line and its parts (question 2) |
| 2 | Each write takes the line away from the other core | sequence | two parties in turns (question 4) |
| 3 | The time goes down at 64 bytes, and again at 128 | chart, bars | six times (question 1) |
| 4 | 64 unused bytes keep the two fields in their places, 72 bytes apart | anatomy | one object and its parts (question 2) |
| 5 | none | `no_figure` | two runs with three numbers are a table |
| 6 | With `LongAdder`, each thread has a place of its own to write | compare | the same work with two counters (question 3) |

**Lab code** (`labs/performance/src/demo/.../l04/`; no stub, solution or test changed). New, in Java and in Kotlin: `DistanceDemo` (the
argument is the number of pairs) and `ContendedDemo`. `AdderDemo` now takes the number of threads (default 4, as before).
Solutions: 4 of 4 pass. Stubs: 3 of 4 fail, as lab step 1 says.

**Measured** (Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, JOL 0.17; load 5 to 8 at the start of each timing).

- `FalseSharingDemo`, three runs: 833 to 1,029 ms against 130 to 182 ms. One round of nine was 154 against 250. Kotlin: 644 to 733 against
  112 to 117.
- `DistanceDemo`, three runs each. Four pairs: 467 to 485 ms at 64 bytes, 183 to 207 at 128 (Kotlin 437 to 657, 202 to 254). One pair: 179 to
  424 at 64, 126 to 257 at 128.
- `AdderDemo`: four threads 565 to 646 against 63 to 82 ms; one thread 19 to 23 against 51 to 57 (three runs each); eight threads, two runs.
- `LayoutDemo` on JDK 21.0.13, 25.0.5 and 27.0.1. `ContendedDemo`. The flags. `sysctl hw.cachelinesize`: 128.

**From a source, and not from a run.** 64 bytes as the line that the JVM expects, and the reason for 128 (`globalDefinitions_x86.hpp`; the same
64 is in the file for aarch64). The cells of `LongAdder` (`Striped64.java`). `perf c2c` (its manual page).

**Facts that changed.** Old: a line has 64 bytes. macOS says 128, and the second step of `DistanceDemo` agrees. Old: the reason for 128 was
"not checked"; now it has a source. Old: padding in one class works; JDK 21 changes the order of the fields. New: JDK 27 has 8 and 16.

**Removed.** The file `coherency_line_size` of Linux, L1 and L2, hyperthreads. The story of the quiet day and the busy day. `LongAccumulator`.
The quotes of `Striped64` and `Contended`. `-prof perfc2c`.

**Not tested.** Linux, x86. The cores that the threads ran on are not known. The minutes are an estimate. The page was not built.

**Video (`videos/captions/Perf04FalseSharing.vtt`, section 1).** Wrong for this Mac: 15 and 84 (64 bytes; here 128). 68 (64 bytes are
enough; 128 is safer). Other numbers now: 48 to 54 (957 to 1,387, 206 to 247, 994, 785, "one round in three") and 57 (four cores).
