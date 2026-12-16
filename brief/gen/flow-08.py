"""Lesson flow-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/flow-08.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0, Reactor 3.8.8). The runs are
listed in brief/retrofit/flow-08.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, figure, sequence

lab = "labs/flows/src"
P = "kotlin/workbench/flows/l08"
J = "java/workbench/flows/l08"
DOC = "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/"
SRC = "https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/kotlinx-coroutines-core/common/src/flow/"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :flows:demo -Pmain=workbench.flows.l08.{cls}"
def demo(name, twin=True):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
            "file": f"{lab}/demo/{P}/{name}.kt",
            "alt": twin and {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                    "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}}
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

KDOC = "https://kotlinlang.org/api/kotlinx.coroutines/"
TEST = "https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/kotlinx-coroutines-test/README.md"
TURBINE = "https://github.com/cashapp/turbine/blob/trunk/README.md"
def tour():
    """The two test classes of part 5: Turbine for Kotlin, StepVerifier for Java."""
    k, j = f"{lab}/test/{P}/TurbineTourTest.kt", f"{lab}/test/{J}/StepVerifierTourTest.java"
    cmd = "./gradlew :flows:test --tests 'workbench.flows.l08.%s'"
    return {"lang": "kotlin", "title": "TurbineTourTest.kt", "src": read(k), "run": cmd % "TurbineTourTest", "file": k,
            "alt": {"lang": "java", "title": "StepVerifierTourTest.java", "src": read(j), "run": cmd % "StepVerifierTourTest", "file": j}}

# ------------------------------------------------------------------ part 1
K_BRIDGE = """fun DemoProbe.events(): Flow<ProbeEvent> = callbackFlow {
    val registration = register(object : ProbeEventListener {
        override fun onEvent(event: ProbeEvent) { trySend(event) }   // on the thread of the probe
        override fun onError(error: Throwable) { close(error) }      // the flow fails
        override fun onClosed() { close() }                          // the flow completes
    })
    awaitClose { registration.unregister() }
}

launch { probe.events().collect { println("got $it") } }
yield()
probe.fire(ProbeEvent(0, 61))   // no listener is there"""
J_BRIDGE = """// Java equivalent with Reactor: Flux.create runs its lambda in subscribe(), so the listener is there
Flux<ProbeEvent> events = Flux.create(sink -> {
    ProbeRegistration registration = probe.register(new ProbeEventListener() {
        public void onEvent(ProbeEvent e) { sink.next(e); }
        public void onError(Throwable t) { sink.error(t); }
        public void onClosed() { sink.complete(); }
    });
    sink.onDispose(registration::unregister);
});
events.subscribe(e -> System.out.println("got " + e));
probe.fire(new ProbeEvent(0, 61));   // got ProbeEvent(seq=0, celsius=61)"""

S0 = """Some libraries call you. The oven probe of this lesson has a listener, and it calls `onEvent` for each reading. Here a `callbackFlow` makes a flow from that listener. The collector starts, gives one turn to other coroutines with `yield()`, and then the probe sends a reading. Does the collector get it?

""" + pair(K_BRIDGE, J_BRIDGE) + """

No. `ProbeBridge` printed these lines on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0):

```text
fired with listeners=0
[probe] registered (listeners=1)
```

Think of a hatch with a shelf between the probe and the collector. `collect` starts one more coroutine, and your block runs in that coroutine. The block opens the hatch with `register`. One `yield()` started the collector, but the second coroutine did not run yet. So the reading found no hatch. When the demo first waited for the registration, the collector got the reading.

The bridge has three rules:

1. Put a value on the shelf with `trySend`. It never waits. `send` is a suspend function, and a plain listener method cannot call it.
2. Call `close(error)` for a failure, and `close()` for the end.
3. End the block with `awaitClose`. It waits until the flow ends, and then removes the listener.

The demo ended the flow in four ways: `take(2)`, a cancel, an error and a close. The probe printed `unregistered` each time.

Without `awaitClose`, the collector gets an `IllegalStateException`. Its text starts with `'awaitClose { yourCallbackOrListener.cancel() }' should be used in the end of callbackFlow block`. Reactor has no such check. After `take(1)` on a `Flux.create` with no `onDispose`, the probe still had one listener, and there was no message.

For a callback that comes only one time, use `suspendCancellableCoroutine`. For two coroutines of your own that feed one flow, use `channelFlow`.

Next action: do the box below, and write the first two `[probe]` lines before you run the demo."""
def late(wide):
    label = ("Three parties in turns: the collector, the coroutine of the callbackFlow, and the probe. 1: collect starts the coroutine, and the coroutine does not run yet. "
             "2: the probe fires reading 0 while it has no listener, so reading 0 is lost. 3: the coroutine runs and calls register, and now the probe has one listener. "
             "4: the next reading goes from the probe into the channel with trySend. 5: the collector gets it.")
    return sequence(label, [(("The collector", "Collector"), "sky"), (("The callbackFlow block", "Block"), "mint"), (("The probe", "Probe"), "peach")],
                    [("call", 0, 1, ("collect starts it", "starts it")), ("note", 2, ("reading 0 is lost", "0 is lost"), "acc", "listeners = 0"),
                     ("call", 1, 2, ("register: listeners = 1", "register")), ("call", 2, 1, ("the next reading: trySend", "trySend")),
                     ("reply", 1, 0, ("the next reading", "a reading"))], wide)

FIG0 = figure("The probe sent reading 0 before the listener was there, so the reading was lost",
              "The collector, the block of the `callbackFlow` in its own coroutine, and the probe. The time goes from the top to the bottom.",
              late(True), late(False),
              "From `ProbeBridge` on the test Mac: `fired with listeners=0` came before `registered (listeners=1)`. When the demo first waited for the registration, the collector got the reading.")

# ------------------------------------------------------------------ part 2
K_BURST = """fun FakeProbe.readings(): Flow<ProbeReading> = callbackFlow { /* register, trySend, awaitClose */ }
    .buffer(500)   // the same channel, now with 500 places"""
J_BURST = """// Java equivalent with Reactor: Flux.create has a buffer with no limit, so set one
Flux<ProbeReading> readings = Flux.create(sink -> { /* register, sink.next, onDispose */ })
    .onBackpressureBuffer(500);"""

S1 = """`trySend` does not wait, so it can fail. The channel of a `callbackFlow` has 64 places. The probe keeps its old readings, and sends all of them at once when you connect. `ProbeBurst` sent 200 readings to a collector that waited for the first one. How many came through?

65. One reading went directly to the waiting collector, and 64 filled the places. The other 135 calls of `trySend` returned a failure, and nobody read that result.

So select the buffer yourself. A `buffer` or a `conflate` directly after `callbackFlow` changes its one channel:

| After `callbackFlow { }` | Failures | The collector got |
|---|---|---|
| nothing | 135 | 65 readings |
| `.buffer(Channel.UNLIMITED)` | 0 | 200 readings |
| `.conflate()` | 0 | 0 and 199 |
| `.buffer(10, DROP_OLDEST)` | 0 | 0, and 190 to 199 |
| `.buffer(10, DROP_LATEST)` | 0 | 0 to 10 |

The last three rows also lose readings, but `trySend` reports no failure. You made that selection, so you know which ones are lost.

""" + pair(K_BURST, J_BURST) + """

`trySendBlocking` looks like a safe form. With a full channel, it holds the thread of the probe until there is a place. In the demo, a thread of the probe sent 200 readings, and the collector needed 2 ms for each one. With `trySend`, the thread ended in less than 1 ms, and 135 readings were lost. With `trySendBlocking`, no reading was lost, and the thread was blocked for 339 to 351 ms. That run uses real time, so your numbers are different.

Use `trySendBlocking` only if the library calls you on a thread that can wait. Use `UNLIMITED` only if the source stops.

Next action: do the box below, and write the five results before you run the demo."""

def burst(wide):
    label = ("One bar for a burst of 200 readings, in three parts. 1 reading went to the collector that waited. 64 readings filled the places of the channel. "
             "135 calls of trySend returned a failure, and these readings are lost.")
    W, x0 = (700, 10) if wide else (340, 10)
    k = (W - 20) / 200
    s = Svg(W, 106, label)
    a, b = x0 + k, x0 + 65 * k
    s.rect(x0, 34, k, 40, "bar mint", rx=1).rect(a, 34, 64 * k, 40, "bar lilac", rx=2).rect(b, 34, 135 * k, 40, "bar acc", rx=3)
    s.text(a + 32 * k, 59, "64", "lbl num").text(b + 67.5 * k, 59, "135", "lbl num on-acc")
    s.text(x0, 14, "1: the collector that waited" if wide else "1: the waiting collector", "cap sm", "start").line(x0 + k / 2, 20, x0 + k / 2, 30, "ln")
    s.text(x0 if not wide else a + 32 * k, 94, "places of the channel" if wide else "places", "cap sm", "middle" if wide else "start")
    s.text(b + 67.5 * k, 94, "trySend returned a failure" if wide else "trySend failed", "cap sm")
    return s.svg()

FIG1 = figure("Of 200 readings, 1 went to the collector, 64 filled the channel, and 135 calls of trySend failed",
              "A burst of 200 readings into a `callbackFlow` with the default channel. The full bar is 200.",
              burst(True), burst(False),
              "From `ProbeBurst`, part 1, the same in three runs on the test Mac. The collector got 65 readings: 1 + 64. The table has the counts for the other buffers.")

# ------------------------------------------------------------------ part 3
K_FACE = """class ProbeApi(private val probe: FakeProbe) {
    fun readings(): Flow<ProbeReading> = probe.readings()          // for Kotlin callers
    fun readingsFlux(): Flux<ProbeReading> = readings().asFlux()   // for Java callers
}"""
J_FACE = """// The Java caller sees only Reactor types
List<ProbeReading> firstTwo = new ProbeApi(probe).readingsFlux().take(2).collectList().block();"""

S2 = """Java code cannot call `collect` of a flow, because `collect` is a suspend function. Give Java a `Flux`, and not a `Flow`:

""" + pair(K_FACE, J_FACE) + """

The two libraries slow a source in different ways. A Reactor subscriber says how many items it can take, with `request(n)`. That number is the **demand**. A flow has no such call: it suspends. Two functions change one into the other.

`asFlux()` gives a flow to Reactor. Nothing runs before the first request. In `ReactorDemand`, the probe had 0 listeners after `subscribe`, and 1 after `request(2)`.

Each `emit` calls the subscriber, and uses one unit of the demand. At 0, the flow waits in `emit`. After `request(2)`, the subscriber had 1 and 2, but only `emit(1)` had a return. A cancel of the subscription removed the listener.

`asFlow()` gives a `Flux` to Kotlin. It asks for items in groups, and the `buffer` after it sets the size of a group. The source here has 300 items:

| Kotlin side | Requests to the `Flux` |
|---|---|
| `asFlow()` | 64, and 64 more after each 64 items |
| `asFlow().buffer(10)` | 10 each time, 31 in all |
| `asFlow().conflate()` | one time, with no limit |
| `asFlow().take(3)` | 64, and then a cancel |

Look at the thread also. `asFlux()` with no argument runs the flow on the thread that calls it or wakes it. The demo printed `main` before a `delay`, and `kotlinx.coroutines.DefaultExecutor` after it.

With the probe, the subscriber ran on the thread of the probe, `probe-io`. So a slow subscriber holds the probe. Use `asFlux(Dispatchers.IO)`, or `publishOn` in Reactor. With `Dispatchers.IO`, the two lines were from a worker thread.

The `Context` of Reactor also comes through. The flow read `table-7` from `contextWrite` in its `ReactorContext`.

Next action: do the box below, and write the two lines of part 2 before you run the demo."""

def demand(wide):
    label = ("After request(2): emit(1) returned, emit(2) waits, and emit(3) did not start. The subscriber has the items 1 and 2.")
    if wide:
        s = Svg(700, 122, label)
        s.text(10, 37, "The flow", "lbl", "start"); s.text(10, 91, "The subscriber has", "lbl", "start")
        for x, t, c, hue in ((188, "emit(1)", "returned", "sky"), (358, "emit(2)", "waits for a request", "acc"), (528, "emit(3)", "not started", "stone")):
            s.card(x, 10, 160, 44, t, hue, sub=c)
        for x, t in ((188, "1"), (358, "2")): s.card(x, 64, 160, 44, t, "mint")
        s.text(608, 91, "demand: 0", "cap sm")
        return s.svg()
    s = Svg(340, 160, label)
    s.text(10, 16, "The flow", "lbl", "start"); s.text(10, 98, "The subscriber has", "lbl", "start")
    for x, t, c, hue in ((10, "emit(1)", "returned", "sky"), (120, "emit(2)", "waits", "acc"), (230, "emit(3)", "not started", "stone")):
        s.card(x, 24, 100, 44, t, hue, sub=c)
    for x, t in ((10, "1"), (120, "2")): s.card(x, 106, 100, 44, t, "mint")
    s.text(280, 132, "demand: 0", "cap sm")
    return s.svg()

FIG2 = figure("After request(2), the subscriber has 1 and 2, and the flow waits in emit(2)",
              "The calls of `emit` in the flow, and the items of a Reactor subscriber that asked for two.",
              demand(True), demand(False),
              "From part 2 of `ReactorDemand`, the same in three runs on the test Mac. `request(3)` then woke the flow.")

# ------------------------------------------------------------------ part 4
K_CLOCK = """@Test
fun `the task at 100 needs runCurrent`() = runTest {
    val fired = mutableListOf<Long>()
    launch { delay(100); fired += currentTime }
    advanceTimeBy(100)
    assertThat(fired).isEmpty()
    runCurrent()
    assertThat(fired).containsExactly(100L)
}"""
J_CLOCK = """// Java equivalent with reactor-test: this clock includes the end point
@Test
void theTaskAtTenSecondsRuns() {
    StepVerifier.withVirtualTime(() -> Mono.delay(Duration.ofSeconds(10)).map(tick -> "late"))
        .expectSubscription()
        .thenAwait(Duration.ofSeconds(10))
        .expectNext("late")
        .expectComplete()
        .verify(Duration.ofSeconds(1));
}"""

S3 = """A test of a flow with real waits is slow. `runTest` has a clock of its own, **virtual time**. The clock goes directly to the next task, so a `delay` takes no real time. Three calls move that clock, and each one stops at a different point. `TestClock` has one task at 100 ms and one at 200 ms:

| Call | Clock | Tasks that ran |
|---|---|---|
| `advanceTimeBy(100)` | 100 | none |
| then `runCurrent()` | 100 | 100 |
| then `advanceUntilIdle()` | 200 | 100, 200 |

`advanceTimeBy(100)` runs each task before 100, and not the task at 100. With `advanceTimeBy(101)`, the task ran. So write `runCurrent()` after `advanceTimeBy(n)`. The clock of Reactor includes the end point:

""" + pair(K_CLOCK, J_CLOCK) + """

`advanceUntilIdle()` does not wait for `backgroundScope`. That scope is for a coroutine with no end, and `runTest` cancels it when the test ends. With only a thermometer in that scope, `advanceUntilIdle()` stopped at 0 with 0 readings. `advanceTimeBy(5_000)` and `runCurrent()` gave 5 readings. Use those two calls for a hot flow.

The coroutine of a test waits for its turn. That is also the repair for the reading of part 1. Start the collector, call `runCurrent()` for the registration, and then send the reading.

Two mistakes end in an `UncompletedCoroutinesError`:

- A wait for a value that cannot come. `take(3)` waited for a third value of a `StateFlow` that gave only two. The text was `After waiting for 500ms, the test body did not run to completion`.
- A sharing coroutine in the scope of the test. `stateIn(this, WhileSubscribed(), 0)` never ends. The text was `there were active child jobs`, and it named `TestScope.backgroundScope` as the correct scope.

The demo sets a timeout of 500 ms, in real time. The documentation gives 60 seconds as the default.

Next action: do the box below, and write the four lines of part 1 before you run the demo."""

def clock(wide):
    label = ("One time scale with a task at 100 ms and a task at 200 ms. advanceTimeBy(100) goes from 0 to 100 and runs no task. "
             "runCurrent at 100 runs the task at 100. advanceUntilIdle goes from 100 to 200 and runs the task at 200.")
    W, x0, x1 = (700, 170, 560) if wide else (340, 16, 250)
    x = lambda t: x0 + (x1 - x0) * t / 200
    step, top = (40, 8) if wide else (52, 22)
    rows = (("advanceTimeBy(100)", 0, 100, "no task", "acc"), ("runCurrent()", 100, 100, "task at 100", "sky"), ("advanceUntilIdle()", 100, 200, "task at 200", "sky"))
    s = Svg(W, top + step * 3 + (22 if wide else 14), label)
    for i, (name, a, b, ran, hue) in enumerate(rows):
        y = top + i * step
        s.text(10 if wide else x0, y + 19 if wide else y - 6, name, "lbl", "start")
        s.line(x(0), y + 14, x(200), y + 14, "axis")
        if a == b: s.rect(x(a) - 5, y + 1, 10, 26, "card " + hue, rx=4)
        else: s.rect(x(a), y + 1, x(b) - x(a) - 3, 26, "card " + hue, rx=4)
        s.text(W - 10, y + 19, ran, "cap sm", "end")
    for t in (0, 100, 200): s.text(x(t), top + step * 3 + (8 if wide else 2), "0" if t == 0 else f"{t} ms", "cap sm mute")
    return s.svg()

FIG3 = figure("advanceTimeBy(100) stops at 100 and does not run the task at 100",
              "Three calls in sequence on the virtual clock, and the task that each one ran.",
              clock(True), clock(False),
              "From part 1 of `TestClock`, the same in three runs on the test Mac.")

# ------------------------------------------------------------------ part 5
K_TURB = """probe.readings().test {                    // the listener is registered before the block runs
    probe.fire(first)
    assertThat(awaitItem()).isEqualTo(first)
    probe.fail(IOException("probe connection lost"))
    assertThat(awaitError()).hasMessage("probe connection lost")
}"""
J_TURB = """// Java equivalent: StepVerifier subscribes, and then runs each step in sequence
StepVerifier.create(api.readingsFlux())
    .then(() -> probe.fire(first))
    .expectNext(first)
    .then(() -> probe.fail(new IOException("probe connection lost")))
    .expectErrorMessage("probe connection lost")
    .verify(Duration.ofSeconds(5));"""

S4 = """Turbine is a library for tests of flows. It collects the flow, writes each event in a list, and you read the list one event at a time:

""" + pair(K_TURB, J_TURB) + """

`test { }` starts the collection before your block runs. So the listener is there, and the problem of part 1 is gone. The eight tests of `TurbineTourTest` show the rules:

- An event that you do not read fails the test with `Unconsumed events found`.
- An error is an event: `awaitError()` returns it, and does not throw it.
- A wait of the flow is virtual, and the timeout of Turbine is real. A `delay` of 10 s passed with a timeout of 200 ms.
- A value of a `SharedFlow` before `test { }` is lost. The test failed with `No value produced in 500ms`.

But Turbine takes each value at once. It is a writer who never misses a word. A real collector can be slow, and Turbine does not show that:

| Test | Turbine got | A standard collector got |
|---|---|---|
| A `StateFlow` with two writes in sequence | ORDERED, COOKING, SERVED | ORDERED, SERVED |
| A burst of 500 through 64 places | 500 readings | 65 readings |

The cause is the dispatcher, the part that selects when a coroutine runs. Turbine uses `UnconfinedTestDispatcher`, which runs the collector inside the call that wakes it. The default of `runTest` is `StandardTestDispatcher`. There, the collector waits for `runCurrent()`.

So use Turbine for the values of a flow and their sequence. Use a standard collector in `backgroundScope` for a lost value or a full buffer. In the first row, the `StateFlow` has only one place, so a collector that waits gets only the last value.

Next action: do the box below, and then find the test of the lab that does not use Turbine."""

def two(wide):
    label = ("A StateFlow got ORDERED, COOKING and SERVED. Turbine got the three values. A standard collector got ORDERED and SERVED, and not COOKING.")
    vals = ("ORDERED", "COOKING", "SERVED")
    if wide:
        s = Svg(700, 122, label)
        for y, name in ((10, "Turbine got"), (64, "A standard collector got")): s.text(10, y + 27, name, "lbl", "start")
        for x, t in zip((220, 380, 540), vals):
            s.card(x, 10, 150, 44, t, "acc" if t == "COOKING" else "mint")
            if t != "COOKING": s.card(x, 64, 150, 44, t, "sky")
        s.text(455, 91, "not seen", "cap sm")
        return s.svg()
    s = Svg(340, 160, label)
    for y, name in ((24, "Turbine got"), (106, "A standard collector got")): s.text(10, y - 8, name, "lbl", "start")
    for x, t in zip((10, 120, 230), vals):
        s.card(x, 24, 100, 44, t, "acc" if t == "COOKING" else "mint")
        if t != "COOKING": s.card(x, 106, 100, 44, t, "sky")
    s.text(170, 132, "not seen", "cap sm")
    return s.svg()

FIG4 = figure("Turbine got COOKING, and a standard collector of the same flow did not",
              "The code wrote COOKING and then SERVED with no wait between them.",
              two(True), two(False),
              "From test 4 of `TurbineTourTest` and part 3 of `TestClock`, the same in three runs on the test Mac.")

# ------------------------------------------------------------------ record
L = {
 "id": "flow-08",
 "format": 2,
 "title": "Bridges and tests: callbackFlow, Reactor and runTest",
 "minutes": 75,
 "goal": "By the end, you can make a flow from a listener, remove the listener at the end, and lose no reading in a burst. You can give the flow to Java as a `Flux`. You can test a flow on virtual time, and select Turbine or a standard collector for each test.",
 "before": [
  {"id": "flow-03", "idea": "`channelFlow` runs your block in its own coroutine, with a channel between it and the collector."},
  {"id": "flow-04", "idea": "A `buffer` directly after such a flow changes its one channel. The default has 64 places."},
  {"id": "co-10", "idea": "`runTest` runs coroutines on a virtual clock, so a `delay` takes no real time."}
 ],
 "warmup": {
  "q": "A test runs `backgroundScope.launch { probe.readings().collect { got += it } }`. `readings()` is a correct `callbackFlow`. The next line is `probe.fire(reading)`, and then comes `runCurrent()`. What is in `got`?",
  "options": ["`[reading]`, because `launch` started the collection", "Nothing: the listener came after the reading", "`[reading]` two times, one for each turn", "Nothing, because `collect` throws an exception"],
  "answer": 1,
  "why": "In `runTest`, `launch` puts the collector in a queue. The block with `register` runs at `runCurrent()`, after the reading. `ProbeBridge` shows the same gap with no test library: `fired with listeners=0`, and then `registered`."
 },
 "sections": [
  {"h": "`collect` starts, and the listener comes later: the first reading is lost", "body": S0, "figure": FIG0,
   "refs": [{"title": "callbackFlow (kotlinx.coroutines API)", "url": DOC + "callback-flow.html", "kind": "docs"},
            {"title": "awaitClose (kotlinx.coroutines API)", "url": KDOC + "kotlinx-coroutines-core/kotlinx.coroutines.channels/await-close.html", "kind": "docs"}],
   "try": {"title": "Connect the probe", "minutes": 5,
    "steps": ["Read `ProbeBridge.kt`. For each block, write the `[probe]` lines and the values of the collector.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Find the line of the exception that tells you the repair.",
              "Run the Reactor twin, and compare its blocks 0 and 1 with the Kotlin blocks."],
    "code": demo("ProbeBridge"),
    "expect": "Block 0 prints `fired with listeners=0` before `registered`, and the collector gets nothing. Block 0b waits for the registration, and the collector gets the reading. Block 1 throws the `IllegalStateException`. Blocks 2 to 4 each print `unregistered`: after `take(2)`, after the `IOException` and after the close. Block 5 shows a `trySend` on a closed channel: `isSuccess=false isClosed=true`. The output was the same in three runs on the test Mac.\n\nThe Java twin gets the reading in block 0. In block 1, it still has `listeners=1` after `take(1)`, with no error."}},
  {"h": "A full channel makes `trySend` fail, so select the buffer for the burst", "body": S1, "figure": FIG1,
   "refs": [{"title": "ProducerScope and the buffer of callbackFlow (kotlinx.coroutines API)", "url": DOC + "callback-flow.html", "kind": "docs"}],
   "try": {"title": "Send 200 readings at once", "minutes": 5,
    "steps": ["Read `ProbeBurst.kt`. For each of the five buffers, write the number of failures and the values of the collector.",
              "Run the command of the box, and compare. Part 2 uses real threads, so its times change.",
              "Run the Reactor twin. Find the strategy that gives the same result as `conflate()`."],
    "code": demo("ProbeBurst"),
    "expect": "135 failures for the default buffer, and then the values of the table. The first block prints 64, because its `take(64)` stops there: 65 calls succeeded. In part 2, `trySend` gives 135 failures and 65 readings. `trySendBlocking` gives 0 failures and 200 readings, and the thread of the probe needed 339 to 351 ms in six runs on the test Mac. Your time is different.\n\nIn Reactor, `BUFFER` is the default, and it kept all 200. `LATEST` gives `[0, 199]`, the same as `conflate()`. `DROP` gives `[0]`. `ERROR` gives 0, and then an `OverflowException`."}},
  {"h": "`asFlux()` gives the flow to Java, and a missing request makes `emit` wait", "body": S2, "figure": FIG2,
   "refs": [{"title": "Flow.asFlux (kotlinx-coroutines-reactor API)", "url": KDOC + "kotlinx-coroutines-reactor/kotlinx.coroutines.reactor/as-flux.html", "kind": "docs"},
            {"title": "Publisher.asFlow (kotlinx-coroutines-reactive API)", "url": KDOC + "kotlinx-coroutines-reactive/kotlinx.coroutines.reactive/as-flow.html", "kind": "docs"}],
   "try": {"title": "Count the requests", "minutes": 5,
    "steps": ["Read `ReactorDemand.kt`. Write the requests of each line in part 1, and the two lines of part 2.",
              "Run the command of the box, and compare.",
              "In part 5, find the thread of `onNext`, and say who waits if the subscriber is slow.",
              "Run the Java twin. It sees only Reactor types."],
    "code": demo("ReactorDemand"),
    "expect": "Part 1 has the requests of the table. `buffer(0)` asks for one item each time. Part 2: after `request(2)`, the subscriber has `[1, 2]`, and `emit` returned for `[1]`. After `request(3)`, the two lists are `[1, 2, 3, 4, 5]` and `[1, 2, 3, 4]`.\n\nPart 4: `table-7`, and `no ReactorContext` without it. Part 5: 0 listeners, then 1, and 0 after the cancel. `onNext` runs on `probe-io`. The output was the same in three runs on the test Mac.\n\nIn the Java twin, the operators of Reactor make the requests. `limitRate(10)` asks for 10 and then 8 each time. `publishOn` and `flatMap` ask for 256 and then 192."}},
  {"h": "`advanceTimeBy(n)` stops before the task at `n`, so call `runCurrent()` after it", "body": S3, "figure": FIG3,
   "refs": [{"title": "kotlinx-coroutines-test: README at the tag 1.11.0", "url": TEST, "kind": "docs"}],
   "try": {"title": "Move the test clock", "minutes": 5,
    "steps": ["Read `TestClock.kt`. Write each line before you run it, also the two errors.",
              "Run the command of the box, and compare. Parts 4 and 5 each need 500 ms of real time.",
              "Read the last line of part 5, and find the scope that it names."],
    "code": {**{k: v for k, v in demo("TestClock", twin=False).items() if v}, "solo": True},
    "expect": "Part 1: `t=100 fired=[]`, `t=100 fired=[100]`, `t=200 fired=[100, 200]`, and then `t=101 fired=[100]` for `advanceTimeBy(101)`. Part 2: `t=0 polls=0`, and then `t=5000 polls=5`. Part 3: `[ORDERED, SERVED]` for the standard collector, and the three values for the unconfined one. Parts 4 and 5 each end in an `UncompletedCoroutinesError`. The output was the same in three runs on the test Mac.\n\nThis demo has no Java twin. The virtual clock of Reactor is in `reactor-test`, and only the tests of this lab have it: see test 6 of `StepVerifierTourTest`."}},
  {"h": "Turbine gets each value, so it does not show what a slow collector loses", "body": S4, "figure": FIG4,
   "refs": [{"title": "Turbine: README", "url": TURBINE, "kind": "docs"}],
   "try": {"title": "Read the flow with Turbine", "minutes": 5,
    "steps": ["Read `TurbineTourTest.kt`. For each test, cover the `assertThat` line and say what it checks.",
              "Run the command of the box. The eight tests pass.",
              "In tests 4 and 5, compare the values of Turbine with the values of the standard collector.",
              "Run `StepVerifierTourTest`, and find the test for the end point of the clock."],
    "code": tour(),
    "expect": "The eight tests pass. Turbine gets ORDERED, COOKING and SERVED, and the standard collector gets ORDERED and SERVED. Turbine gets 500 readings through 64 places, and the standard collector gets 65. Test 6 waits 500 ms of real time. The six tests of `StepVerifierTourTest` pass also. The results were the same in three runs on the test Mac."}}
 ],
 "analogy": "A wireless probe is in the roast, in the oven. It calls, and it does not wait for an answer. So the house puts a hatch with a shelf between the probe and the diary keeper. A waiter at the hatch takes each call and puts the reading on the shelf. The diary keeper takes the readings from the shelf at her own pace.\n\nThree things can go wrong. The probe calls before the waiter opens the hatch, and nobody hears it. The shelf has 64 places, and the probe brings 200 readings. Or the dinner ends, and nobody closes the hatch, so the probe calls on.\n\nThe picture breaks at the full shelf. A real waiter sees the reading fall. `trySend` only returns a failure, and you see it only if your code reads the result.",
 "in_your_world": "You meet this with each library that calls you: a message client, a file watcher, a socket, a sensor. Look at three things in such a bridge.\n\nFirst, find the result of `trySend`. If nobody reads it, the code needs a buffer for the largest burst, or a drop policy that you selected.\n\nSecond, find the public functions that return a `Flow`. If Java code calls them, add one that returns a `Flux`.\n\nThird, find the tests with Turbine. They do not prove that a buffer is large enough. One test with a standard collector does.",
 "mistake": "The usual mistake is a test that sends the value too early. The test starts a collector with `launch`, and the next line calls `probe.fire(...)`. The listener is not there, and the test fails or waits. Many people then add a `delay`. Use `runCurrent()` after the `launch`, or Turbine's `test { }`. In the code of the program, do not expect the first value: ask the library for its current state after the registration.",
 "compare": {
  "title": "One bridge for the probe: Flux.create and callbackFlow",
  "java": {"title": "ProbeReadings.java (Reactor)", "src": "static Flux<ProbeReading> readings(FakeProbe probe) {\n    return Flux.<ProbeReading>create(sink -> {\n        Registration registration = probe.register(new ProbeListener() {\n            @Override public void onReading(ProbeReading r) { sink.next(r); }  // runs the subscriber here\n            @Override public void onError(Throwable t) { sink.error(t); }\n            @Override public void onClosed() { sink.complete(); }\n        });\n        sink.onDispose(registration::unregister);   // there is no message if you forget it\n    })\n    .onBackpressureBuffer(500);                    // the default buffer has no limit\n}"},
  "kotlin": {"title": "ProbeReadings.kt (callbackFlow)", "src": "fun FakeProbe.readings(): Flow<ProbeReading> = callbackFlow {\n    val registration = register(object : ProbeListener {\n        override fun onReading(reading: ProbeReading) { trySend(reading) }   // never blocks the probe\n        override fun onError(error: Throwable) { close(error) }\n        override fun onClosed() { close() }\n    })\n    awaitClose { registration.unregister() }   // without it, collect throws\n}.buffer(500)                                  // the default is 64 places"},
  "note": "The two bridges have the same lines, and four things are different.\n\nThe time of the registration: `Flux.create` registers in `subscribe()`. `callbackFlow` registers when its coroutine runs.\n\nThe end: without `awaitClose`, Kotlin throws an exception. Without `onDispose`, Reactor keeps the listener, with no message.\n\nThe buffer: `callbackFlow` has 64 places, and `trySend` fails after that. `Flux.create` kept all 200 readings, because its buffer has no limit. A source that does not stop can then fill the memory.\n\nThe thread: the Kotlin collector runs on its own dispatcher, and the probe only puts a reading in the channel. After a plain `asFlux()`, the subscriber runs on the thread of the probe, as in Reactor."
 },
 "worked": {
  "title": "Give the probe to Java, and test the two sides",
  "steps": [
   {"say": "Start with the bridge of the lab. It registers one listener for each collector, and never blocks the probe. It closes the channel on an error and at the end. It has 500 places, because the probe sends up to 500 old readings at the start.",
    "code": "fun FakeProbe.readings(): Flow<ProbeReading> = callbackFlow {\n    val registration = register(object : ProbeListener {\n        override fun onReading(reading: ProbeReading) { trySend(reading) }   // 1. put it on the shelf\n        override fun onError(error: Throwable) { close(error) }              // 2. fail the flow\n        override fun onClosed() { close() }                                  // 3. complete it\n    })\n    awaitClose { registration.unregister() }                                 // 4. remove the listener\n}.buffer(500)", "lang": "kotlin",
    "alt_code": "// Java equivalent of the same four steps\nstatic Flux<ProbeReading> readings(FakeProbe probe) {\n    return Flux.<ProbeReading>create(sink -> {\n        Registration registration = probe.register(new ProbeListener() {\n            @Override public void onReading(ProbeReading r) { sink.next(r); }  // 1.\n            @Override public void onError(Throwable t) { sink.error(t); }      // 2.\n            @Override public void onClosed() { sink.complete(); }               // 3.\n        });\n        sink.onDispose(registration::unregister);                               // 4.\n    }).onBackpressureBuffer(500);\n}", "alt_lang": "java"},
   {"say": "Give Java a `Flux`. The flow starts at the first request, so the listener comes then, and not at `subscribe()`. A cancel of the subscription cancels the flow, and `awaitClose` removes the listener.",
    "code": "class ProbeApi(private val probe: FakeProbe) {\n    fun readings(): Flow<ProbeReading> = probe.readings()\n    fun readingsFlux(): Flux<ProbeReading> = probe.readings().asFlux()\n}", "lang": "kotlin",
    "alt_code": "// The Java test: no request at first, so there is no listener\nStepVerifier.create(api.readingsFlux(), 0)\n    .then(() -> assertThat(probe.getListenerCount()).isZero())\n    .thenRequest(1)\n    .then(() -> probe.fire(first))\n    .expectNext(first)\n    .thenCancel()\n    .verify(Duration.ofSeconds(5));\nassertThat(probe.getListenerCount()).isZero();   // the cancel came to awaitClose", "alt_lang": "java"},
   {"say": "Test the burst with a standard collector. It cannot run during the burst, so the channel fills. With the default of 64 places, this test failed with `Expected size: 500 but was: 65`. With `.buffer(500)`, it passed. With Turbine, the test of the tour got 500 readings through 64 places, so Turbine does not find this error.",
    "code": "@Test\nfun `a 500-reading burst arrives in full`() = runTest {\n    val got = mutableListOf<ProbeReading>()\n    backgroundScope.launch { probe.readings().collect { got += it } }\n    runCurrent()       // the listener is there, and the collector waits\n    probe.burst(500)   // 500 calls on this thread\n    runCurrent()\n    assertThat(got).hasSize(500)\n}", "lang": "kotlin solo"}
  ]
 },
 "lab": {
  "title": "Connect the listener of the probe, give it to Java, and test the two sides",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/ProbeReadings.kt", f"{lab}/main/{P}/ProbeApi.kt", f"{lab}/main/{P}/Probe.kt"],
  "run": "./gradlew :flows:test --tests 'workbench.flows.l08.*'",
  "steps": [
   "Run the tests: 8 of 22 fail. The 14 tests of the two tours pass. Read one failure: it is the message of `awaitClose`.",
   "In `ProbeReadings.kt`, keep the `Registration`, close the channel from `onError` and `onClosed`, and end the block with `awaitClose`. On the test Mac, 4 tests failed after this step.",
   "Give the channel places for the 500 old readings of the probe. Do not block the thread of the probe. On the test Mac, 3 tests failed after this step.",
   "In `ProbeApi.kt`, write `readingsFlux()`. Its three tests are Java code.",
   "Run the tests until all 22 pass."
  ],
  "hints": [
   "You can call `close(error)` and `close()` from the listener object, because they are functions of the block.",
   "`Expected size: 500 but was: 65` is the 64 places and the one reading for the waiting collector. Put a `buffer(...)` directly after `callbackFlow { }`. Do not use `trySendBlocking`: the burst and the collector have the same thread in this test.",
   "`asFlux()` is in the package `kotlinx.coroutines.reactor`."
  ],
  "done_when": "All 22 tests in `workbench.flows.l08` pass."
 },
 "drill": {
  "title": "Write a bridge for a kitchen scale",
  "minutes": 5,
  "prompt": "Close this page and the lab. A library for a kitchen scale has `fun subscribe(onWeight: (Weight) -> Unit, onFailure: (Throwable) -> Unit): Cancellable`. Write `fun KitchenScale.weights(): Flow<Weight>`. It never blocks the scale, fails on `onFailure`, holds a burst of 1,000 weights, and cancels the subscription at each end of the flow. Then say in a comment what occurs without the last line of the block.",
  "answer": {"lang": "kotlin", "src": "fun KitchenScale.weights(): Flow<Weight> = callbackFlow {\n    val subscription = subscribe(\n        onWeight = { weight -> trySend(weight) },      // never blocks the thread of the scale\n        onFailure = { error -> close(error) },         // collect throws this error\n    )\n    awaitClose { subscription.cancel() }               // after take(n), a cancel, an error and a close\n}.buffer(1_000)                                        // the channel of the callbackFlow has 1,000 places\n\n// Without awaitClose, the block returns and the channel is open. Then collect throws an\n// IllegalStateException that names awaitClose.",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "// For a library with subscribe(Consumer<Weight>, Consumer<Throwable>)\nFlux<Weight> weights(KitchenScale scale) {\n    return Flux.<Weight>create(sink -> {\n        Cancellable subscription = scale.subscribe(sink::next, sink::error);\n        sink.onDispose(subscription::cancel);   // without it, the subscription stays, with no message\n    }).onBackpressureBuffer(1_000);              // the default buffer has no limit\n}"}}
 },
 "recap": [
  "A `callbackFlow` registers its listener when its own coroutine runs, so a reading directly after `launch` was lost; `awaitClose` removes the listener at each end.",
  "The default channel took 65 of 200 readings, and 135 calls of `trySend` failed with no message.",
  "`asFlux()` starts at the first request and waits in `emit` when the demand is 0; `asFlow()` asks for 64 items each time.",
  "`advanceTimeBy(100)` did not run the task at 100, and `runCurrent()` did.",
  "Turbine got each value of a `StateFlow` and all 500 readings of a burst, and a standard collector lost COOKING and 435 readings."
 ],
 "quiz": [
  {"q": "A default `callbackFlow` is followed by `.conflate()`. The collector waits for its first value. The probe sends the readings 0 to 199 in sequence. What does the collector get?",
   "options": ["0 and 199", "Only 199, because `conflate` keeps the last value", "Only 0, because the other readings have no place", "All 200 readings, but more slowly"],
   "answer": 0,
   "why": "`conflate()` gives the channel one place, and a new value replaces the old one. Reading 0 went directly to the waiting collector. The place then had 199 at the end. `ProbeBurst` printed `[0, 199]`."},
  {"q": "A subscriber of `plates.asFlux()` calls `request(2)`, and no more. The flow is `flow { for (i in 1..10) { emit(i); log += i } }`. What does the subscriber have, and what is in `log`?",
   "options": ["`[1, 2]` and `[1, 2]`", "`[1..10]` and `[1..10]`, because `asFlux` reads 64 items", "Nothing, because the flow waits for a request of 64", "`[1, 2]` and `[1]`"],
   "answer": 3,
   "why": "Each `emit` calls the subscriber and uses one unit of the demand. After the second item, the demand is 0, so the flow waits in `emit(2)`. The line `log += 2` did not run. The 64 is for the other function, `asFlow()`."},
  {"q": "`cookAndServe()` sets a `StateFlow` to COOKING and then to SERVED, with no wait between them. Which collector in a test shows that COOKING can be lost?",
   "options": ["`status.test { }` of Turbine", "A collector on `UnconfinedTestDispatcher(testScheduler)`", "A collector from `backgroundScope.launch`, with `runCurrent()` before and after", "`async { status.take(3).toList() }`, with no other call"],
   "answer": 2,
   "why": "A collector on the default dispatcher waits for `runCurrent()`. It then finds SERVED. `TestClock` printed `[ORDERED, SERVED]`. Turbine and the unconfined collector run inside each write, so they got the three values. `take(3)` ended in an `UncompletedCoroutinesError`."},
  {"q": "A test has a task with `delay(5_000)` in `backgroundScope`. It calls `advanceTimeBy(5_000)`, and then checks the result of the task. The check fails. What is the best repair?",
   "options": ["Use `advanceUntilIdle()` in place of `advanceTimeBy`", "Add `runCurrent()` before the check", "Add `delay(5_000)` before the check, and a longer timeout", "Start the task in the scope of the test"],
   "answer": 1,
   "why": "`advanceTimeBy(n)` runs each task before n, and not the task at n. In `TestClock`, `fired` was empty after `advanceTimeBy(100)`, and it had 100 after `runCurrent()`. `advanceUntilIdle()` does not wait for `backgroundScope`: it stopped at 0 with 0 readings."},
  {"q": "The lesson on hot flows shares a feed: `board = readings.stateIn(houseScope, SharingStarted.WhileSubscribed(5_000), null)`. People read only `board.value`, and nobody collects it. What do they read?",
   "options": ["The last reading of the feed", "`null` each time", "The first reading, with no later change", "An `IllegalStateException`, because there is no subscriber"],
   "answer": 1,
   "why": "`WhileSubscribed` starts the feed for the first subscriber, and a read of `.value` is not a subscription. `SharingTraps` printed `[null, null, null]` with 0 readings. Use `Eagerly` for a value that code only reads.",
   "from": "flow-07"}
 ],
 "flashcards": [
  {"front": "When does a `callbackFlow` register its listener?", "back": "When its own coroutine runs, after `collect` starts. A value before that is lost. `Flux.create` registers in `subscribe()`."},
  {"front": "The block of a `callbackFlow` ends without `awaitClose`. What occurs?", "back": "`collect` throws an `IllegalStateException` that names `awaitClose`."},
  {"front": "A collector waits on a default `callbackFlow`, and 200 readings come in sequence. How many calls of `trySend` succeed?", "back": "65: one reading for the waiting collector, and 64 places. The other 135 fail."},
  {"front": "How many items does `asFlow()` request from a `Flux`?", "back": "64, and 64 more after each 64 items. `buffer(n)` sets the number."},
  {"front": "A flow runs behind `asFlux()`, and the demand is 0. Where does it wait?", "back": "In `emit`, after the last item that the subscriber asked for. A later `request(n)` wakes it."},
  {"front": "There is a task at 100 ms. Does `advanceTimeBy(100)` run it?", "back": "No. It runs only the tasks before 100. `runCurrent()` then runs it."},
  {"front": "Why does a Turbine test not find a buffer that is too small?", "back": "Turbine takes each value at once, so the buffer never fills. Use a standard collector and `runCurrent()`."}
 ],
 "terms": [
  {"term": "callbackFlow", "plain": "A flow builder for a library that calls you. Its block registers a listener, and a channel is between the listener and the collector."},
  {"term": "awaitClose", "plain": "The last line of the block. It waits for the end of the flow, and then runs your lambda to remove the listener."},
  {"term": "trySend", "plain": "A send that does not wait. It returns a failure if the channel is full or closed."},
  {"term": "Demand", "plain": "The number of items that a Reactor subscriber asked for with `request(n)` and did not get yet."},
  {"term": "Virtual time", "plain": "The clock of `runTest`. It goes directly to the next task, so a wait takes no real time."},
  {"term": "backgroundScope", "plain": "The scope in `runTest` for coroutines with no end. `runTest` cancels them when the test ends."},
  {"term": "Turbine", "plain": "A test library that collects a flow and gives you its events one at a time."}
 ],
 "explain_back": {
  "prompt": "A friend has a test that starts `backgroundScope.launch { probe.readings().collect { ... } }` and then calls `probe.fire(r)`. The reading is lost. Say why. Then say why Turbine repairs this test, and why Turbine does not find a buffer that is too small.",
  "answer": "In `runTest`, `launch` only puts the collector in a queue. The block of the `callbackFlow`, with its `register`, runs when the test gives it a turn. So the reading comes before the listener. Turbine's `test { }` starts the collection before its block runs, so the listener is there. But Turbine uses `UnconfinedTestDispatcher`. Each `trySend` wakes the collector at once, and the reading leaves the channel. The channel never fills, so a burst of 500 goes through 64 places. To test the buffer, start a standard collector in `backgroundScope`, and call `runCurrent()`. Then send the burst, call `runCurrent()` again, and count the readings."
 },
 "deeper": {
  "minutes": 7,
  "body": "The JDK has its own stream types in `java.util.concurrent.Flow`. You need no more libraries to collect one. `FlowAdapters` of Reactive Streams changes a JDK publisher into the type that `asFlow()` takes, and it is in this lab. The demo is `./gradlew :flows:demo -Pmain=workbench.flows.l08.JdkPublisherKt`, with a Java twin.\n\nA JDK publisher with 150 items got three requests of 64, the same as a `Flux`. The second part uses the `HttpClient` of the JDK and a local server. The server writes five lines, 50 ms apart. `sendAsync` returns a future, which completes one time: use `await()`. The body is a JDK publisher with many parts: use `asFlow()`. \n\nIn three runs on the test Mac, the first line came after 16 to 21 ms, and the last one after 203 to 207 ms. So the flow got each part when it came, and not all parts at the end. Your times are different.\n\nTwo facts are from the source code of kotlinx.coroutines 1.11.0, and have no run here. In [`ReactiveFlow.kt`](https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/reactive/kotlinx-coroutines-reactive/src/ReactiveFlow.kt), `asFlow()` finds a `ContextInjector` with the `ServiceLoader` of Java. The reactor module gives one. So a `ReactorContext` of your coroutine goes to a publisher only if that module is in the program. The types of the two functions are `T : Any`, so an item cannot be `null`.\n\nOne fact is from the source code of Turbine 1.2.1: `test { }` collects on `UnconfinedTestDispatcher` when it runs in `runTest`. Tests 4 and 5 of the tour show the effect."
 },
 "sources": [
  {"title": "callbackFlow (kotlinx.coroutines API)", "url": DOC + "callback-flow.html"},
  {"title": "kotlinx-coroutines-reactor (API reference)", "url": KDOC + "kotlinx-coroutines-reactor/"},
  {"title": "ReactiveFlow.kt at the tag 1.11.0: asFlow and asPublisher (kotlinx.coroutines source)", "url": "https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/reactive/kotlinx-coroutines-reactive/src/ReactiveFlow.kt"},
  {"title": "kotlinx-coroutines-test: README at the tag 1.11.0", "url": TEST},
  {"title": "Turbine: README", "url": TURBINE}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/flow08_stage.py)
from flow08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/flow-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
