## perf-05 JDK Flight Recorder and Mission Control

**Changed.** Seven parts in place of four. The video stays at part 1 (section 0). The old part 1 is now the log (part 1) and the
recording in a running JVM (part 2). New: part 4, two events at the same time (the old text said it, and no demo showed it). The old
part 4 is now the stream (part 6) and method timing (part 7). New: "Before you start" (perf-02, conc-02), the analogy, the mistake (what
a recording has in it). The worked example now runs on the file of the demo. The minutes: 75.

**Figures.** No isometric scene: question 6 is not the first "yes" for a part.

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The start time puts your event and the events of the JVM on one clock | anatomy | one event and its parts (question 2) |
| 2 | A dump copies the log, and the service goes on | sequence | three parties in turns (question 4) |
| 3 | none | `no_figure` | questions and names of views are a table |
| 4 | `report-1` was slow because `report-2` slept with the lock | chart, a time line | start and end of three events (question 1) |
| 5 | An event costs a microsecond only when a recording writes it | chart, bars | two times (question 1) |
| 6, 7 | none | `no_figure` | the code shows the one step; one line with four numbers is a table |

**Lab code** (`labs/performance/src/demo/.../l05/`; no stub, solution or test changed). New, each in Java and in Kotlin:

- `LiveRecordingDemo`: `jcmd` starts, checks, copies and stops a recording in a JVM with no flag for JFR.
- `OneClockDemo`: the longest wait for the lock, and what the thread with the lock did in this time.
- `EventCostDemo`: time and bytes of one event, with and without a recording.
- Solutions: 6 of 6 pass. Stubs: 5 of 6 fail, as lab step 1 says.

**Measured** (Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; other work ran on the Mac, load 50 to 80).

- `JfrDemo`, three runs: 1,600 to 1,712 `GCPhaseParallel`, 1,049 to 1,155 `StoreCall`, 785 to 890 allocation samples, 82 to 102
  execution samples, 20 to 32 lock waits, 21 to 25 deoptimizations. The views are from the first run.
- `OneClockDemo` on seven recordings: the thread with the lock slept during the longest wait in each.
- `EventCostDemo`, four runs: 2.9 to 6.3 ns and 0 bytes; 706 to 1,517 ns and 569 to 616 bytes.
- The threshold of 30 ms, four runs: 35 to 52 events, all from `shelf-7`. Without the `+`: the warning.
- Method timing on JDK 25; the warning of JDK 21.0.13 for `report-on-exit`.
- The values of `default.jfc` and `profile.jfc`, read in the JDK 25 on the Mac.
- A test password in the environment: in the file of JDK 25.0.5 as text, and `[REDACTED]` in the file of JDK 27.0.1. After `jfr scrub`, it
  is not in the file.

**From a source, and not from a run.** The cost of `default` and `profile` (the text of the two files). `jdk.CPUTimeSample` (JEP 509, only
Linux). Extra code in the method for method timing (JEP 520). JMC (README of `openjdk/jmc`): it is not on the Mac.

**Facts that changed.** All counts. "40 execution samples in 4 seconds" is 82 to 102 here. New: a recording also has the command lines of
all other processes (`jdk.SystemProcess`). JDK 27 hides passwords with no flag; the old text had only the flag.

**Removed.** The run of `jdk.CPUTimeSample` on Linux (64 samples): no Linux here. `jfr configure`, `assemble` and `disassemble` from
"deeper". The text about a Mac with four cores and 30 busy programs.

**Not tested.** Linux, JMC. The minutes are an estimate. The page was not built.

**Video (`videos/captions/Perf05Jfr.vtt`, section 0).** Other numbers now: 60, 61, 62 (1,951, 1,361, 1,207, 560), 67, 71 and 76 (40 samples).
The order of the counts is the same. No line is wrong in its idea.
