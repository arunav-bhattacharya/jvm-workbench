"""Lesson flow-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/flow-06.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0, Reactor 3.8.8). The runs are
listed in brief/retrofit/flow-06.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, figure

lab = "labs/flows/src"
P = "kotlin/workbench/flows/l06"
J = "java/workbench/flows/l06"
DOC = "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/"
SRC = "https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/kotlinx-coroutines-core/common/src/flow/"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :flows:demo -Pmain=workbench.flows.l06.{cls}"
def demo(name):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
            "file": f"{lab}/demo/{P}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                    "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}}
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

# ------------------------------------------------------------------ part 1
K_BREAD = """flow { emit(oldLoaf); emit(withTimeout(50) { bakery.fresh() }) }   // the call takes 100 ms
    .catch { e -> emit(crackers) }
    .collect { diner.eat(it) }"""
J_BREAD = """// Java equivalent with Reactor: onErrorResume gets the errors from above it
Flux.concat(Flux.just(oldLoaf), bakery.fresh().timeout(Duration.ofMillis(50)))
    .onErrorResume(e -> Mono.just(crackers))
    .subscribe(diner::eat);"""
K_CATCH = """fun <T> Flow<T>.myCatch(action: suspend FlowCollector<T>.(Throwable) -> Unit): Flow<T> = flow {
    var fromDownstream: Throwable? = null
    try {
        collect { value -> try { emit(value) } catch (e: Throwable) { fromDownstream = e; throw e } }
    } catch (e: Throwable) {
        if (e === fromDownstream) throw e                                              // the collector threw it
        if (e is CancellationException && !currentCoroutineContext().isActive) throw e // our job is cancelled
        action(e)                                                                      // the upstream threw it
    }
}"""
J_CATCH = """// Java equivalent: the same three checks around a source that pushes into a Consumer
static <T> void myCatch(Consumer<Consumer<T>> upstream, Consumer<T> downstream, Function<Throwable, T> action) {
    RuntimeException[] fromDownstream = {null};
    try {
        upstream.accept(v -> {
            try { downstream.accept(v); } catch (RuntimeException e) { fromDownstream[0] = e; throw e; }
        });
    } catch (RuntimeException e) {
        if (e == fromDownstream[0]) throw e;                   // the consumer threw it
        if (Thread.currentThread().isInterrupted()) throw e;   // our task is cancelled
        downstream.accept(action.apply(e));                    // the upstream threw it
    }
}"""

S0 = """A cook sends out the old loaf, and then she phones the bakery for a fresh one. The call has a limit of 50 ms, and the bakery needs 100 ms. Below the cook, a `catch` sends out crackers. Does `catch` get the timeout?

""" + pair(K_BREAD, J_BREAD) + """

Yes. A timeout is a `CancellationException`, and many persons think that `catch` lets each one pass. `CatchNet` ended this flow in five ways on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0):

| How the flow ends | `catch` runs | The caller sees |
|---|---|---|
| the call throws `IOException` | yes | nothing |
| the call throws `CancellationException` | yes | nothing |
| `withTimeout` ends the call | yes | nothing |
| the diner drops a plate | no | `IllegalStateException` |
| the caller's job is cancelled | no | `JobCancellationException` |

`catch` does not sort exceptions by type. It asks who threw. The code above `catch` is the **upstream**. The code below it is the **downstream**, with the collector. Here is the operator by hand:

""" + pair(K_CATCH, J_CATCH) + """

The operator puts its own `try` around `emit`, and keeps what comes out of it. That exception is from the collector. A second check finds the cancel of its own job. Each other exception is from the upstream, and goes to your action. `myCatch` printed the same lines as `catch` in all five cases.

The first check is necessary. `CatchNet` has a version with no check. Its action ran for the dropped plate and sent crackers to a diner that had already failed. The flow stopped it: `Flow exception transparency is violated`.

So the place of the work counts. With `serve(it)` in `collect { }`, the caller got the exception of the dropped plate. With `serve(it)` in `onEach { }` above `catch`, the action got it.

A caught exception also ends the upstream. For the values 1, 2 and 3 with a `map` that fails on 2, the list was `[1, -1]`. The 3 never came.

Next action: do the box below, and write the result of the five cases before you run the demo."""
def gates(label, rows, wide):
    """A path with questions, from the top to the bottom. rows: (text, small text or None, hue, way out or None).
    A way out is (answer that leaves, text, small text, hue, answer that goes down). Each text can be a pair (wide, phone)."""
    pick = lambda t: t if t is None or isinstance(t, str) else t[0 if wide else 1]
    n = len(rows)
    if wide:
        h, gap = 44, 28
        s = Svg(700, n * (h + gap) - gap + 8, label)
        for i, (t, sub, hue, out) in enumerate(rows):
            y = 4 + i * (h + gap)
            s.card(14, y, 310, h, pick(t), hue, sub=pick(sub))
            if i < n - 1:
                s.line(169, y + h + 3, 169, y + h + gap - 4, "ln", True)
                if out:
                    s.text(181, y + h + 18, out[4], "cap sm", "start")
            if out:
                s.line(328, y + h / 2, 402, y + h / 2, "ln", True)
                s.text(363, y + h / 2 - 7, out[0], "cap sm")
                s.card(408, y, 278, h, pick(out[1]), out[3], sub=pick(out[2]))
        return s.svg()
    s = Svg(340, sum(106 if r[3] else 66 for r in rows) - 22 + 8, label)
    y = 4
    for i, (t, sub, hue, out) in enumerate(rows):
        s.card(10, y, 320, 44, pick(t), hue, sub=pick(sub))
        step = 106 if out else 66
        if out:
            s.line(76, y + 47, 76, y + 74, "ln").line(76, y + 74, 90, y + 74, "ln", True)
            s.card(96, y + 54, 234, 40, f"{out[0]}: {pick(out[1])}", out[3], "lbl sm", sub=pick(out[2]))
            s.text(42, y + 90, out[4], "cap sm", "start")
        if i < n - 1:
            s.line(36, y + 47, 36, y + step - 4, "ln", True)
        y += step
    return s.svg()

def who(wide):
    label = ("The path of one exception that arrives at catch. Question 1: did the collector throw it? If yes, it goes to the caller: the dropped plate, an "
             "IllegalStateException. If no, question 2: is our own job cancelled? If yes, it goes to the caller: a JobCancellationException. If no, the "
             "upstream threw it, and your action runs: for an IOException, for a CancellationException of the call, and for the timeout.")
    rows = [("An exception comes to catch", None, "peach", None),
            ("Did the collector throw it?", None, "stone", ("yes", ("The caller: a dropped plate", "to the caller"), "IllegalStateException", "", "no")),
            ("Is our own job cancelled?", None, "stone", ("yes", ("The caller: a cancelled job", "to the caller"), "JobCancellationException", "", "no")),
            ("Your action runs", ("the call failed, or its time was over", "the call failed, or a timeout"), "acc", None)]
    return gates(label, rows, wide)

FIG0 = figure("`catch` asks who threw, and only a failure of the upstream goes to your action",
              "The two questions of `catch`, in the order of the source, and where each exception goes.",
              who(True), who(False),
              "The five cases of `CatchNet` on the test Mac: three went to the action, and two went to the caller. After the timeout, the diner had `[old loaf, crackers]`.")

# ------------------------------------------------------------------ part 2
K_RETRY = """val received = note.retry(3).toList()
// [flour, eggs, flour, eggs, butter]"""
J_RETRY = """// Java equivalent with Reactor: retry subscribes again, so a cold Flux also starts at the top
List<String> received = note.retry(3).collectList().block();
// [flour, eggs, flour, eggs, butter]"""
K_BACK = """bakery.order("sourdough").retryWhen { cause, attempt ->
    val retry = cause is IOException && attempt < 3
    if (retry) delay(100L shl attempt.toInt())        // 100, 200, 400 ms
    retry
}"""
J_BACK = """// Java equivalent with Reactor: a backoff in the library (here with no jitter)
bakery.order("sourdough").retryWhen(Retry.backoff(3, Duration.ofMillis(100)).jitter(0)
        .filter(e -> e instanceof IOException));"""

S1 = """Make the code after a `retry` safe for the same value two times. A retry does not continue at the place of the failure.

The delivery note of the grocer has three lines: flour, eggs and butter. The first time, the reader loses its connection after line 2. What does the pantry get?

""" + pair(K_RETRY, J_RETRY) + """

`RetryReplay` printed five lines for a note of three. `retry` is a loop around the checks of `catch`. When the upstream fails, it collects the upstream again. A cold flow starts at the top for each collector. So the flour and the eggs go out again.

Count the collections, and not the retries. For a source that always fails, `retry(2)` made 3 collections. Then the third exception came out. With `retry(2) { it is IllegalStateException }`, an `IOException` gave 1 collection. When the collector threw, `retry(2)` did nothing: 1 collection, and the caller saw the exception. `retry(0)` fails at once, with `Expected positive amount of retries, but had 0`.

`retry` uses `retryWhen`. Its lambda gets the cause and an attempt number, which is 0 for the first failure. A `delay` in the lambda is a backoff, a longer wait before each new call:

""" + pair(K_BACK, J_BACK) + """

For a bakery that never answers, the calls came at 0, 100, 300 and 700 ms. Then the original `IOException` came out. The Reactor twin made its calls at 0, 104 to 105, 307 to 311 and 711 to 717 ms. It ended with a different type: `RetryExhaustedException: Retries exhausted: 3/3`.

Reactor also adds jitter, a random part of each wait, so that many clients do not call at the same time. Not measured here. Source: `Retry.java` of Reactor 3.8 sets 0.5. In Flow, you write that policy.

An idempotent consumer gives the same result for one copy or two copies of a value. In the lab, you write one: it keeps the ids of the lines that it has sent, and skips a copy.

Next action: do the box below, and write the list of the first block before you run the demo."""

def replay(wide):
    label = ("Two collections of one delivery note, and the lines that the pantry got. Collection 1: flour, eggs, then an IOException. "
             "Collection 2 starts at line 1 again: flour, eggs, butter. The pantry got five lines: flour, eggs, flour, eggs, butter.")
    rows = [("Collection 1", ["flour", "eggs", "IOException"]), ("Collection 2", ["flour", "eggs", "butter"]),
            ("The pantry got", ["flour", "eggs", "flour", "eggs", "butter"])]
    if wide:
        s = Svg(700, 152, label)
        for r, (name, cards) in enumerate(rows):
            y = 10 + r * 48
            s.text(10, y + 22, name, "lbl", "start")
            x = 156
            for c in cards:
                w = 128 if c == "IOException" else 96
                s.card(x, y, w, 34, c, "acc" if c == "IOException" else "mint" if r == 2 else "sky")
                x += w + 10
        return s.svg()
    s = Svg(340, 196, label)
    for r, (name, cards) in enumerate(rows):
        y = 4 + r * 64
        s.text(10, y + 14, name, "lbl", "start")
        x = 10
        for c in cards:
            w = 102 if c == "IOException" else 60
            s.card(x, y + 22, w, 30, c, "acc" if c == "IOException" else "mint" if r == 2 else "sky", cls="cap sm")
            x += w + 5
    return s.svg()

FIG1 = figure("After the IOException, retry(3) started at line 1 again: the pantry got 5 lines for a note of 3",
              "The lines of each collection of the note, and the lines that came out of `retry(3)`.",
              replay(True), replay(False),
              "From the first block of `RetryReplay`, the same in three runs on the test Mac.")

# ------------------------------------------------------------------ part 3
K_TALLY = """loaves(kind)
    .onCompletion { cause -> if (cause == null) tally.ok() else tally.failed(cause) }
    .first()"""
J_TALLY = """// Java equivalent with Reactor: doFinally gets a signal type, and not a cause
loaves(kind)
    .doFinally(signal -> { if (signal == SignalType.ON_COMPLETE) tally.ok(); else tally.failed(signal); })
    .next()
    .block();"""

S2 = """The kitchen counts its bread orders. An order with no exception counts as good, and each other order counts as failed. Each order takes the first loaf and stops.

""" + pair(K_TALLY, J_TALLY) + """

Five orders came in, and each one got its loaf. The tally of `CompletionCauses` printed `ok=0 failed=5`.

`onCompletion` runs one time, when the flow ends. Its `cause` is the exception that goes past that line of the chain. `first()` stops the upstream with an exception, as `take` does. So the tally saw an exception in each good order. These are the causes that the demo printed:

| How the flow ended | `cause` |
|---|---|
| with no failure | `null` |
| the upstream threw | `IOException: line dropped` |
| the collector threw | `IllegalStateException: the diner dropped the plate` |
| above `take(1)` or `first()` | `AbortFlowException` |
| below `take(1)` | `null` |
| the job was cancelled | `JobCancellationException` |

`AbortFlowException` is a `CancellationException`. So read the cause in this order: `null` is good, a `CancellationException` is stopped, and each other type is a failure. With that third branch, the tally printed `stopped=5 failed=0`. The Reactor twin shows the same trap: its tally printed `{cancel=5}`.

`onCompletion` sees an exception, but it does not stop it. A `map` failed, and a `catch` below it took the exception. The `onCompletion` above that `map` still got `map failed`. Use `catch` for a replacement value.

You can emit in `onCompletion` after a good end: the demo gave `[a, b, done]`. After a failure, `emit` threw the `IOException` again, and no value went out.

The terminal operators have their own failures. On an empty flow, `first()` threw `NoSuchElementException: Expected at least one element`. On two values, `single()` threw `IllegalArgumentException: Flow has more than one element`. For a flow of three values, `first()` took 1 from it, and `single()` took 2.

Next action: do the box below, and write the cause for each line of the first block before you run the demo."""

def causes(wide):
    label = ("A chain of five operators: flowOf(1, 2, 3), onCompletion, take(1), onCompletion, collect. "
             "The onCompletion above take(1) gets the cause AbortFlowException. The onCompletion below take(1) gets the cause null.")
    if wide:
        s = Svg(700, 84, label)
        cells = [(5, 144, "flowOf(1, 2, 3)", "sky", None), (176, 152, "onCompletion", "acc", "AbortFlowException"),
                 (355, 76, "take(1)", "lilac", None), (458, 118, "onCompletion", "mint", "null"), (603, 92, "collect()", "stone", None)]
        for x, w, t, hue, sub in cells:
            s.card(x, 16, w, 52, t, hue, sub=sub)
        for a, b in zip(cells, cells[1:]):
            s.line(a[0] + a[1] + 2, 42, b[0] - 4, 42, "ln", head=True)
        return s.svg()
    s = Svg(340, 330, label)
    cells = [("flowOf(1, 2, 3)", "sky", None, 34), ("onCompletion above take", "acc", "cause: AbortFlowException", 50),
             ("take(1)", "lilac", None, 34), ("onCompletion below take", "mint", "cause: null", 50), ("collect()", "stone", None, 34)]
    y = 8
    for i, (t, hue, sub, h) in enumerate(cells):
        s.card(50, y, 240, h, t, hue, sub=sub)
        y += h
        if i < len(cells) - 1:
            s.line(170, y + 2, 170, y + 24, "ln", head=True)
            y += 28
    return s.svg()

FIG2 = figure("Above take(1), the cause is an AbortFlowException, and below it the cause is null",
              "The same flow with two `onCompletion` operators. The values go along the arrows.",
              causes(True), causes(False),
              "From the first block of `CompletionCauses`, the same in three runs on the test Mac.")

# ------------------------------------------------------------------ part 4
K_POS = """bakery.order("sourdough")
    .timeout(300.milliseconds)            // above the retry: a limit for each call
    .retryWithBackoff()                   // 3 retries: 100, 200, 400 ms
    .timeout(1.seconds)                   // below the retry: one limit for all calls and waits
    .catch { e -> if (!isTransient(e)) throw e; emitAll(backup.order("sourdough")) }"""
J_POS = """// Java equivalent with Reactor: the same order of operators
bakery.order("sourdough")
    .timeout(Duration.ofMillis(300))
    .retryWhen(Retry.backoff(3, Duration.ofMillis(100)).jitter(0).filter(this::isTransient))
    .timeout(Duration.ofSeconds(1))
    .onErrorResume(e -> Exceptions.isRetryExhausted(e) || isTransient(e), e -> backup.order("sourdough"));"""

S3 = """Put the limit for one call above the retry, and the limit for all calls below it. The bakery is slow: each call needs 1,000 ms. The cook gives each call 300 ms, retries with a backoff, and then phones a second bakery, the backup.

""" + pair(K_POS, J_POS) + """

`FlakyBakery` ran this chain two times, first with no `timeout(1.seconds)`:

| Limits | Calls to the bakery | Call to the backup | The loaf comes at |
|---|---|---|---|
| 300 ms for each call | 0, 400, 900, 1,600 ms | 1,900 ms | 1,930 ms |
| also 1 s for all | 0, 400, 900 ms | 1,000 ms | 1,030 ms |

Each call ended at its 300 ms. The timeout came from above `retryWhen`, and the job was active. So it was a failure of the upstream, and `retryWhen` got it.

The predicate must name it. A `TimeoutCancellationException` is not an `IOException`. `isTransient` is the question "is a second try of use?". It says yes for the two types, and no for all others. Moon bread is an order that nobody can bake. The caller saw its `IllegalArgumentException` at 20 ms, after 1 call and no call to the backup.

`timeout(d)` uses one timer for the wait on each next value. The demo has a collector that takes 300 ms for each roll, behind a limit of 100 ms. No timeout came, because the timer does not run while the collector works. The wait for the first value counts: a first roll after 150 ms gave `Timed out waiting for 100ms`.

When the backup also fails, the caller gets only the second failure: `IOException: backup bakery closed`, at 800 ms.

The Reactor twin had the same shape in real time. The loaf came after 1,960 to 1,974 ms, and with the limit of 1 s after 1,037 to 1,044 ms.

`timeout` has the annotation `@FlowPreview` in version 1.11.0, so it needs an opt-in.

Next action: do the box below, and write the time of the loaf for cases A to E before you run the demo."""

def limits(wide):
    label = ("The calls to the bakery and to the backup on one scale from 0 to 2,000 milliseconds. With a limit of 300 ms for each call: "
             "bakery calls at 0, 400, 900 and 1,600 ms, backup call at 1,900 ms. With one more limit of 1 s below the retry: "
             "bakery calls at 0, 400 and 900 ms, backup call at 1,000 ms.")
    rows = [("300 ms for each: bakery", "4 calls", "sky", [0, 400, 900, 1600], False), ("300 ms for each: backup", "1,900 ms", "peach", [1900], False),
            ("and 1 s for all: bakery", "3 calls", "sky", [0, 400, 900], False), ("and 1 s for all: backup", "1,000 ms", "peach", [1000], True)]
    W, x0, x1, row, first = (700, 224, 590, 40, 8) if wide else (340, 18, 322, 56, 4)
    x = lambda ms: x0 + (x1 - x0) * ms / 2000
    s = Svg(W, first + len(rows) * row + 24, label)
    for i, (name, right, hue, at, acc) in enumerate(rows):
        y = first + i * row
        s.text(10, y + (23 if wide else 15), name, "lbl", "start")
        s.text(W - 10, y + (23 if wide else 15), right, "lbl num", "end")
        base = y + (18 if wide else 36)
        s.line(x(0), base, x(2000), base, "axis")
        for ms in at:
            s.rect(x(ms) - 6, base - 10, 12, 20, "card " + ("acc" if acc else hue), rx=3)
    y = first + len(rows) * row + 16
    for ms, t in ((0, "0"), (1000, "1,000 ms"), (1900, "1,900 ms")):
        if wide or ms < 1900:
            s.text(x(ms), y, t, "cap sm mute")
        else:
            s.text(332, y, t, "cap sm mute", "end")
    return s.svg()

FIG3 = figure("A limit of 1 s below the retry moved the call to the backup from 1,900 ms to 1,000 ms",
              "The start of each phone call. The bakery needs 1,000 ms for each order.",
              limits(True), limits(False),
              "From cases B and E of `FlakyBakery` in virtual time, the same in three runs on the test Mac.")

# ------------------------------------------------------------------ part 5
K_LOUD = """breadUpdates()                                     // has timeout(50.milliseconds)
    .catch { e -> if (e is TimeoutCancellationException) throw BakeryTimeout(e) else throw e }
    .launchIn(refresherScope)                      // the handler of the scope gets BakeryTimeout"""
J_LOUD = """// Java equivalent with Reactor: no translation, because TimeoutException is an ordinary error
breadUpdates()                                     // has timeout(Duration.ofMillis(50))
    .subscribe(loaf -> board.show(loaf), e -> alarms.bakeryFailed(e));"""

S4 = """In a background job, a timeout that no `catch` takes ends the job, and no handler hears it. A job refreshes the bread board with `launchIn`. Its scope has a `CoroutineExceptionHandler`, which logs each failure. The bakery does not answer in time. What does the log show?

`SilentTimeout` printed this for a timeout and for an `IOException`:

```text
== a timeout leaves launchIn
  handler heard: nothing
  job cancelled=true, scope active=true
== an IOException leaves launchIn
  handler heard: IOException: line dropped, cause null
  job cancelled=true, scope active=false
```

The timeout leaves the job as a `TimeoutCancellationException`, which is a `CancellationException`. A coroutine that ends with that type is a cancelled coroutine, and not a failed one. So the handler gets no call, and the scope stays active. The board shows the old bread, and no person knows why.

Translate the timeout at the end of the chain into an exception of your own:

""" + pair(K_LOUD, J_LOUD) + """

With the `catch`, the demo printed `handler heard: BakeryTimeout: the bakery timed out, cause TimeoutCancellationException`. The scope was not active after it, because a failed child cancels its parent. Use a `SupervisorJob` in the scope if its other jobs must continue.

Reactor does not have this trap. Its `timeout` sends a `java.util.concurrent.TimeoutException`, which is an ordinary error. The error consumer of `subscribe` got it.

In a test, compare the type of a timeout, and not its message. In `runTest`, the message of `withTimeout` started with "Timed out after 50ms of _virtual_". In `runBlocking`, it was "Timed out waiting for 50 ms".

Next action: do the box below, and then search your code for `launchIn` with a `timeout` above it."""

def silent(wide):
    label = ("Two background jobs. Job 1: a TimeoutCancellationException leaves the flow, the job is cancelled, and the handler hears nothing. "
             "Job 2: catch throws a BakeryTimeout, the job fails and its scope is cancelled, and the handler hears BakeryTimeout.")
    if wide:
        s = Svg(700, 136, label)
        for y, a, b, c, hue in ((8, "TimeoutCancellationException", "scope stays active", "heard nothing", "acc"),
                                (76, "BakeryTimeout", "scope is cancelled", "heard BakeryTimeout", "mint")):
            s.card(6, y, 260, 50, a, "peach")
            s.card(304, y, 160, 50, "Job ends", "sky", sub=b)
            s.card(502, y, 190, 50, "Handler", hue, sub=c)
            s.line(268, y + 25, 298, y + 25, "ln", head=True)
            s.line(466, y + 25, 496, y + 25, "ln", head=True)
        return s.svg()
    s = Svg(340, 270, label)
    for y, a, b, c, hue in ((6, "TimeoutCancellationException", "scope stays active", "heard nothing", "acc"),
                            (142, "BakeryTimeout", "scope is cancelled", "heard BakeryTimeout", "mint")):
        s.card(8, y, 324, 34, a, "peach")
        s.card(8, y + 66, 152, 50, "Job ends", "sky", sub=b)
        s.card(192, y + 66, 140, 50, "Handler", hue, sub="BakeryTimeout" if hue == "mint" else c)
        s.line(84, y + 36, 84, y + 62, "ln", head=True)
        s.line(162, y + 91, 187, y + 91, "ln", head=True)
    return s.svg()

FIG4 = figure("The handler of the scope heard nothing of the timeout, and it heard the translated exception",
              "Two background jobs with the same timeout of 50 ms. The second one has a `catch` that throws `BakeryTimeout`.",
              silent(True), silent(False),
              "From `SilentTimeout`, the same in three runs on the test Mac.")

# ------------------------------------------------------------------ record
L = {
 "id": "flow-06",
 "format": 2,
 "title": "Errors, completion, retries and timeouts",
 "minutes": 70,
 "goal": "By the end, you can say which exceptions a `catch` gets and which ones pass it. You can say what a `retry` sends again, and read the cause in `onCompletion`. You can build a slow call with a limit for each try, a backoff and a backup. You can make a timeout visible in a background job.",
 "before": [
  {"id": "flow-02", "idea": "`take` stops the upstream with an `AbortFlowException` that comes out of `emit`. After a collector throws, a flow must not emit again."},
  {"id": "co-05", "idea": "A timeout is a cancel from a timer: `withTimeout` throws a `TimeoutCancellationException`, which is a `CancellationException`."},
  {"id": "co-06", "idea": "A `CoroutineExceptionHandler` gets a failure that no parent takes. It gets no call for a cancel."}
 ],
 "warmup": {
  "q": "A flow emits the old loaf, then phones the bakery in `withTimeout(50)`. Below it is `.catch { emit(crackers) }`. The bakery needs 100 ms. What does the collector get?",
  "options": ["The old loaf. Then the timeout goes to the caller, because it is a `CancellationException`", "The old loaf, and then crackers", "Nothing: the timeout cancels the collector", "The old loaf, and then a normal end"],
  "answer": 1,
  "why": "`CatchNet` printed `[old loaf, crackers]`, and the caller saw nothing. The timeout came from the upstream, and the job of the collector was active. To `catch`, that is a failure of the upstream. `catch` lets two things pass: an exception from the collector, and the cancel of its own job."
 },
 "sections": [
  {"h": "`catch` gets the failures from above it, and it checks who threw", "body": S0, "figure": FIG0,
   "refs": [{"title": "catch (kotlinx.coroutines API)", "url": DOC + "catch.html", "kind": "docs"}],
   "try": {"title": "End the bread course in five ways", "minutes": 5,
    "steps": ["Read `CatchNet.kt`. For each of the five cases, write if `catch` runs and what the caller sees.",
              "Run the command of the box from the `labs` folder, and compare. Each case has a line for `catch` and a line for `myCatch`.",
              "Read the block with the operator that does not check who threw. Then compare the two lines on the place of the work.",
              "Run the Reactor twin, and find the two lines for `serving`."],
    "code": demo("CatchNet"),
    "expect": "The first three cases get `[old loaf, crackers]`, and the caller sees nothing. For the dropped plate, the caller sees `IllegalStateException: the diner dropped the plate`. For the cancelled job, it sees `JobCancellationException`. `catch` and `myCatch` agree on each line.\n\nThe operator with no check sees the dropped plate. Then the caller sees `IllegalStateException: Flow exception transparency is violated`. With `serve` in `onEach` above `catch`, the caller sees nothing. The last block prints `[1, -1]`. The output was the same in three runs on the test Mac.\n\nIn the Reactor twin, the dropped plate reaches the caller when `serve` is below `onErrorResume`. It gives crackers when `serve` is above it."}},
  {"h": "A retry collects the flow again from the top", "body": S1, "figure": FIG1,
   "refs": [{"title": "retryWhen (kotlinx.coroutines API)", "url": DOC + "retry-when.html", "kind": "docs"},
            {"title": "retry (kotlinx.coroutines API)", "url": DOC + "retry.html", "kind": "docs"}],
   "try": {"title": "Read the note two times", "minutes": 4,
    "steps": ["Read the first block of `RetryReplay.kt`. Write the list that the pantry gets.",
              "Read the second block. Write the number of collections for `retry(2)`, for the predicate, and for the collector that throws.",
              "Run the command of the box, and compare. Then read the times of the block with the backoff.",
              "Run the Reactor twin. Its times are real."],
    "code": demo("RetryReplay"),
    "expect": "The pantry gets `[flour, eggs, flour, eggs, butter]`. `retry(2)` makes 3 collections, and the list ends with `PHONE THE GROCER`. The predicate for `IllegalStateException` gives 1 collection, and so does the collector that throws. `retry(0)` fails with `Expected positive amount of retries, but had 0`. The calls with the backoff come at 0, 100, 300 and 700 ms. The output was the same in three runs on the test Mac.\n\nThe Reactor twin gets the same five lines. Its calls came at 0, 104 to 105, 307 to 311 and 711 to 717 ms. It ended with `RetryExhaustedException: Retries exhausted: 3/3`. Your times are different."}},
  {"h": "`onCompletion` gets the cause of the end, and a good order can have a cause", "body": S2, "figure": FIG2,
   "refs": [{"title": "onCompletion (kotlinx.coroutines API)", "url": DOC + "on-completion.html", "kind": "docs"},
            {"title": "single (kotlinx.coroutines API)", "url": DOC + "single.html", "kind": "docs"}],
   "try": {"title": "Read the cause of each end", "minutes": 4,
    "steps": ["Read the first block of `CompletionCauses.kt`. Write the cause for each of the eight lines.",
              "Run the command of the box, and compare. Find the two lines around `take(1)`.",
              "Read the two lines of the tally, and find the branch that makes the difference.",
              "Run the Reactor twin, and find the signal above `take(1)`."],
    "code": demo("CompletionCauses"),
    "expect": "The cause is `null` for the good end and below `take(1)`. It is `AbortFlowException: Flow was aborted, no more elements needed` above `take(1)` and above `first()`. For `job.cancel()`, it is `JobCancellationException: StandaloneCoroutine was cancelled`.\n\nThe tally prints `ok=0 failed=5`, and then `ok=0 stopped=5 failed=0`. `single()` takes 2 values, and `first()` takes 1. The output was the same in three runs on the test Mac.\n\nReactor prints `cancel` above `take(1)`, `onComplete` below it, and a tally of `{cancel=5}`. Its `single()` on two values throws `IndexOutOfBoundsException: Source emitted more than one item`."}},
  {"h": "Above the retry, a timeout limits one call, and below it a timeout limits all calls", "body": S3, "figure": FIG3,
   "refs": [{"title": "timeout (kotlinx.coroutines API)", "url": DOC + "timeout.html", "kind": "docs"}],
   "try": {"title": "Time a bakery that does not answer", "minutes": 5,
    "steps": ["Read the cases A to E in `FlakyBakery.kt`. For each one, write the end time and the number of calls to each bakery.",
              "Run the command of the box, and compare.",
              "Read the last block: a collector that needs 300 ms, behind a limit of 100 ms. Write if a timeout comes, and compare.",
              "Run the Reactor twin for cases B and E. Its times are real."],
    "code": demo("FlakyBakery"),
    "expect": "A: the loaf comes at 390 ms from the corner bakery, after 3 calls. B: calls at 0, 400, 900 and 1,600 ms, and the loaf of the backup at 1,930 ms. C: the caller sees `IllegalArgumentException: nobody bakes moon bread` at 20 ms. D: the caller sees `IOException: backup bakery closed` at 800 ms. E: the limit ends the calls at 1,000 ms, and the loaf of the backup comes at 1,030 ms.\n\nThe slow collector gets its two rolls at 0 and 300 ms with no timeout. The output was the same in three runs on the test Mac.\n\nThe Reactor twin printed the loaf after 1,960 to 1,974 ms for B, and after 1,037 to 1,044 ms for E. Your times are different."}},
  {"h": "In a background job, a timeout is silent: translate it", "body": S4, "figure": FIG4,
   "refs": [{"title": "Coroutine exceptions handling (Kotlin docs)", "url": "https://kotlinlang.org/docs/exception-handling.html", "kind": "read"}],
   "try": {"title": "Listen to the exception handler", "minutes": 4,
    "steps": ["Read `SilentTimeout.kt`. For each of the three jobs, write what the handler hears and if the scope is active after it.",
              "Run the command of the box, and compare.",
              "Read the message of `withTimeout` in the last block, and compare it with the message in `CatchNet`.",
              "Run the Reactor twin."],
    "code": demo("SilentTimeout"),
    "expect": "The timeout: `handler heard: nothing`, and the scope is active. The `IOException`: the handler hears it, and the scope is not active. The translated timeout: the handler hears `BakeryTimeout: the bakery timed out, cause TimeoutCancellationException`, and the scope is not active.\n\nThe last line starts with `Timed out after 50ms of _virtual_`. The output was the same in three runs on the test Mac. In the Reactor twin, the error consumer hears `java.util.concurrent.TimeoutException`."}}
 ],
 "analogy": "The cook orders bread by phone from the bakery at the corner. Sometimes the line fails, and sometimes nobody answers. So the cook has a routine. She phones again after a wait, and each wait is longer. Then she phones a second bakery.\n\nAt the pass, a plate of crackers is ready for an evening with no bread. The diner sits at the table, and the desk at the door took the order.\n\nIf the kitchen fails, the pass sends crackers. If the diner drops a plate, the pass does nothing, and the desk hears it. If the diner goes home, the desk stops the order, and no person phones a bakery.\n\nThe picture breaks at the dropped plate. A real waiter brings crackers to that diner also. `catch` never sends a value to a collector that threw.",
 "in_your_world": "You meet this in each client that calls a service. An HTTP call has a limit and a retry with a backoff. An old value from a cache is the backup. Look at three things in your code.\n\nFirst, find each `retry`, and ask what occurs when the same item comes two times. A row in a database needs a key that makes the second write harmless.\n\nSecond, find each counter in `onCompletion`, and look for the branch on `CancellationException`. Without it, each `first()` counts as a failure.\n\nThird, find each `timeout` in a background job. Give it a `catch` that throws an exception of your own.",
 "mistake": "The usual mistake is a retry that names only `IOException`, behind a `timeout`: `.timeout(300.milliseconds).retryWhen { cause, attempt -> cause is IOException && attempt < 3 }`. A timeout is a `TimeoutCancellationException`, and not an `IOException`. So the predicate says no, and the first slow call ends the chain. Name the two types in one function, as `isTransient` in the lab does. With it, `FlakyBakery` made its calls at 0, 400, 900 and 1,600 ms.",
 "compare": {
  "title": "One slow call to a bakery in Kotlin Flow and in Reactor",
  "java": {"title": "Reactor", "src": "Mono<Loaf> freshLoaf(String kind) {\n    return Mono.defer(() -> bakery.order(kind))\n        .timeout(Duration.ofMillis(300))                          // TimeoutException: an ordinary error\n        .retryWhen(Retry.backoff(3, Duration.ofMillis(100))       // jitter is on if you do not set it\n            .filter(e -> e instanceof IOException || e instanceof TimeoutException))\n        .timeout(Duration.ofSeconds(1))                           // one limit for all calls\n        .onErrorResume(e -> Exceptions.isRetryExhausted(e) || e instanceof TimeoutException,\n                       e -> backup.order(kind));                  // the loaf after 1,037 to 1,044 ms\n}"},
  "kotlin": {"title": "Kotlin Flow", "src": "@OptIn(FlowPreview::class)\nfun freshLoaf(kind: String): Flow<Loaf> =\n    bakery.order(kind)\n        .timeout(300.milliseconds)                // TimeoutCancellationException: a cancellation\n        .retryWhen { cause, attempt ->            // you write the waits, the limit and the jitter\n            val retry = isTransient(cause) && attempt < 3\n            if (retry) delay(100L shl attempt.toInt())\n            retry\n        }\n        .timeout(1.seconds)                       // one limit for all calls\n        .catch { e -> if (!isTransient(e)) throw e; emitAll(backup.order(kind)) }   // the loaf at 1,030 ms"},
  "note": "The two chains have the same operators in the same order, and the calls came at the same points. The types of the errors are different.\n\nReactor's `timeout` sends a `TimeoutException`, an ordinary error. Flow throws a `TimeoutCancellationException`. So name it in the predicate, and translate it in a background job.\n\nAfter the last retry, Reactor gives a `RetryExhaustedException` with the real error as its cause. `retryWhen` lets the original exception out.\n\nReactor has the backoff, its jitter and the exhausted error in the library. In Flow, the policy is a lambda of five lines.\n\nThe cancel of the caller needs no code in the two. In the lab test, a cancelled caller gave 1 call to the bakery and no call to the backup."
 },
 "worked": {
  "title": "Order the bread, one decision at a time",
  "steps": [
   {"say": "Give each call a limit of 300 ms, and retry the failures that can go away. The `timeout` is above the retry, so each call gets its own limit. Name the timeout in `isTransient`, because it is not an `IOException`.",
    "code": "fun isTransient(e: Throwable) = e is IOException || e is TimeoutCancellationException\n\n@OptIn(FlowPreview::class)\nval tries = bakery.order(kind)\n    .timeout(300.milliseconds)      // 1. a limit for each call\n    .retryWithBackoff()             // 2. 100, 200, 400 ms, and then the original exception", "lang": "kotlin",
    "alt_code": "// Java equivalent with Reactor\nMono<Loaf> tries = Mono.defer(() -> bakery.order(kind))\n        .timeout(Duration.ofMillis(300))                                                  // 1.\n        .retryWhen(Retry.backoff(3, Duration.ofMillis(100)).filter(this::isTransient));   // 2.", "alt_lang": "java"},
   {"say": "Phone the backup only for a failure that can go away. Moon bread is an order that nobody can bake, and the backup has the same answer. `FlakyBakery` gave the slow bakery 4 calls and printed the loaf of the backup at 1,930 ms. For moon bread, the caller saw the exception at 20 ms.",
    "code": "val loaf = tries\n    .catch { e ->\n        if (!isTransient(e)) throw e            // 3. the caller must see this one\n        emitAll(backup.order(kind))             // 4. the second bakery\n    }", "lang": "kotlin",
    "alt_code": "// Java equivalent with Reactor\nMono<Loaf> loaf = tries\n        .onErrorResume(e -> Exceptions.isRetryExhausted(e) || isTransient(e),   // 3.\n                       e -> backup.order(kind));                                // 4.", "alt_lang": "java"},
   {"say": "Dinner has a time limit also. Put a second `timeout` below the retry. The slow bakery now gets calls at 0, 400 and 900 ms. At 1,000 ms the limit ends the calls, and the loaf of the backup comes at 1,030 ms.",
    "code": "@OptIn(FlowPreview::class)\nval loaf = bakery.order(kind)\n    .timeout(300.milliseconds)\n    .retryWithBackoff()\n    .timeout(1.seconds)                         // 5. all calls and all waits\n    .catch { e -> if (!isTransient(e)) throw e; emitAll(backup.order(kind)) }", "lang": "kotlin",
    "alt_code": "// Java equivalent with Reactor: the loaf came after 1,037 to 1,044 ms\nMono<Loaf> loaf = tries\n        .timeout(Duration.ofSeconds(1))         // 5. all calls and all waits\n        .onErrorResume(e -> Exceptions.isRetryExhausted(e) || isTransient(e), e -> backup.order(kind));", "alt_lang": "java"},
   {"say": "A background job keeps the bread board up to date. If the two bakeries do not answer, its timeout ends the job and the handler hears nothing. Translate it at the end of the chain. `SilentTimeout` then printed `handler heard: BakeryTimeout`.",
    "code": "class BakeryTimeout(cause: Throwable) : Exception(\"the bakery timed out\", cause)\n\nbreadUpdates\n    .onEach { board.show(it) }\n    .catch { e -> if (e is TimeoutCancellationException) throw BakeryTimeout(e) else throw e }   // 6.\n    .launchIn(refresherScope)", "lang": "kotlin",
    "alt_code": "// Java equivalent with Reactor: no translation, the error consumer hears the TimeoutException\nbreadUpdates\n        .doOnNext(board::show)\n        .subscribe(loaf -> { }, e -> alarms.bakeryFailed(e));   // 6.", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "A bakery that fails: limits, a backoff, a backup, and a delivery note read two times",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/Retries.kt", f"{lab}/main/{P}/Bread.kt", f"{lab}/main/{P}/Model.kt"],
  "run": "./gradlew :flows:test --tests 'workbench.flows.l06.*'",
  "steps": [
   "Run the tests: all 12 fail. The times in `ErrorsTest` are virtual, and the name of each test gives its rule.",
   "In `Retries.kt`, write `isTransient`, and then `retryWithBackoff` with `retryWhen`. The wait before retry k is `first * 2^k`, with `max` as its limit. Run the tests: on the test Mac, 6 failed.",
   "In `Bread.kt`, write `freshLoaf`: a `timeout` of 300 ms, the retry, and then a `catch` with the backup. Write the end time of each bakery test before you run them. On the test Mac, 1 test failed after this step.",
   "Read the test with the cancelled caller. Say why `freshLoaf` passes it with no code for it.",
   "Correct `eachLineOnce`: no line comes two times, and a second collection gives all lines again."
  ],
  "hints": [
   "The lambda of `retryWhen` gets `(cause, attempt)`, and `attempt` starts at 0. Return `false` to let the original exception out. Call `delay` before you return `true`.",
   "`Duration` times `Double` works: `first * (1L shl attempt.toInt()).toDouble()`, and then `minOf(..., max)`. For `timeout`, add `@OptIn(FlowPreview::class)`.",
   "For `eachLineOnce`, make the set of ids inside a `flow { }` builder, so that each collection gets a new set."
  ],
  "done_when": "All 12 tests in `ErrorsTest` pass."
 },
 "drill": {
  "title": "Write catch from memory",
  "minutes": 5,
  "prompt": "Close this page and the lab. Write `fun <T> Flow<T>.myCatch(action: suspend FlowCollector<T>.(Throwable) -> Unit): Flow<T>` with `flow { }`. It throws again what the collector threw, and the cancel of its own job. Each other exception goes to `action`. Then answer: which of these goes to `action`? An upstream `withTimeout` that ends a call, a collector that throws, `job.cancel()`.",
  "answer": {"lang": "kotlin", "src": "fun <T> Flow<T>.myCatch(action: suspend FlowCollector<T>.(Throwable) -> Unit): Flow<T> = flow {\n    var fromDownstream: Throwable? = null\n    try {\n        collect { value ->\n            try { emit(value) }\n            catch (e: Throwable) { fromDownstream = e; throw e }   // 1. keep what the collector threw\n        }\n    } catch (e: Throwable) {\n        if (e === fromDownstream) throw e                         // 2. from the collector\n        if (e is CancellationException && !currentCoroutineContext().isActive) throw e   // 3. our job is cancelled\n        action(e)                                                 // 4. from the upstream\n    }\n}\n// Only the upstream withTimeout goes to action. It is a CancellationException, but our job is active.",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "static <T> void myCatch(Consumer<Consumer<T>> upstream, Consumer<T> downstream, Function<Throwable, T> action) {\n    RuntimeException[] fromDownstream = {null};\n    try {\n        upstream.accept(v -> {\n            try { downstream.accept(v); }\n            catch (RuntimeException e) { fromDownstream[0] = e; throw e; }   // 1. keep what the consumer threw\n        });\n    } catch (RuntimeException e) {\n        if (e == fromDownstream[0]) throw e;                                 // 2. from the consumer\n        if (Thread.currentThread().isInterrupted()) throw e;                 // 3. our task is cancelled\n        downstream.accept(action.apply(e));                                  // 4. from the upstream\n    }\n}"}}
 },
 "recap": [
  "`catch` gets each exception from above it, also a timeout, but not an exception from the collector and not the cancel of its own job.",
  "`retry(n)` collects the flow up to n + 1 times, each time from the top. So the code after it must be safe for a second copy of a value.",
  "The cause in `onCompletion` is `null` after a good end and an `AbortFlowException` above `take` or `first()`, so count a `CancellationException` as stopped.",
  "A `timeout` above the retry limits each call, and one below it limits all calls. It moved the call to the backup from 1,900 ms to 1,000 ms.",
  "A timeout that leaves `launchIn` ends the job with no call of the handler, so translate it in a `catch`."
 ],
 "quiz": [
  {"q": "Which failure goes to the `catch` action?\n\n```kotlin solo\nloaves.map { slice(it) }\n    .catch { emit(crackers) }\n    .collect { diner.eat(it) }\n```",
   "options": ["`diner.eat` throws `IllegalStateException`", "`slice` throws `IllegalArgumentException`", "The scope of the caller is cancelled", "All three"],
   "answer": 1,
   "why": "`slice` runs above `catch`, so its exception is a failure of the upstream. `diner.eat` runs in the collector, below `catch`. The cancel of the scope is the cancel of the collecting job, and `catch` lets it pass. `CatchNet` printed the two last cases with `net caught nothing`."},
  {"q": "A note fails after its second line in each collection. The pantry collects it through `retry(3)`. How many times does the pantry get line 1?",
   "options": ["1 time: the retry continues after line 2", "3 times", "4 times", "The number is different in each run"],
   "answer": 2,
   "why": "`retry(3)` is 3 retries after the first collection, so 4 collections. Each one starts at line 1. In `RetryReplay`, `retry(2)` gave 3 collections, and the list had flour three times."},
  {"q": "The counter `onCompletion { cause -> if (cause == null) ok() else failed() }` is above `.first()`. Each good order counts as failed. Why?",
   "options": ["`first()` stops the upstream with an `AbortFlowException`", "`first()` throws `NoSuchElementException` and then tries again", "`onCompletion` runs before the first value", "`cause` is never `null` in `onCompletion`"],
   "answer": 0,
   "why": "`CompletionCauses` printed `AbortFlowException: Flow was aborted, no more elements needed` above `first()`, and a tally of `ok=0 failed=5`. The exception is a `CancellationException`. With a branch for that type, the tally printed `stopped=5 failed=0`. After a good end with no `first()`, the cause is `null`."},
  {"q": "Each call to the bakery gets 300 ms, with a retry and a backoff. The caller wants an answer or an error after 1 second at most. Which order is correct?",
   "options": ["`.retryWithBackoff().timeout(300.milliseconds).timeout(1.seconds)`", "`.timeout(1.seconds).retryWithBackoff().timeout(300.milliseconds)`", "`.timeout(1.seconds).timeout(300.milliseconds).retryWithBackoff()`", "`.timeout(300.milliseconds).retryWithBackoff().timeout(1.seconds)`"],
   "answer": 3,
   "why": "A `timeout` above the retry limits one call, and the retry gets it. A `timeout` below the retry limits all calls and waits. Case E of `FlakyBakery` has this order: three calls, and the limit came at 1,000 ms. In the first two answers, the limit of 300 ms is for all calls together."},
  {"q": "The lesson on errors in Reactor measured a `TimeoutException` from `timeout`. In a Flow with `launchIn(scope)`, a `timeout(50.milliseconds)` ends the wait, and no `catch` is in the chain. What occurs?",
   "options": ["The handler of the scope gets a `TimeoutException`", "The job ends as cancelled, and the handler gets no call", "The scope is cancelled, with all its jobs", "The flow starts again one time"],
   "answer": 1,
   "why": "`SilentTimeout` printed `handler heard: nothing` and `scope active=true`. Flow's `timeout` throws a `TimeoutCancellationException`. A coroutine that ends with a `CancellationException` is cancelled, and not failed. An `IOException` in the same place reached the handler and cancelled the scope.",
   "from": "rx-05"}
 ],
 "flashcards": [
  {"front": "Does `catch` get a `CancellationException`?", "back": "Yes, if the upstream threw it while the job is active. A timeout is an example. The cancel of its own job passes."},
  {"front": "How does `catch` know that the collector threw an exception?", "back": "It puts its own `try` around `emit`, and keeps what comes out. It throws that exception again."},
  {"front": "`retry(3)`: how many collections, and where does each one start?", "back": "4 at most. Each one starts at the top, so values that went out go out again."},
  {"front": "What is `attempt` in `retryWhen { cause, attempt -> }` after the first failure?", "back": "0."},
  {"front": "What is the cause in `onCompletion` above `first()`, after a good order?", "back": "`AbortFlowException: Flow was aborted, no more elements needed`. It is a `CancellationException`."},
  {"front": "What does `timeout(100.milliseconds)` measure?", "back": "The wait for each next value of the upstream, also for the first one. It does not measure the work of the collector."},
  {"front": "A `timeout` leaves a `launchIn` job. What does the exception handler get?", "back": "Nothing. The job is cancelled and the scope stays active. Translate the timeout in a `catch`."}
 ],
 "terms": [
  {"term": "Upstream and downstream", "plain": "Upstream is all the code above an operator in the chain. Downstream is all the code below it, with the collector."},
  {"term": "Exception transparency", "plain": "The rule that an exception of the collector goes to the caller. After `emit` throws, the flow must not emit again."},
  {"term": "retryWhen", "plain": "An operator that asks a lambda after each failure of the upstream, and collects the upstream again after a yes."},
  {"term": "Backoff", "plain": "A wait before each retry that becomes longer: 100, 200 and 400 ms in this lesson."},
  {"term": "Idempotent", "plain": "Safe for a second copy: the result is the same for one copy or two copies of a value."},
  {"term": "TimeoutCancellationException", "plain": "The exception of `timeout()` and `withTimeout`. It is a `CancellationException`, so an exception handler does not get it."},
  {"term": "AbortFlowException", "plain": "The exception with which `take` and `first()` stop the upstream when they have enough values."}
 ],
 "explain_back": {
  "prompt": "A friend asks why `catch { emit(crackers) }` gives crackers after a timeout of the bakery, but nothing after the caller is cancelled. Explain it with the kitchen, the pass and the desk. Then say what you add when the flow runs in a background `launchIn` job.",
  "answer": "`catch` is the pass with a plate of crackers. It asks who threw, and not which type it is. The timeout comes from the kitchen, above the pass, while the order is active. So the pass gets it and sends crackers, also because a timeout is only one more failure of the kitchen. When the diner goes home, the desk cancels the order: the job of the collector is cancelled. `catch` checks that its own job is not active, throws the cancel again, and sends no crackers. A dropped plate also passes, because `catch` keeps what comes out of `emit`. In a background job, a timeout of the last bakery leaves `launchIn` as a cancellation. The job ends, the handler hears nothing, and the board shows old bread. So I add a `catch` that throws a `BakeryTimeout` of my own. The handler then gets it."
 },
 "deeper": {
  "minutes": 6,
  "body": "The facts of this box are from the source of kotlinx.coroutines 1.11.0, in [`operators/Errors.kt`](" + SRC + "operators/Errors.kt) and [`operators/Delay.kt`](" + SRC + "operators/Delay.kt). They have no run in this lesson.\n\n`catch` and `retryWhen` use the same function, `catchImpl`. It keeps the exception of the collector in a variable with the name `fromDownstream`, as `myCatch` does. It compares with more care than `myCatch`, because a debug tool can copy an exception.\n\nThe upstream and the collector can fail together: the collector throws, and then a `finally` in the upstream throws a second exception. `catchImpl` then throws the exception of the upstream, and adds the one of the collector as suppressed. The action does not run.\n\n`retry` has the default `Long.MAX_VALUE`. The documentation says that this is a retry with no end. Give each `retry` a number.\n\nDo not build a retry in `catch` with `emitAll(sameFlow)`. The documentation of `catch` names `retryWhen` for that, because each retry in `catch` adds a level to the stack of suspended calls.\n\n`timeout` collects the upstream in a second coroutine, with a channel that has no places. Its loop waits for a value or for the timer. The documentation says that a delay in the downstream does not cause a timeout, which agrees with the run in part 4."
 },
 "sources": [
  {"title": "catch (kotlinx.coroutines API)", "url": DOC + "catch.html"},
  {"title": "timeout (kotlinx.coroutines API)", "url": DOC + "timeout.html"},
  {"title": "operators/Errors.kt at the tag 1.11.0: catch, retry, retryWhen and catchImpl (kotlinx.coroutines source)", "url": SRC + "operators/Errors.kt"},
  {"title": "operators/Delay.kt at the tag 1.11.0: timeout (kotlinx.coroutines source)", "url": SRC + "operators/Delay.kt"},
  {"title": "Retry.java in reactor-core 3.8: the default jitter of 0.5 in Retry.backoff", "url": "https://github.com/reactor/reactor-core/blob/3.8.x/reactor-core/src/main/java/reactor/util/retry/Retry.java"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/flow06_stage.py)
from flow06_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/flow-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
