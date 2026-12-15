## pat-11 Concurrency patterns that tie it all together

**Changed.** Six parts in place of four. The video stays at section index 3 (the breaker). Producer-consumer is part 1.
Balking was at the end of a large table, and it is now part 2. The bulkhead is part 3, with thread-per-message. The breaker had
its states and its race in one part; now the states are part 4 and the race for the probe is part 5. The table of the known
patterns is part 6, with guarded suspension and the limit "one program". The opening and the closing are gone. New: "Before you
start" (pat-09, conc-08, vt-03), the analogy, "In your work", the mistake, a box for each part, five figures.

**Figures.**

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 1 | The counter and the packers share only the rail | System, isometric | Question 6: the rail is between the two sides, and they never meet. Questions 1 to 5 are "no": they do not talk in turns, and no thing changes its state. |
| 2 | The flag says no, so the button does not start a second count | Sequence, flat | Question 4: the timer, the flag and the button, and the order decides who counts. |
| 3 | With the busy tone, 180 of 200 callers get a fast no | Chart, flat | Question 1: three counts to compare. |
| 4 | After 3 failures the calls stop, and one probe decides when they start again | Flow, flat | Question 5: one breaker changes its state. |
| 5 | If two threads read before one writes, the vans get two probes | Compare, flat | Question 3: the same step of two threads with `set` and with `compareAndSet`. |
| 6 | (no figure) | None | Seven names with the same two properties are a table. |

**Scene** (part 1, `brief/gen/iso/pat-11.js`). A V: the rail at the back on the centre line, the clerk and a packer as a mirror
pair at the front. Objects: rail, two persons. Phone links: 72 and 96 units, and 52 units or more are visible. Missing
objects: none.

**Lab code** (all in `labs/patterns/src/demo/.../l11/`; no file in `main`, `solution` or `test` changed).

- New, with Kotlin twins: `BreakerStatesDemo` (one thread, a clock by hand), `ProbeRaceDemo`, `BookingLayersDemo` (the worked
  example), `PickupDemo` (guarded suspension). The old worked example and the old "Java and Kotlin" had no code in the labs.
- `BreakerStatesDemo` shows the function for a failure, as the old lesson did. The lab still needs the safe version.
- `:patterns:solutionTest` for `l11`: 10 of 10 pass, four times. The stubs fail 10 of 10. In a copy: 3 pass with only
  `Bulkhead`, and 5 pass with the first half of the breaker too. The full `:patterns:solutionTest` passes.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, Gradle with `--offline`). Other
programs also used the processor during some of the runs. The changes of the boxes ran in a copy of the lab module.

- `ProducerConsumerDemo`: 1000 of 1000, three runs. With one card, or with no `close()`: `all packers finished: false`. With
  `consumeEach` and a packer that stops: `CancellationException: Channel was cancelled`.
- `StockCountDemo`: 1 ran, 7 balked, three runs. With two steps and a pause of 100 microseconds: 8, 8, 8 (Java) and 3, 8, 8
  (Kotlin) counts at once. With two steps and no pause: one count at once in most runs.
- `BulkheadDemo`: 200 served in 313, 375, 315 ms (Java) and 290, 312, 308 ms (Kotlin). With `tryAcquire`: 20 served and 180
  refused in 32, 30, 26 ms (Java) and 35, 32, 25 ms (Kotlin). With 200 permits: 200 at once.
- `BreakerStatesDemo`: the same output in each run. `BookingLayersDemo`: 3 calls; 9 calls with the breaker on the outside.
- `ProbeRaceDemo`, six runs for each language, rounds of 500 with one call: 443, 481, 471, 465, 465, 476 (Java) and 465, 465,
  470, 455, 439, 443 (Kotlin), four calls at most. `compareAndSet`: 500 each time. Two threads: 469 to 488.
- `PickupDemo`: the three lines. With a limit of 20 ms: `TimeoutException`, and `TimeoutCancellationException` in Kotlin.

**Facts that changed.** The times of the bulkhead are new (the old text had one run: 288 and 26 ms). The old box said that the
two steps with a pause of 1,000 spins give 2 or 3 counts in most runs; in my runs it was often 1, so the pause is now longer.
The nine calls with the breaker on the outside are measured. The old text only said that the retry "hides" failures.

**From a source, and not from a run.** The defaults of Resilience4j (`CircuitBreakerConfig.java`, `BulkheadConfig.java`).
`@Retryable` and `@ConcurrencyLimit` (Spring Framework reference). `StructuredTaskScope` is a preview API in Java 25 (Java SE 25
API). `Mutex.tryLock` (API of kotlinx.coroutines). The text says so at each one.

**Removed.** "Resilience4j 3 needs Java 21" and "not on Maven Central", "a preview in JDK 26 and 27": I did not check them. The
rule that Spring proxies skip a self-call: pat-05 has it. "A queue server between programs": no run and no source. The version
2.4.0 of Resilience4j: the source that I read is the main branch. "Do not swallow `InterruptedException`": exec-01 has it.

**Not tested.** The page was not built: the figures were checked with `figshot.cjs` (0 problems, light and dark). The minutes
(70) are an estimate. The race was not tested on a computer with one or two cores.

**Video (`videos/captions/Pat11*.vtt`): spoken lines that are now wrong.** None. The limit of 3, the 30 seconds and the one
probe of eight threads are the same.
