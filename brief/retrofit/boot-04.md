## boot-04 CRaC, and choosing a startup strategy

**Changed.** Six parts in place of four. The video stays at part 2 (section 1, the same index). The old part 3 had three concepts, so it is
now three parts: the order of the hooks, the weak reference, and the memory that all copies have. The opening and the closing are gone.
New: "Before you start" (boot-02, boot-03, mem-03), the analogy, "In your work", the mistake. No JDK with CRaC is on the test Mac, so each
fact about a real checkpoint comes from the documentation, and the text says so. The demos are models with a normal JVM.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The first round takes seven times as long as the last | chart, bars | four numbers (question 1) |
| 2 | One warm JVM is saved, and each copy starts warm | flow | five steps in order (question 5). The four pairs of times are a table, because they are old and from a source. |
| 3 | The last one in the list closes first, and opens last | sequence | three parties, and the order is the idea (question 4) |
| 4 | A field of the pool keeps the hook alive | compare, two panels | the same pool in two versions (question 3) |
| 5 | Without a hook, each copy has the same id | compare, two panels | the same restore in two versions (question 3) |
| 6 | none | no figure, a table | five tools with the same three properties |

No isometric scene: question 6 is not the first "yes" for a part.

**Lab code** (`labs/startup/src/demo/.../l04/`; no stub, solution or test changed).

- New, with Kotlin twins: `WeakHookDemo`, `CopyIdsDemo`. `WarmupDemo` and `HookOrderDemo` did not change.
- Solutions: 8 of 8 pass. Stubs: 7 of 8 fail, as lab step 1 says.

**Measured** (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; other work ran on the Mac).

- `WarmupDemo`, three runs, round 1 and round 10 in ms: default 14.0/1.9, 17.4/2.4, 32.1/4.6; C1 only 11.9/2.8, 17.5/4.7, 25.5/6.8;
  `-Xint` 130/116, 310/245, 166/241. Kotlin, one run: 35.7/4.4.
- `HookOrderDemo` with and without `leak`, `WeakHookDemo`, `CopyIdsDemo`: the output in the text. The changes in the try boxes of
  part 4 and part 5 were made in a copy, and run.
- Kotlin 2.4.21: an `init` block above the property gives "variable 'hook' must be initialized".
- `FirstRequestTimer`, three runs: 91, 163, 253 ms, and with `-Xshare:off` 137, 238, 249 ms. They overlap, and the text says so.

**From a source, and not from a run.** CRaC documentation: the commands, `jcmd` that always reports success, the four pairs of times (file
`startup.data`, JDK 14, a laptop), the rules for open files, the lock for other threads. `org.crac`: order, weak reference, failed checkpoint, JDK with no CRaC.
README of openjdk/crac: CRIU and its rights. Azul: builds with CRaC for Linux. AWS: the hooks of SnapStart.

**Facts that changed.**

- Round 1 of 125 ms and later rounds of 5 ms are now 14 and 2 ms.
- "C1 alone is as fast as C2 for this loop" was wrong here: C1 alone was slower at the end in each of the three runs.

**Removed.** The list of versions for Zulu and Liberica (no source read now). "No JEP, and no commits in the main repository". The numbers of
earlier lessons in the big table, with "half the CPU" and "a sixth of the CPU". The optional try with a real CRaC JDK, because it cannot run here;
the commands are in the text and in the worked example. The preload list of Quarkus for SnapStart. "Builds of 3 to 10 minutes".

**Not tested.** A real checkpoint, the code with `org.crac` (the library is not in the lab, so it is not compiled), SnapStart, Linux. The
minutes (65) are an estimate. The page was not built.

**Video (`videos/captions/Boot04Crac.vtt`, section 1).** No spoken idea is wrong. Line 13 has other numbers (125 and about 5 ms). Line 68
names Liberica, and no source for it was read now.
