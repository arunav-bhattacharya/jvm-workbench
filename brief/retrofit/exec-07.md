## exec-07 CompletableFuture: errors, timeouts and fan-out

**Changed.** Seven parts in place of four. The old first section had two concepts (a failure skips the
steps, and the four handlers); the old third had two (`orTimeout` ends only the wait, and the second
time limit in the client); the old fourth had two (`allOf` and `anyOf`, and the safe call). Each is
now one part, with a measured demo. The opening, the closing and the aside are gone (the kitchen
ticket is the `analogy` field). New: "Before you start", one figure for each part (seven new ones; the
old fan-out figure is gone), a box with a demo for each part, and `analogy`, `in_your_world` and
`mistake` as fields. The part on the second time limit now has a demo that runs; before, it had a
story with a pool of 20 threads and 30 seconds. The compare block shows the two helpers of
`FanOutDemo` in Java and Kotlin (the two ran); the old coroutine version did not run in this repo and
is gone. The drill is new (the answers that came in time); the old drill was almost the worked example.
The video stays at section index 0, with the same subject (a failure skips each step until a
handler). The generator is `brief/gen/exec-07.py`.

**Lab code** (`labs/executors/src/demo/.../l07/`, Java and Kotlin for each).

- `HandlersDemo` (new): the four handlers after a success and after a failure; it prints if the
  function ran and what the next step gets.
- `ThreadBackDemo` (new): a pool of 2 threads, a real `HttpClient` and an `HttpServer` on the
  loopback address of the computer (`/slow` answers after 1,500 ms, `/fast` at once). Each future has
  `orTimeout(200 ms)`; `-Pargs=client` gives each request `timeout(150 ms)`. No network service and
  no key: the server is in the same JVM.
- `FanOutDemo`: two new modes, `limit` (`orTimeout(200 ms)` and `handle` on each call) and `onelimit`
  (one `orTimeout(200 ms)` on the combined future). The helpers `safe` and `lowest` are now methods.
  The clock starts after the threads and the classes are ready, so the lines show about 55, 105 and
  305 ms (before: about 70, 125 and 320 ms). A failure with no cause now prints its own class.
- `KeepsRunningDemo`: the clock starts after the thread and the classes are ready; new first line
  `starts the call`; the texts of two lines changed.
- `ErrorPathDemo`, `WrapDemo`, the stubs, the solution and `QuoteAggregatorTest` did not change.

**Measured** (the test Mac, three runs each if not said).

- `ErrorPathDemo`: no numbered line, and the apology; with `early`: lines 1, 2, 3 and the spare
  steak. The same lines in each run. The handlers got a `CompletionException`.
- `HandlersDemo`: the same eight lines in each run. `exceptionally` and `exceptionallyCompose` did
  not run after a success; only `whenComplete` after a failure left the next step with the failure.
- `WrapDemo`: the same six lines in each run (as the old lesson).
- `KeepsRunningDemo`: the future failed at 208 to 214 ms on `ForkJoinPool.commonPool-delayScheduler`;
  the call returned at 608 to 611 ms; the pool closed at 618 to 627 ms. The old lesson gave 236, 695
  and 702 ms from JDK 21 on another computer. With `cancel`: `cancel(true)` returned `true` at 210 to
  214 ms, no `interrupted` line, the call returned at 601 to 611 ms (the old lesson: 243 and 773 ms).
- The same class files on JDK 21.0.13 (Homebrew, this Mac), one run: the timer thread is
  `CompletableFutureDelayScheduler`.
- `ThreadBackDemo`: the two slow futures failed at 204 to 211 ms; the future of the fast call failed
  with `TimeoutException` at 512 to 525 ms; its task never ran; the threads were free at 1,509 to
  1,515 ms. With `client`: the slow calls ended with `HttpTimeoutException` at 153 to 155 ms, and
  the fast call returned 21.50 after 4 to 7 ms.
- `FanOutDemo`: `all` failed at 309 to 310 ms (the old lesson: 336 ms); `any` failed at 59 to 64 ms
  (old: 161 ms); `safe` gave 19.80 at 312 to 316 ms (old: 353 ms); `limit` gave 21.50 at 214 to
  217 ms, and the mill answered at 310 to 312 ms; `onelimit` failed with `TimeoutException` at 207 to
  214 ms.
- Scratch tests, one run each if not said (`Scratch7.java`, `Worked7.java`, `Drill7.java`): a
  `whenComplete` that throws: after a success the next step got the new exception, after a failure
  the first one. `exceptionNow()` returned the `IllegalStateException` on the future and one stage
  later. `supplyAsync(fails).thenApply(A).whenComplete(B).exceptionally(C).thenAccept(D)` printed B,
  C, D. A handler that throws `new CompletionException(cause)`: the next handler got the cause.
  `ex instanceof TimeoutException`: `true` on the future with `orTimeout`, `false` one stage later.
  `cancel(true)`: the task of `submit` got an interrupt, the task of `supplyAsync` ran to its end,
  `isCancelled()` was `true` for the two. `completeOnTimeout(value, 100 ms)` on a call of 400 ms: the
  value after 108 ms, the call ended at 405 ms (not in the lesson text). `thenCompose`,
  `thenCombine` and `thenAccept` after a failure: 0 of 3 ran. The worked example: no price in 1 s
  with no limit; 20.10 after 362 to 370 ms with the limit and the fallback (three runs); a
  `TimeoutException` after 417 ms when the backup also did not answer; the counter had
  `TimeoutException` and `IllegalStateException`. `firstSuccess`: 21.50 after 102 to 110 ms (three
  runs), `anyOf`: the failure after 55 ms, two calls that fail: failed after 108 ms. `orTimeout` on a
  shared future: the second caller got `TimeoutException`; with `copy()`: the value. The drill
  answer: `[market, farm]` after 205 to 212 ms (three runs).
- Lab: the stubs fail 7 tests of 7 with `UnsupportedOperationException`; `:executors:solutionTest`
  passes 7 of 7 for `l07`, three runs.
- The Kotlin twins, one run each, printed the same lines with times in the same ranges
  (`FanOutDemoKt safe`: 321 ms). The Kotlin code of the text, the worked example, the drill and
  "Go deeper" compiled with `kotlinc` in a scratch file, and the drill answer and `firstSuccess` ran.
- Read in the JDK 25.0.5 `src.zip`: `@since 9` on `orTimeout`, `completeOnTimeout` and `copy`,
  `@since 12` on `exceptionallyCompose`, `@since 19` on `exceptionNow`, the text of `cancel` ("this
  value has no effect"), and the test `d.result == null` in `AsyncSupply.run`.

**Gone from the lesson.** The pool of 20 threads with a supplier that hangs for 30 s (a story, not a
run; `ThreadBackDemo` takes its place). The aside on `@Timeout` of frameworks. The coroutine compare
block. `delayedExecutor` (the lesson on scheduled executors has a measured result for it).

**Video lines that are now wrong** (`videos/captions/Exec07CfErrors.vtt`, cue numbers).

- 5: "Last time, the ticket for table 4 ...". The lesson names no lesson by its place.
- 51: "The future fails right on time, at 236 milliseconds." The lesson gives 211 ms.
- 54: "The supplier answers at 695". The lesson gives 611 ms.
- 72: "A failure, at 336 milliseconds." The lesson gives 310 ms.
- 80: "at 353 milliseconds the next step picks the lowest price". The lesson gives 315 ms.
- 55: the hold music. Not wrong; the lesson does not have it.

**Not tested.** A real supplier on a different computer: the HTTP server of `ThreadBackDemo` runs in
the same JVM. A time limit in other clients (a database driver, a message client): `in_your_world`
names them and gives no setting. JDK versions other than 25.0.5 and 21.0.13. The minutes (70) are
an estimate: 15 to read, 24 for the boxes, 15 for the lab, 6 for the questions, 5 for the drill, 6
for the video.

### Figures, second pass

- Part 2 (index 1). Was: table of cards. Now: no figure. Reason: the list and the output block already give the two properties of the four handlers.
- Part 3 (index 2). Was: table of cards. Now: flow (question 5). Reason: one failure goes from a future to the next stage, and gets a wrapper there.
- Part 5 (index 4). Was: chart, two bars. Now: chart, a timeline (question 1). Reason: the fast call is the victim, and the old chart did not show it.
- Part 7 (index 6). Was: compare, four rows of words. Now: compare on one time scale (questions 1 and 3). Reason: the limit cuts one call or the full request, and a grid of words is not a figure. The forms `all` and `safe` stay in the text.
