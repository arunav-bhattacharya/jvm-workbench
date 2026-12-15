## mem-07 Hunting memory leaks: heap dumps, native memory and off-heap

**Changed.** Five parts in place of four. Part 1 is the leak and the histogram, and part 2 is the holder (with the video,
section 1). Part 3 is new: the cache with a limit, which the lesson on references (mem-03) promises. Part 4 is NMT. Part 5
is the direct buffer that waits for the GC, and the arena. The opening and the closing are gone. The path to the root now
comes from Java Flight Recorder, so the reader finds the field with the JDK alone.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | Nobody needs the thumbnail now, but one map still holds it | compare, two panels | the same thumbnail with and with no cache (question 3) |
| 2 | Take the map away, and 44.6 MB go with it | isometric system | objects that lead to each other, some behind one holder and one that stays (question 6) |
| 3 | The entry that nobody used for the longest time goes out first | flow, three moments | one list changes its state (question 5). The text explains a mechanism, so the four sizes stay in the text. |
| 4 | The row `Other` grew by 64 MB, and the heap did not grow | chart, bars | the reader compares the growth of three rows (question 1) |
| 5 | After the last use, a direct buffer stays until the GC runs | compare, two panels | the same memory with two lifetimes (question 3) |

**Scene** (`brief/gen/iso/mem-07.js`, `holder`): board, cabinet, three parcels and one small parcel, in a rhombus. The accent
is on the name of the pile. The shortest link on the phone is 77 units. No object was missing in the kit.

**Lab code** (`labs/memory/src/demo/.../l07/`; no stub, solution or test changed in this round).

- New, with Kotlin twins: `LeakPathDemo`, `CacheLimitDemo`, `DirectWaitDemo`.
- `NmtDemo` and its twin: they now take a `baseline` and print the rows of `summary.diff`, as the text says.
- `LeakDemo.kt`: three names are `internal` and not `private`, because the new twins use them. `LeakDemo.java` and
  `memory/jdk25/ArenaDemo` did not change.
- Solutions: 6 of 6 pass. Stubs: 4 of 6 fail, as lab step 1 says.

**Measured** (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; each Java demo three times, each
twin one time or more).

- `LeakDemo`: `byte[]` 43,151,248 bytes, 20,000 thumbnails. Dump 52.0 MB. The cache kept 44,591,424 to 44,598,048 bytes.
  Kotlin: 44,586,736 and 44,592,184. The dump at the `OutOfMemoryError`: 70.9 to 72.0 MB.
- `LeakPathDemo`: the same path in three runs. It ends at the static field `THUMBNAILS`.
- `CacheLimitDemo`: 2.5 and 44.5 MB for 20,000 uploads, 2.5 and 223.3 to 223.4 MB for 100,000.
- `NmtDemo`: 348 to 349 MB at the start. Then Total +73, Thread +8 (reserved +210), Other +64 MB.
- `DirectWaitDemo`: 64, 64, 0 MB.
- `ArenaDemo` with `java` (three times) and with `kotlinc` (one time): 32 MB, 0 MB, `Already closed`. With a limit of 16 MB,
  `ofAuto()` fails.
- `jcmd` on a small program: the help of `GC.heap_dump` and `GC.class_histogram`, `VM.set_flag`, `-gz=1` (2,587,567 bytes in
  place of 7,979,181), `baseline` and `summary.diff`.

**From a source, and not from a run.** Retained size and dominator (help of Eclipse MAT). JDK 22 for the final API (JEP 454).
`ofShared()` and `global()` (`Arena.java`). Unloading of classes (JLS 12.7). The pause for `path-to-gc-roots` (`jcmd.md`). The
numbers of the worked example are examples, and the text says so.

**Facts that changed.**

- The total of NMT at the start is 349 MB here, and not 295: the heap of this Mac is committed at 256 MB and not at 216.
- 100 threads reserve 210 MB here, about 2 MB each. The old text said 1 MB each. The quiz uses the new number.
- The threads committed 8 MB in addition, and not 10.

**Removed.** `jol-cli` on a heap dump (1.3% and 3.2%): not run. The kinds of root in MAT. `Metadata GC Threshold`. `-parallel`.
The step that tells the reader to download MAT: it is now optional.

**Not tested.** Eclipse MAT, Linux, a real container. The minutes (60) are an estimate. The page was not built.

**Video (`videos/captions/Mem07DominatorTree.vtt`, section 1): no spoken line is false.** These lines differ a little:

- 205 "44,496,872 bytes": now about 44,593,632. Line 209 "44.5 MB" is now 44.6.
- 229 to 233 "The lesson couldn't run MAT": still true. The lesson now also shows the path with Java Flight Recorder.
- 273 "Decide a maximum, and make the map enforce it": part 3 now does this.
