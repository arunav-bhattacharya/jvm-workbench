## perf-06 async-profiler and flame graphs

**Changed.** Six parts in place of four. The video stays at part 3 (section 2). async-profiler is not on the test Mac, and the brief
says to download nothing. So the lesson now makes each kind of profile with the JDK: parts 1 to 5 are runs. async-profiler has part 6,
from its documentation, and the text says that nothing there is measured. The old part 4 (modes) is now part 4 (CPU or wall), part 5
(allocation) and the table in part 6. New: "Before you start" (perf-05, perf-02), the analogy, the mistake. The minutes: 72.

**Figures.** No isometric scene: question 6 is not the first "yes" for a part.

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | A profiler counts stacks, and it measures no time | flow | one sample goes through four stages (question 5) |
| 2 | `getStackTrace()` blames `split` for the work of a method inside it | chart, bars | two shares (question 1) |
| 3 | Three calls fill the top of `readingSeconds`, so the work is in them | chart, a flame graph to scale | the widths are samples (question 1) |
| 4 | The CPU profile does not have the wait that fills 87% of the time | chart, shares of a whole | two profiles of the same time (question 1) |
| 5 | none | `no_figure` | the same form as part 3 |
| 6 | none | `no_figure` | four options are a table |

**Lab code** (`labs/performance/src/demo/.../l06/`; no stub, solution or test changed). New, each in Java and in Kotlin:

- `BiasDemo`: `getStackTrace()` and JFR watch the same threads, and the demo compares the top frames in `split`.
- `FlameDemo`: it draws a flame graph as an HTML file and writes collapsed stacks, for CPU or (`-Pargs=alloc`) for memory. JDK only.
- `CpuOrWallDemo`: a CPU and a wall profile of one thread that waits.
- Solutions: 5 of 5 pass. Stubs: 5 of 5 fail, as lab step 1 says.

**Measured** (Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; other work ran on the Mac, load 50 to 120).

- `PoorMansProfiler`, four runs: 354 to 446 samples; `split` 20.2% to 33.0%.
- `BiasDemo`, four runs: `split` at the top 87.5 to 95.7% against 56.0 to 63.3% with JFR; `Arrays.copyOf` 35.3 to 41.9% with JFR. Kotlin, three
  runs: 92.2 to 97.6% against 73.7 to 75.9%.
- `FlameDemo`, four runs: 517 to 1,127 samples; `format` 33.6 to 37.4%, `split` 30.4 to 33.7%, `Pattern.compile` 26.2 to 29.3%.
- `FlameDemo alloc`, three runs: 4,190 to 4,998 samples; 31.0 to 37.7%, 30.8 to 35.4%, 23.7 to 28.7%.
- `CpuOrWallDemo`, four runs: the wait is 85 to 87% of the wall samples, and 0 to 2% of the CPU samples. Kotlin: 76 to 83%.
- The two `awk` commands of the worked example.

**A try that gave no result.** A loop with an inlined method and no safepoint in it: JFR and `getStackTrace()` both gave the loop, also
with `-XX:+DebugNonSafepoints`. So the lesson does not say that JFR always finds the inlined method. JEP 518 says too that a bias stays.

**From a source, and not from a run.** All of part 6 (README, `ProfilingModes.md`, `CpuSamplingEngines.md`, read now, version 4.6). How
JFR takes a sample (JEP 518). What a safepoint is for `getStackTrace()` (JEP 518, README of async-profiler).

**Removed.** All numbers of the old async-profiler runs (3,569 samples, 71.3%, 21.8% for the JIT, the allocation shares): no run here. The
colours of its HTML, `--reverse`, `--inverted`, `--all` and the agent path: no run and no need in this lesson.

**Not tested.** `asprof`, Linux, containers. The minutes are an estimate. The page was not built.

**Video (`videos/captions/Perf06FlameGraph.vtt`, section 2).** The numbers in lines 57 to 61, 66 and 73 are from an old async-profiler run on
a different computer, and the lesson does not have them now (new: 607 samples, 602, 32.3%, 34.6%, 29.3%). Line 62 and 64 stay true. In
the new graph, the two small towers of line 65 to 67 (reading the clock) are too narrow to see. No rule of the video is wrong.
