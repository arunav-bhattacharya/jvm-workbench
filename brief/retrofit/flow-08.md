## flow-08 Bridges and tests: callbackFlow, Reactor and runTest

**Changed.** Five parts, with the same five subjects as before. The video stays at index 0, with the late
registration and `awaitClose`. The opening and the closing are gone. New: "Before you start", one figure
for each part (part 1 is an isometric scene, `brief/gen/iso/flow-08.js`; four flat ones: bars, two pairs
of card rows and one time scale), the analogy, the mistake, "In your work". These old claims had no demo,
and now have a run: the collector gets the reading after the registration; `.buffer(10, DROP_LATEST)`
gives 0 to 10; `advanceTimeBy(101)` runs the task at 100; `asFlux(Dispatchers.IO)` runs on a worker; the
listener behind `asFlux()` comes with the first request; `onNext` runs on the thread of the probe; a JDK
publisher with 150 items gets three requests of 64; the body of an HTTP response as a flow. Changed fact:
`trySendBlocking` held the thread of the probe for 339 to 351 ms (old: "about 340 ms" and "300 ms or
more"). New quiz question on `advanceTimeBy` and `backgroundScope`, in place of the second question on
the late listener (the warm-up has it). The lab has three hints in place of four. The minutes are 75
(old: 40).

**Lab code** (all in `labs/flows/src/demo/.../l08/`; no file in `main`, `solution` or `test` changed).

- `ProbeBridge.kt`: block 0b, with a wait for the registration. `ProbeBurst.kt`: one more buffer.
  `TestClock.kt`: one more line in part 1.
- `ReactorDemand.kt`: `asFlux(Dispatchers.IO)` in part 3, and the new part 5 (a probe behind `asFlux()`).
  `ReactorDemandJava.java` has the same part as its block 3.
- New: `JdkPublisher.kt` and `JdkPublisherJava.java`. They use the `HttpServer` and the `HttpClient` of
  the JDK on 127.0.0.1, and no new library.
- `DemoProbe.kt`, `ProbeBridgeJava.java` and `ProbeBurstJava.java`: no change. `TestClock` has no Java
  twin, because `reactor-test` is only on the class path of the tests.
- `:flows:solutionTest` for `l08`: 22 of 22 pass (2 runs). The stubs fail 8 of 22. With the code of step
  2, 4 fail; with step 3, 3 fail; with step 4, all pass. The stubs are back in their first state.

**Measured** (test Mac: Apple M2 Max, 12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21,
kotlinx.coroutines 1.11.0, Reactor 3.8.8, Turbine 1.2.1; each demo 3 runs through Gradle).

- The same output in 3 runs: `ProbeBridgeKt`, `ProbeBridgeJava`, `ReactorDemandKt`, `ReactorDemandJava`,
  `TestClockKt`, `ProbeBurstJava`, and part 1 of `ProbeBurstKt`.
- `ProbeBurstKt` part 2 (real time, 6 runs): `trySend` 0 ms, 135 failures, 65 readings;
  `trySendBlocking` 339, 339, 341, 343, 346 and 351 ms, 0 failures, 200 readings.
- `JdkPublisherKt` (real time): requests `[64, 64, 64]`; the five lines at 16 to 21, 43 to 44, 93 to 97,
  148 to 152 and 203 to 207 ms. `JdkPublisherJava`: `[MAX]`; 1 to 3 ms for the first line and 201 to
  212 ms for the last one.
- `TurbineTourTest` (8) and `StepVerifierTourTest` (6): pass, 3 runs. The 500 and 65 readings, the
  messages of Turbine and the end point of the Reactor clock are the assertions of these tests.
- The message `Expected size: 500 but was: 65`: from the lab test after step 2.

**From a source, and not from a run.**

- The timeout of 60 seconds of `runTest`: `TestBuilders.kt` of kotlinx-coroutines-test 1.11.0.
- The `ContextInjector` and the `ServiceLoader`, and `T : Any`: `ReactiveFlow.kt` at the tag 1.11.0.
- Turbine collects on `UnconfinedTestDispatcher`: `flow.kt` of Turbine 1.2.1. The effect has a run.
- `send` cannot be called from a plain method: the rule of the Kotlin language for suspend functions.

**Removed.**

- The artifact `kotlinx-coroutines-jdk9`: it is not in the lab. The demo uses `FlowAdapters`.
- "TCK-compliant", "the subscription has no parent job", and the version of reactor-core in the pom of the
  reactor module. No run and no task.
- The learner's edits of the demos (`awaitRegistered`, `Dispatchers.IO`, 101): they are now in the demos.
- The edit of `TurbineTourTest` that deletes the line for SERVED. Test 2 shows the same message.
- `testIn` and its message outside `turbineScope`: the message has no run. Test 8 still uses `testIn`.
- "a real collector on `Dispatchers.Default` can see either". No run.
- The default timeout of 3 s of Turbine, and the JUnit timeout of 20 s.
- `CompletableFuture` from `scope.future`: it is in the lesson on coroutines and Java.
- The five "Check yourself" questions.

**Not tested.** The Java class in "Compare" and the drill have no run; they are sketches. The advice for a
state request after the registration (in "The usual mistake") is advice, and no measurement. The minutes
(75) are an estimate: 13 to read, 25 for the boxes, 15 for the lab, 5 for the questions, 5 for the
drill, 6 for the video, and the worked example.

**Scene.** Part 1 uses `O.things.oven` (lit, with the probe in the roast), `counter` with a `tray` on it
(the hatch and its shelf) and a waiter in sky, and `counter` with a `book` and the diary keeper in lilac.
Two persons. The accent is on the tag of the hatch. The shortest link of the phone drawing shows 56.4
units outside its mark. Missing objects: a hatch in a wall, and an oven probe.

**Video `flow08-mailbox` (`videos/captions/Flow08Mailbox.vtt`), at section index 0: spoken lines that the
lesson no longer gives.**

- "the hatch with a shelf from lesson 3": the lesson does not number the hatch.
- "awaitClose is you standing at the hatch": in the lesson, a waiter stands there.
- "the neighbour's kitchen runs on Reactor, a line of stations": the lesson has no neighbour.
- "the rehearsal. runTest puts dinner on a fake clock": the lesson has no rehearsal.
- "A buffer of 500 ... all 500 stored readings fit" after the burst of 200: both are right. The first is
  from the lab, the second from the demo.
- No number is wrong: 65, 64, 135, 0 and 199, 64 and 64 more, 100 and 200 are the results of the new runs.

### Figures, second pass

The lesson has no isometric scene now, and `brief/gen/iso/flow-08.js` is deleted.

- Part 1: isometric scene -> sequence. Reason: the order of `collect`, the registration and the first reading is the claim (question 4).
- Part 2: chart of the received values -> one bar in three parts. Reason: the heading is about the 135 calls that fail (question 1).
