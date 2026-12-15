## pat-08 Observer and Command

**Changed.** Six parts in place of four. The old part 1 had four concepts: the bus with a `try` (part 1, with the video), the
listener that stays (part 2), and the thread that publishes (part 3). Flows are part 4, Command is part 5, and saved
commands are part 6. The opening, the closing and the aside are gone. New: "Before you start" (conc-09, flow-07, pat-07), a
figure for each part, the analogy, "In your work", the mistake, boxes for parts 2, 3 and 6. The worked example and the
compare block are now demos that run. The video stays at section index 0.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The desk rings one bell, and a broken listener stops nobody | System, isometric | Question 6: the bus is between the desk and the listeners. Question 4 is "no": five parties, and the order of the listeners is not important. |
| 2 | 1,000 closed pages still hear each order if nobody leaves | Compare, flat | Question 3: the same bus with and without `close()`. |
| 3 | The order waits 300 ms for an email that is a listener | Chart | Question 1: three times to compare. |
| 4 | A StateFlow drops the second rye bread, because it is equal to the first | Compare, flat | Question 3: the same three sales in two kinds of flow. |
| 5 | A command that failed must not be in the history | Compare, flat | Question 3: the same commands with two orders of two lines. |
| 6 | The slip comes two times, so the bakery checks the number | Sequence, flat | Question 4: a table, a job and a bakery in turns, and the crash is between two steps. |

Scene `bell` (`brief/gen/iso/pat-08.js`): an order desk with a clerk, a bell, a cabinet (stock view), a sign (the broken
chart) and a letter tray (email). Shortest phone link: 38 units without the step mark.

**Lab code** (all in `labs/patterns/src/demo/.../l08/`; no file in `main`, `solution` or `test` changed).

- New, with Kotlin twins: `LapsedDemo` (1,000 visits, and a listener that leaves in the loop), `SlowListenerDemo` (three
  times), `SlipDemo` (a crash between send and mark), `DeskSplit` (the worked example), `StockWorkerDemo` (the compare block).
- `:patterns:solutionTest` for `l08`: 8 of 8 pass. The stubs fail 8 of 8. With only `ObservableOrders.kt` written (in a
  copy), 5 of 8 pass, as lab step 3 says.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with
`--offline`). The changes of the boxes ran in a copy of the lab module.

- `EventBusDemo`: five lines, and one line and an `IllegalStateException` without the `try`.
- `LapsedDemo`, three runs in each language: 1,000 calls and 101 MB (Java) or 102 MB (Kotlin), then 0 and 0. With an
  `ArrayList`: `ConcurrentModificationException`.
- `SlowListenerDemo`, three runs in each language: 0.00 to 0.01 ms, 301.87 to 310.19 ms, and 0.12 to 0.17 ms. Two emails: 620
  and 615 ms. An exception in a task of `submit` does not come to the caller.
- `StateVsShared` and the Java twin, and the two changes of the box. A slow collector saw 0, 3, 5 of the values 0 to 5. A late
  collector of a `SharedFlow` saw only the third event.
- `UndoDemo`: 7 and 12, and 47 with the two lines changed.
- `SlipDemo`: 4 and 2 loaves, and 0 with the mark first. `DeskSplit`, `StockWorkerDemo`, `Delegates.observable` and
  `Delegates.vetoable`: the printed lines.

**Facts that changed.** None is wrong. New: the order "mark first, then send" loses the slip (0 loaves).

**From a source, and not from a run.** "A slow collector skips fast updates" and `StateFlow` as a special `SharedFlow`
(kotlinx.coroutines API; the first also has a run). The transactional outbox (microservices.io). The reason for the deprecated
`Observable` (JDK source).

**Removed.** Kafka, RabbitMQ and Temporal as examples: no source that I read. Reactor `Sinks`: it is in the rx track. The
`Channel` for one consumer is now only in the compare block. `java.util.concurrent.Flow` is only a name in "Go deeper".

**Not tested.** The page was not built: the figures were checked with `figshot.cjs` (0 problems, light and dark). The
demos have no real database and no real mail server. The minutes (70) are an estimate.

**Video (`videos/captions/Pat08ObserverCommand.vtt`): spoken lines that are now wrong.** None. The bus, the chart, 300 ms,
the units 7 and 12, and 47 after the wrong order are all in the lesson. The video also has Command, and that is now part 5.
