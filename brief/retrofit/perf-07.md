## perf-07 A performance investigation, start to finish

**Changed.** Six parts in place of four. The video stays at part 1 (section 0). New: part 2, the test of the suspect, with a new demo (the old
text said "probably"). The old part 3 is now part 4 (round 1) and part 5 (round 2 and the budget). The minutes: 65.

**Figures.** No isometric scene: question 6 is not the first "yes" for a part.

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | One call in 10,000 takes 60 times as long as the call in the middle | chart, bars | four times (question 1) |
| 2 | The slow call does the same work, and it waits for the pause | compare | one call with and without a pause (question 3) |
| 3 | The first frame of your own code names the line to change | anatomy | one stack and its frames (question 2) |
| 4 | For the same number of calls, round 1 leaves a third of the GCs | chart, bars | four counts (question 1) |
| 5 | none | `no_figure` | one repair and one number against its limit |
| 6 | Two rounds take the step from 2,464 bytes to 56 | chart, bars | four values and the budget (question 1) |

**Lab code** (`labs/performance/src/demo/.../l07/`; no stub, solution or test changed). New, in Java and in Kotlin: `PauseDemo` and
`LineCostDemo`. Solutions: 4 of 4 pass. Stubs: 1 of 4 fails, as lab step 1 says (2,379 bytes; with round 1 in the stub 747, then put back).

**Measured** (Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, JMH 1.37; load 5 to 8 at the start of each timing).

- `ReportInvestigation`, three runs of each version. The text shows run 1. `slow`: p99.99 41 to 57 microseconds, 162 to 177 GCs.
  `hoisted`: 13 to 20, 77 to 87. `scanned`: 9 to 12, 8. `noregex`: 10 to 11, 0. The JFR view and the count of samples are from run 3.
- `PauseDemo`, three runs: 92 to 99 of 100 slow calls met a pause; Kotlin 99. With `noRegex`, two runs: 0 pauses, 7 and 4 slow calls.
- `ReportBench`, three runs: the same bytes. `LineCostDemo`: the same bytes in each run; Kotlin 904, 702, 808, 2,454.
- The lab solution on JDK 21.0.13, 25.0.5 and 27.0.1 with a scratch program: 128, 56 and 56 bytes.

**From a source, and not from a run.** HdrHistogram, and the arguments of log libraries (general knowledge of the old lesson, not checked again).

**Facts that changed.** All times and shares. Old: the p99.99 was 36 ms, with 14 GCs; now it is 42 microseconds, with 170. So here the calls
that meet a pause are behind the p99.99 (one in 17,000). Old: round 1 had more GCs than before; now it has less than half, and a third for
one million calls. Old: the log line costs 810 bytes and the regex 800; now 832 and 880.

**Removed.** The flame graph of the callers (perf-06 has it). G1 and its work next to the program. The run with 2,499 bytes before the warm-up.
The last paragraph about threads that wait. The four cores and 30 busy programs.

**Not tested.** Linux, other collectors. The minutes are an estimate. The page was not built.

**Video (`videos/captions/Perf07Investigation.vtt`, section 0).** Wrong now: 27 to 29 (36 ms, 20,000 times), 64 and 65 (the GC count went up;
now it went down). Other numbers: 23, 33, 34, 47, 55 to 57, 63, 67, 68, 72, 74, 90 (810 bytes; now 832). 76 is still correct.
