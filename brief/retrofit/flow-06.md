## flow-06 Errors, completion, retries and timeouts

**Changed.** Five parts in place of four. The old section on the timeout also had the timeout in a
background job: that is now part 5, with its own demo, `SilentTimeout`. The video stays at index 0,
with `catch`. The opening and the closing are gone. New: "Before you start", one figure for each part
(part 1 is an isometric scene, `brief/gen/iso/flow-06.js`; four flat ones: two lists of cards, one
time line and one flow of events), the analogy, the mistake, "In your work". New facts with a run: an
operator that does not check who threw gives `Flow exception transparency is violated`; work in
`onEach` above `catch` against work in `collect { }`; a caught exception ends the upstream
(`[1, -1]`); `retry(2)` with a predicate, and with a collector that throws, gives 1 collection; a
tally of five good orders (`ok=0 failed=5`, and `stopped=5` with the third branch); `emit` in
`onCompletion` after a good end and after a failure; the timer of `timeout` does not run while the
collector works (300 ms of work behind a limit of 100 ms); an `IOException` in `launchIn` next to a
timeout; Reactor with the limit of 1 s (1,037 to 1,044 ms). Changed facts: Reactor's loaf came after
1,960 to 1,974 ms (old: "prints the same times" and "about 1,950"); Reactor's backoff made its calls
at 0, 104 to 105, 307 to 311 and 711 to 717 ms (old: "both ring at 0, 100, 300 and 700 ms"). The lab
has three hints in place of four. The minutes are 70 (old: 38).

**Lab code** (all in `labs/flows/src/demo/.../l06/`; no file in `main`, `solution` or `test` changed).

- `CatchNet.kt`: three new blocks (an operator with no check, the place of the work, a caught
  exception ends the upstream). `CatchNetJava.java`: the row with `[1, -1]`.
- `RetryReplay.kt`: two new lines (the predicate, the collector that throws). `RetryReplayJava.java`:
  the real time of each call, in place of a time rounded to 50 ms.
- `CompletionCauses.kt`: the blocks on `emit` in `onCompletion` and on the tally.
  `CompletionCausesJava.java`: the tally.
- `FlakyBakery.kt`: a block on what the timer measures. Its block on `launchIn` is now in
  `SilentTimeout`. `FlakyBakeryJava.java`: case E (a limit of 1 s), and no rounded column.
- New: `SilentTimeout.kt` and `SilentTimeoutJava.java`.
- `:flows:solutionTest` for `l06`: 12 of 12 pass (2 runs). The stubs fail 12 of 12. With the code of
  step 2, 6 fail. With the code of step 3, 1 fails. The stubs are back in their first state.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21,
kotlinx.coroutines 1.11.0, Reactor 3.8.8; each demo 3 runs through Gradle). The five Kotlin demos gave
the same output in 3 runs.

- `CatchNetKt`: the table of part 1, the same for `catch` and `myCatch`; with no check, the caller saw
  `IllegalStateException: Flow exception transparency is violated`; `serve` in `onEach` above `catch`:
  the caller saw nothing; `[1, -1]`. `CatchNetJava`: the same in 3 runs.
- `RetryReplayKt`: `[flour, eggs, flour, eggs, butter]`; 3 collections for `retry(2)`; 1 and 1 for the
  two new lines; the message of `retry(0)`; calls at 0, 100, 300 and 700 ms. `RetryReplayJava`: calls
  at 0, 104 to 105, 307 to 311 and 711 to 717 ms, `RetryExhaustedException: Retries exhausted: 3/3`.
- `CompletionCausesKt`: the table of part 3; `[a, b, done]`; `emit` after a failure threw
  `IOException: line dropped`; the tallies; `single()` takes 2 values and `first()` takes 1.
  `CompletionCausesJava`: `cancel` above `take(1)`, `{cancel=5}`, the two messages of `single()`.
- `FlakyBakeryKt`: A 390 ms and 3 calls; B calls at 0, 400, 900, 1,600, backup at 1,900, loaf at
  1,930; C 20 ms; D 800 ms; E calls at 0, 400, 900, backup at 1,000, loaf at 1,030; rolls at 0 and
  300 ms with no timeout; `Timed out waiting for 100ms` for a first roll after 150 ms.
  `FlakyBakeryJava`: B loaf after 1,960 to 1,974 ms; E loaf after 1,037 to 1,044 ms.
- `SilentTimeoutKt`: handler heard nothing and scope active for the timeout; handler heard the
  `IOException` and the `BakeryTimeout`, scope not active; `Timed out after 50ms of _virtual_ ...`.
  `SilentTimeoutJava`: the error consumer heard `java.util.concurrent.TimeoutException`.
- Read in the sources jars: `operators/Errors.kt` and `operators/Delay.kt` of kotlinx.coroutines
  1.11.0; `Retry.java` of reactor-core 3.8.8.

**From a source, and not from a run** (the text says so, or the box "Go deeper" says so).

- The default jitter of 0.5 in Reactor's `Retry.backoff`.
- The upstream and the collector fail together: the exception of the upstream goes out, with the other
  one as suppressed (the old lesson had messages; they had no run in the lab).
- The default `Long.MAX_VALUE` of `retry`, `retryWhen` in place of a retry in `catch`, the second
  coroutine in `timeout`, the annotation `@FlowPreview`.

**Removed.**

- `withTimeoutOrNull(250) { flow.toList() }` loses its values; the name of the coroutine in the message
  of `withTimeout`; a gap of 100 ms passed and a gap of 101 ms did not; `onEmpty`. No run.
- "A failed backup forgets the first one ... with no cause and nothing suppressed", and
  `addSuppressed`. The lesson has the run of case D: the caller sees the failure of the backup.
- "`timeout(d)` arrived in kotlinx.coroutines 1.7.0" and "has no public constructor". No run, and not
  necessary for the task.
- The third terminal failure, `single()` on an empty flow: it is still in the demo output.
- The "Check yourself" questions, and the old try step that deleted a line of `myCatch` (it is now a
  block of the demo).

**Not tested.** A copied exception of the debug tool (Go deeper). The Java code of `myCatch` in part 1
and in the drill is a sketch with no run. The minutes (70) are an estimate: 13 to read, 22 for the
boxes, 15 for the lab, 5 for the questions, 5 for the drill, 6 for the video, and the worked example.

**Scene.** Part 1 uses `O.things.stove` with a cook in mint (the upstream), a `counter` with a covered
`dish` (the pass, `catch`), a round `table` with a customer (the collector) and a `register` (the desk
of the caller). Two persons. The accent is on the tag of the pass. All three links have a step mark.
The shortest link of the phone drawing shows 67.5 units outside its mark. Missing object: a telephone
in the hand of the cook, and a plate of crackers. The scene has a covered plate. The cancel of the
caller is in the table of the part, and not in the scene.

**Video `flow06-upstream` (`videos/captions/Flow06Upstream.vtt`), at section index 0: spoken lines that
the lesson no longer gives.**

- "Remember the inspector from lesson 2". The lesson names that lesson by its subject.
- "A net is strung under the cook's side of the line". The lesson and its scene have the pass with
  crackers in place of a net.
- "Reactor's backoff rings at the same times". The calls of the Reactor twin came 4 to 17 ms later.
- "outside tests adds jitter": this fact is now from the source of Reactor, and not from a run.
- No number is wrong: 50 and 100 ms; 1, then minus 1; flour, eggs, flour, eggs, butter; four
  collections; 0, 100, 300 and 700 ms are the results of the new runs.

### Figures, second pass

The lesson has no isometric scene now, and `brief/gen/iso/flow-06.js` is deleted.

- Part 1: isometric scene -> flow. Reason: one exception goes through two questions, and the scene had no second check (question 5).
