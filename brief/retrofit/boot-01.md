## boot-01 Why the JVM starts slowly, and how to measure it

**Changed.** Six parts in place of four. The video stays at part 1 (section 0). The old part 2 had two concepts, so it is now
two parts: when static code runs (part 2) and the holder (part 3). New: the first request (part 5). The opening and the
closing are gone. New: "Before you start" (cls-01, perf-01, mem-06), the analogy (the corner shop), "In your work", the mistake.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | One class is yours, and the JVM loads 804 | chart, bars | four numbers (question 1). The accent is on the number, because its bar is too short. |
| 2 | none | no figure, a table | eight uses with the same two properties |
| 3 | With a holder, a start does not reach the client | compare, two panels | the same service in two versions, and an arrow is different (question 3) |
| 4 | The log says 58 ms, and the user waited for 95 ms | chart, bars | three numbers (question 1) |
| 5 | The first request waits for 235 classes, and the second for none | compare, two panels | the same request two times, with one trip more (question 3) |
| 6 | The JVM asked for 614 MB, and 63 MB are in RAM | chart, bars | four numbers (question 1) |

No isometric scene: question 6 is not the first "yes" for a part.

**Lab code** (`labs/startup/src/demo/.../l01/`; no stub, solution or test changed).

- New, with Kotlin twins: `InitTriggersDemo`, `HolderStartDemo`, `StartRangeDemo`, `FirstRequestCostDemo`, `StartFootprintDemo`.
- `FirstRequestTimer` and its twin: the client of the measurement is warm before the clock starts. Before, the outside clock
  also counted the classes that the client loaded. The client is in a class of its own, because a static field in the class of
  the service cost about 95 ms at each start. This is now the example of part 3.
- `FirstRequestTimer` and its twin also wait for the log line "started in" after the first 200. On a busy Mac, the answer came
  before this line, and the demo stopped with a `NoSuchElementException`.
- `ClassSourcesDemo` and its twin: they also count the classes before the class of the demo.
- Solutions: 9 of 9 pass. Stubs: 5 of 9 fail, as lab step 1 says.

**Measured** (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21; other work ran on the Mac).

- `ClassSourcesDemo`: 804 classes, 404 before the demo class; 817 with `-Xshare:off`. Kotlin: 916 and 937. JDK 21.0.13: 723, JDK 27.0.1: 810.
- The archive: 1,527 entries (`-XX:+PrintSharedArchiveAndExit`).
- Verification: `-Xlog:class+init -Xshare:off` has the line "Start class verification" only for the demo class and its lambda.
- `InitTriggersDemo`: the same table with JDK 21, 25 and 27, and with Kotlin.
- `StartRangeDemo`, three runs of 15 starts, middle values: Create VM 14 to 16, started in 57 to 63, first 200 93 to 112 ms. With
  `-Xshare:off`: 30 to 34, 91 to 100, 128 to 150 ms. The text has the third run.
- `HolderStartDemo`, three runs: first 200 187 to 193 ms and 97 to 100 ms; 2,418 and 1,483 classes. Kotlin: 188 and 99 ms.
- `FirstRequestCostDemo`, three runs: 32 to 35 ms and 235 classes, then 1.2 to 1.5 ms and none.
- `StartFootprintDemo`, three runs: RSS 63 to 64, 66 to 67, 2,153 to 2,154, 60 to 61 MB.

**From a source, and not from a run.** The rule of the first active use and its lock (JLS 12.4). The JDK does not verify the
classes of the boot loader: `BytecodeVerificationLocal` is false (`globals.hpp` of JDK 25), and the log agrees.

**Facts that changed.**

- "Each class is verified" was wrong. The JVM verifies only classes that it does not trust. The quiz had the same error.
- 818 classes are now 804, and 793, 19 and 5 are now 782, 16 and 5. "About 1,300 classes in the archive" is now about 1,500.
- 55, 151 and 429 ms (a busy machine with 4 cores) are now 15, 58 and 95 ms.

**Removed.** "A generated app with 300 classes loaded 1,537" (no run in this unit). The example `DeliveryCalendar` with 400 ms (the
number was made up); the worked example is now the HTTP client. `RssAnon` and `RssFile` (Linux only, no run). The aside on
`docker stats`. The verifier that loads classes in "Go deeper".

**Not tested.** Linux, a container. The minutes (70) are an estimate. The page was not built.

**Video (`videos/captions/Boot01SlowStart.vtt`, section 0).** One spoken idea is wrong:

- 39, 40, 53: "Next it verifies the bytecode", "checked item by item", "checked against the same delivery note, every single
  morning". This is true for your classes only. The core classes of the JDK are not verified.

These lines give a different number now: 11, 12 (0.151 s, 429 ms), 19 to 24 and 72 (818, 793, 19, 5), 28 (1,537), 59 and 60 (1,300, 793).
