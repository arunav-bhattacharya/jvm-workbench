## mem-03 Reachability: strong, soft, weak and phantom references

**Changed.** Five parts in place of four. The old part 1 had two concepts, so it is now two parts: what a root can reach
(part 1, with the video) and the kinds of references (part 2, with a table). Soft references, weak references and
`Cleaner` follow in the old order. The opening and the closing are gone. New: "Before you start" (mem-01, conc-11), the
analogy, "In your work", the mistake, and a run for each claim about the ring, the listeners and the cleaner.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The collector keeps what a root can reach, and a ring with no root goes | system, isometric | things with a place: roots outside the heap, objects in it, paths between them (question 6 is the first "yes") |
| 2 | none | no figure, a table | four items with the same two properties |
| 3 | The soft reference holds its photo until the second full collection | chart, bars | three numbers against a limit (question 1) |
| 4 | A value that refers to its key keeps the entry for ever | compare, two panels | the same map, right and wrong (question 3) |
| 5 | A lambda that reads a field holds the buffer, so its action never runs | compare, two panels | the same cleaner, wrong and right (question 3) |

Scene `roots` (`brief/gen/iso/mem-03.js`): a desk (`counter`), a noticeboard (`board`) and five parcels. The shortest link
on the phone shows 36 units of line. No missing object.

**Lab code** (`labs/memory/src/demo/.../l03/`; no stub, solution or test changed). New, with Kotlin twins:
`GcRootsDemo`, `CleanerDemo`, `FinalizerHeapDemo`, `UploadProgressDemo` (the worked example), `WeakListenerDemo`.
Solutions: 7 of 7 pass, two times, in a copy of the module with no `l07` (see `mem-01.md`). Stubs: 4 of 7 fail, as lab
step 1 says. The changes that the boxes ask for (parts 1, 4 and 5) were made and run in the copy.

**Measured** (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1, OpenJDK 25.0.5, G1, Kotlin 2.4.21; each Java demo three
times, each twin one time, with the same results).

- `GcRootsDemo`: kept, kept, kept, collected. `ReferenceLadderDemo`: soft stays, weak and phantom go to the queue.
- `SoftCacheDemo` (`-Xmx64m`): full GC `42M->42M`, then `42M->1M`; pauses 1.5 to 2.5 ms.
- `WeakHashMapDemo`: 0 and 1. `UploadProgressDemo`: 1,000 and 0. `WeakListenerDemo`: there, gone, there.
- `CleanerDemo`: only B. `FinalizerDemo`: 1000 and 0. `FinalizerHeapDemo`: 46, 45, 1 MB with `finalize()`, and 45, 1 MB
  with a `Cleaner`. An empty `finalize()` does not keep the object.
- Direct runs with the flags of Serial, Parallel, ZGC and Shenandoah: the ring goes with each one. Only Shenandoah cleared
  the soft reference after one `System.gc()`.

**From a source, and not from a run** (source code of JDK 25). The promise of soft references, `-XX:+DisableExplicitGC`,
"deprecated and subject to removal" for `finalize()`, the early unreachable object in "Go deeper".

**Facts that changed.** "A lambda with no other reference goes at the next GC" is true only when the lambda uses a
variable. A lambda with no variable stayed in memory. The text says both.

**Removed.** `-XX:SoftRefLRUPolicyMSPerMB` (no run). "JDK 18" for the flag `--finalization` and for the removal (JEP 421
gives 403 to a program). The order of memory effects of `reachabilityFence`, and "JDK 9 clears phantom references".

**Not tested.** Linux. The race in "Go deeper". The minutes (60) are an estimate. The page was not built.

**Video (`videos/captions/Mem03References.vtt`, section 0): no spoken line is wrong.** It also tells the subjects of parts
2 to 4. The video stays at part 1.
