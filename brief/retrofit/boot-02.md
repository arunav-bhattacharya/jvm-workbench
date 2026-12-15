## boot-02 CDS, AppCDS and Project Leyden

**Changed.** Six parts in place of four. The video stays at part 3 (section 2, the same index). New parts: the training run
(part 4) and the conditions of a cache (part 6). The opening and the closing are gone. New: "Before you start", the analogy,
"In your work", the mistake.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The archive saves the first steps, and your static code still runs | flow | steps in order, and no earlier question is "yes" (question 5) |
| 2 | With your own classes in the archive, the first answer comes sooner | chart, bars | four numbers (question 1) |
| 3 | One training run makes a cache for each later start | flow | steps in order (question 5) |
| 4 | Only a training with requests helps the first request | chart, bars | three numbers (question 1) |
| 5 | A refused AOT cache takes the archive of the JDK away too | compare, two panels | the same start with two JARs (question 3) |
| 6 | none | no figure, a table | ten starts with the same two properties |

No isometric scene: question 6 is not the first "yes" for a part.

**Lab code** (`labs/startup/src/demo/.../l02/`; no stub, solution or test changed).

- New, with Kotlin twins: `ServiceArchiveDemo`, `TrainingDemo`, `CacheFitDemo`.
- `StaleCacheDemo` and its twin are new inside: three starts for each archive (same JAR, new JAR with another size, new JAR with the same size and time).
- `ArchiveLadder` and its twin: the JAR also has the classes of l01, and the count includes the lines that end with `(top)`.
- Solutions: 10 of 10 pass. Stubs: 10 of 10 fail, as the lab says.

**Measured** (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1, OpenJDK 25.0.5, 21.0.13 and 27.0.1, Kotlin 2.4.21; other work ran on the Mac).

- `ArchiveLadder`, loaded and from the archive: 895/0, 883/857, 814/813, 945/945. Kotlin: 861/0, 841/778, 710/710, 952/952.
- `ServiceArchiveDemo`, six runs of 15 starts, middle values of launch to first 200, in ms:
  no archive 282, 204, 149, 170, 267, 329; JDK archive 206, 149, 110, 126, 182, 235; AppCDS 168, 119, 92, 108, 147, 193;
  AOT cache 155, 108, 82, 92, 133, 167. The order is the same in each run. The text and the figure have the third run.
- `TrainingDemo`, six runs, first request in ms: no cache 86.4, 73.3, 44.5, 59.2, 49.9, 62.9; trained with start and stop 81.6, 66.9,
  43.7, 54.5, 64.0, 60.0; trained with requests 47.1, 37.0, 26.3, 35.1, 28.6, 38.4.
- `StaleCacheDemo`: a JAR with the same size and time runs the OLD code from the AOT cache and from AppCDS, with JDK 21, 25 and 27.
- `CacheFitDemo`: classes from the cache, 945 for the same start, 0 for ZGC, `-Xmx40g`, a JAR in front, `--add-modules`, a debugger.
- `-XX:AOTMode=on` with a cache that does not fit: "Unable to use AOT cache.", exit code 1.

**From a source, and not from a run.** The fix JDK-8377932 in 25.0.4 and 26.0.2 (tags of the JDK repository). The Quarkus guide for the
AOT cache. JEP 544 (machine code in the cache).

**Facts that changed.**

- "An old cache cannot run old code on a repaired JDK" was wrong. The JVM compares the size and the time of the JAR.
- "JDK 26 removes the limit on the collector" was wrong for a cache with default training: JDK 27 loads 0 classes from it with ZGC.
- 909 and 959 classes are now 895 and 945. The archive of the JDK has about 1,500 entries, and not 1,300.

**Removed.** The numbers for an app with 300 classes and for a web service (no run). The memory that processes share, in MiB. `jcmd VM.cds`.
The names `%p` and `%t`. JEP 545. The type `app-cds` of Quarkus. The compare with `TrainingMain` (it did not run; now the code of the demo).

**Not tested.** Linux, a container, the Quarkus build. The minutes (70) are an estimate. The page was not built.

**Video (`videos/captions/Boot02AotCache.vtt`, section 2).** No spoken idea is wrong. The lines have their number in the file.
Different numbers now: 6, 7, 52, 56, 57 (909, 794 of 826, 959), 61 (388 and 86 ms). Line 64 (an app with 300 classes) has no run.
