"""Lesson co-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/co09.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0). The runs are listed in
brief/retrofit/co-09.md. The isometric scene of part 1 is in brief/gen/iso/co-09.js.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, sequence, figure, iso, tw

lab = "labs/coroutines/src"
P = "kotlin/workbench/coroutines/l09"
J = "java/workbench/coroutines/l09"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :coroutines:demo -Pmain=workbench.coroutines.l09.{cls}"
def demo(name):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
            "file": f"{lab}/demo/{P}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                    "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}}
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

# A helper that the kit (fig2.py) does not have.
def pbars(rows, top, label, accent, ref=None):
    """Phone bars. With a mark, the kit draws one line through the names of the rows when the mark is near
    the left edge, so this helper draws a short mark next to each bar only. From brief/gen/co04.py."""
    valw = max(tw(r[2], "lbl num") for r in rows)
    span = 340 - 20 - valw - 12
    top_y = 26 if ref else 6
    s = Svg(340, top_y + len(rows) * 46 + 4, label)
    if ref:
        xr = 10 + span * ref[0] / top
        s.text(min(max(tw(ref[1], "cap sm") / 2 + 4, xr), 340 - tw(ref[1], "cap sm") / 2 - 4), 13, ref[1], "cap sm mute")
    for i, (name, val, txt, hue) in enumerate(rows):
        y = top_y + i * 46
        s.text(10, y + 15, name, "lbl", "start")
        s.rect(10, y + 20, max(2, span * val / top), 18, "bar " + ("acc" if i == accent else hue), rx=3)
        if ref:
            s.line(xr, y + 19, xr, y + 42, "ln-r")
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

# ------------------------------------------------------------------ part 1
K_HATCH = """val hatch = Channel<String>(capacity = 2)
launch {
    for (dish in dinner) hatch.send(dish)   // pauses while the two places are full
    hatch.close()                           // the last plate: the loop of the receiver ends
}
for (dish in hatch) serve(dish)             // receives until the hatch is closed and empty"""
J_HATCH = """// Java equivalent: a BlockingQueue with two places, and a marker value in the place of close()
BlockingQueue<String> hatch = new ArrayBlockingQueue<>(2);
Thread.ofVirtual().start(() -> {
    for (String dish : dinner) putQuietly(hatch, dish);   // blocks while the queue is full
    putQuietly(hatch, LAST);
});
for (String dish = hatch.take(); !dish.equals(LAST); dish = hatch.take()) serve(dish);"""

S0 = """A `Channel` gives each element to exactly one receiver. Its capacity is the number of elements that can wait in it, and that number sets the pace of the sender.

One coroutine calls `send`, and a different coroutine calls `receive`. The two calls pause the coroutine, and they hold no thread. A `SharedFlow` is different: it gives each value to each subscriber.

""" + pair(K_HATCH, J_HATCH) + """

`ChannelCapacities` measures the pace. A cook sends five plates with no wait between them, and a helper needs 100 ms for each plate. One run on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0) printed:

```text
RENDEZVOUS   send() returned at [3, 110, 219, 328, 434] ms received [1, 2, 3, 4, 5]
capacity 2   send() returned at [0, 0, 0, 110, 220] ms     received [1, 2, 3, 4, 5]
UNLIMITED    send() returned at [0, 0, 0, 0, 0] ms         received [1, 2, 3, 4, 5]
CONFLATED    send() returned at [1, 1, 1, 1, 1] ms         received [1, 5]
```

Each capacity gave a different result:

- `Channel.RENDEZVOUS` is the default, and it has no place. Each `send` waited for the helper: one plate each 100 ms.
- `Channel(2)` has two places. Three sends returned at once: plate 1 went to the helper, and plates 2 and 3 waited. Then the cook waited.
- `Channel.UNLIMITED` never made the cook wait. The plates wait in memory, and the channel sets no limit for them.
- `Channel.CONFLATED` has one place, and a new plate replaces the plate that waits. The helper got plates 1 and 5 only.

The lists were the same in three runs, and no time differed by more than 10 ms. Your times differ, and they change with the load of the computer.

This wait of the sender has a name: backpressure. A slow receiver slows the sender, so the work does not pile up between the two. A rendezvous channel gives backpressure with no buffer, and a small capacity takes a burst.

The library has one more capacity. `Channel.BUFFERED` uses the default size of the library, which is 64.

A channel is hot: a plate waits in it also when no receiver comes. For a stream with one consumer, a cold `Flow` is the simpler tool.

The Java twin uses a `BlockingQueue`. A queue blocks a thread where a channel pauses a coroutine, and the JDK has no conflated queue.

Next action: do the box below, and write the five times that you expect for a capacity of 2."""

ISO0 = iso("co-09", "hatch")   # the scene is in brief/gen/iso/co-09.js
FIG0 = figure("With two places in the hatch, three sends returned at once, and the cook waited with plates 4 and 5",
              "The cook, the hatch and the helper of `ChannelCapacities`, for a channel with a capacity of 2. The numbers give the order of the events.",
              ISO0["svg"], ISO0["phone"],
              "From the line `capacity 2` of `ChannelCapacities` on the test Mac: the sends returned at 0, 0, 0, 110 and 220 ms. The list was the same in three runs, with 4 ms of difference at most.",
              legend=ISO0["legend"])

# ------------------------------------------------------------------ part 2
K_CLOSE = """val hatch = produce {                    // starts a coroutine that sends into a new channel
    for (dish in dinner) send(dish)
}                                       // the block ends: produce closes the channel
for (dish in hatch) serve(dish)         // ends after the last dish"""
J_CLOSE = """// Java equivalent: a queue has no close(), so a marker value says "no more plates"
Thread.ofVirtual().start(() -> {
    for (String dish : dinner) putQuietly(hatch, dish);
    putQuietly(hatch, LAST);                                 // forget this line, and take() waits with no end
});
for (String dish = hatch.take(); !dish.equals(LAST); dish = hatch.take()) serve(dish);"""

S1 = """Call `close()` after the last `send`. A `for` loop over a channel ends only when the channel is closed and empty.

A receiver cannot see that the sender is done. An empty channel can mean "later" or "never", and only `close()` tells the difference.

`LastPlate` shows it. A cook sends three plates, one each 100 ms. The demo stops a helper that still waits after 1,000 ms. One run on the test Mac printed:

```text
no close()             served [1, 2, 3], the helper still waited after 1010 ms
close()                served [1, 2, 3], the loop ended after 325 ms
produce { }            served [1, 2, 3], the loop ended after 325 ms
close(), 3 plates wait served [1, 2, 3], the loop ended after 0 ms
send after close():      ClosedSendChannelException: Channel was closed
receive after close():   ClosedReceiveChannelException: Channel was closed
trySend after close():   isClosed = true
```

With no `close()`, the helper got all three plates and then waited. No exception showed the problem: only the limit of the demo ended the wait. With `close()`, the loop ended after the last plate: 321 to 325 ms in three runs.

`produce` is a builder that closes the channel for you:

""" + pair(K_CLOSE, J_CLOSE) + """

`produce` starts a coroutine that sends into a new channel. It closes the channel when its block ends, and it returns the receive side, a `ReceiveChannel`. The library marks `produce` with `@ExperimentalCoroutinesApi`. Without `@OptIn`, the compiler gives a warning.

The last four lines of the output show the rules of a closed channel:

- The plates that wait at `close()` are not lost. The receiver gets them, and then the loop ends.
- `send` throws `ClosedSendChannelException`.
- `receive` on an empty closed channel throws `ClosedReceiveChannelException`. A `for` loop does not throw: it ends.
- `trySend` does not throw. Its result has `isClosed = true`.

A Java `BlockingQueue` has no `close()`. The twin of the demo puts a marker value into the queue after the last plate. With no marker, its helper also waited until the limit of 1,000 ms.

Next action: run the box below, and find the line of the helper that still waited."""

rows1 = [("No close()", 1010, "waits at 1,010 ms", "sky"), ("close()", 325, "ended at 325 ms", "mint"), ("produce { }", 325, "ended at 325 ms", "mint")]
aria1 = ("Bars: the time when the loop of the helper ended. With no close, the helper still waited when the demo stopped it at 1,010 milliseconds. "
         "With close, the loop ended at 325 milliseconds. With produce, the loop ended at 325 milliseconds. The last plate came at 300 milliseconds.")
FIG1 = figure("With no close(), the helper still waited 700 ms after the last plate",
              "The time when the loop of the helper ended, in milliseconds. The dashed mark is the last plate: 300 ms.",
              bars(rows1, 1100, aria1, accent=0, ref=(300, "the last plate: 300 ms")),
              pbars(rows1, 1100, aria1, 0, (300, "the last plate: 300 ms")),
              "One run of `LastPlate` on the test Mac. Three runs: 1,009 to 1,017 ms, 321 to 325 ms, and 314 to 325 ms. The demo stops a helper that waits for 1,000 ms.")

# ------------------------------------------------------------------ part 3
K_FAN = """val hatch = produce { for (dish in dishes) send(dish) }
repeat(4) {                                      // four helpers on one channel
    launch { for (dish in hatch) cook(dish) }    // each dish goes to exactly one helper
}"""
J_FAN = """// Java equivalent: a pool of four threads takes the tasks from its queue
ExecutorService helpers = Executors.newFixedThreadPool(4);
for (String dish : dishes) helpers.submit(() -> cook(dish));   // each task goes to exactly one thread"""

S2 = """Put N coroutines on one channel, and at most N elements are in work at the same time. This is fan-out.

""" + pair(K_FAN, J_FAN) + """

Each dish still goes to exactly one helper. The documentation calls channels fair: the helpers get dishes in the order in which they asked.

`FanOutFanIn` has 20 dishes that take 50 to 150 ms each. One cook sends them through a rendezvous channel. The demo counts the dishes in work, and prints the largest number. One run with four helpers on the test Mac printed:

```text
4 helpers: {helper 0=5, helper 1=5, helper 2=5, helper 3=5}
20 dishes took 576 ms, at most 4 at the same time
```

In three runs, each helper got 4 to 6 dishes, and the peak was 4 each time. The argument of the demo sets the number of helpers:

| Run | Time in three runs | Peak |
|---|---|---|
| 1 helper | 2,212 to 2,344 ms | 1 |
| 4 helpers | 576 to 671 ms | 4 |
| 10 helpers | 292 to 344 ms | 10 |
| `async` for each dish | 164 to 191 ms | 20 |

Why not `dishes.map { async { cook(it) } }.awaitAll()` each time? The last row is the answer. It was the fastest run for 20 dishes, because all 20 started at once. Send 5,000 orders to a bakery with 8 phone lines in this way, and the bakery gets 5,000 calls at the same time.

A team of N is the limit. It needs no thread pool: a helper that waits at the channel holds no thread. The rendezvous channel also keeps the list short. The cook gives a dish only when a helper is free, so no dish waits in a queue.

The team has a cost. One slow dish holds one helper, and the dishes behind it wait for the other helpers.

The Java twin uses a pool of N threads, with the same peaks: 1, 4 and 10. With a virtual thread for each dish, its peak was 20.

Next action: run the box below with `-Pargs=2`, and write the time that you expect."""

NO2 = "The table of the part compares the same four runs with their times and their peaks, and the figure of the next part shows the team on a channel."

# ------------------------------------------------------------------ part 4
K_TEAM = """suspend fun cookAll(dishes: List<String>, helpers: Int, cook: suspend (String) -> String): Map<String, String> =
    coroutineScope {
        val hatch = produce { for (dish in dishes) send(dish) }        // 1. fan-out
        val done = Channel<Pair<String, String>>()                     // 2. fan-in
        val team = List(helpers) { launch { for (dish in hatch) done.send(dish to cook(dish)) } }
        launch { team.joinAll(); done.close() }                        // 3. the closer
        val result = mutableMapOf<String, String>()
        for ((dish, plate) in done) result[dish] = plate               // 4. ends when done is closed
        result
    }"""
J_TEAM = """// Java equivalent: a pool, and a CompletionService that gives the results in the order of their end
Map<String, String> cookAll(List<String> dishes, int helpers) throws Exception {
    try (ExecutorService pool = Executors.newFixedThreadPool(helpers)) {
        CompletionService<Map.Entry<String, String>> done = new ExecutorCompletionService<>(pool);
        for (String dish : dishes) done.submit(() -> Map.entry(dish, cook(dish)));
        Map<String, String> result = new HashMap<>();
        for (int i = 0; i < dishes.size(); i++) {      // no close(): the caller counts the results
            var e = done.take().get();
            result.put(e.getKey(), e.getValue());
        }
        return result;
    }
}"""

S3 = """Close the channel of the results after the last helper ends, from a coroutine of its own. Then the loop of the caller can end.

Fan-in is the opposite of fan-out: many senders, one channel, one receiver. The lab function `cookAll` has the two:

""" + pair(K_TEAM, J_TEAM) + """

The closer is line 3. Who else can close `done`? No helper can, because the other helpers still send. The caller cannot, because its loop waits for the close.

`TeamTable` runs three helpers and six dishes of 100 ms with four closers. One run on the test Mac printed:

```text
joinAll  6 plates at the table, 0 helpers cancelled, the loop ended after 240 ms
early    0 plates at the table, 2 helpers cancelled, ClosedSendChannelException after 121 ms: Channel was closed
never    6 plates at the table, 0 helpers cancelled, the loop still waited after 1001 ms
fails    0 plates at the table, 2 helpers cancelled, IOException after 110 ms: the oven broke
```

The four lines were the same in three runs, with 10 ms of difference at most:

1. `joinAll` is the closer of `cookAll`. The loop ended after two rounds of three dishes.
2. `early` closes the channel directly after the start of the team. The first `send` of a helper threw `ClosedSendChannelException`.
3. `never` has no closer. All six plates came, and the loop still waited when the demo stopped it.
4. `fails` has the correct closer, and dish 2 throws an `IOException`.

Line 4 shows why the code is in one `coroutineScope`. The failure cancelled the two other helpers, and the caller got the exception after 110 ms. No coroutine stayed at a channel.

The Java twin has a different result. Its `get()` threw after 104 to 110 ms. But the pool did not stop the other tasks: it closed after 211 to 217 ms, with five dishes cooked.

Next action: run the box below, and say which closer each line of the output has."""

def teamfig(wide):
    label = ("A flow from left to right. produce sends six dishes into the hatch channel. Three helpers receive from the hatch, and each "
             "one sends its plates into the table channel. The caller reads the table channel in a for loop. A closer coroutine waits for "
             "the three helpers with joinAll, and then closes the table channel.")
    if wide:
        s = Svg(700, 206, label)
        s.card(10, 54, 112, 44, "produce { }", "sky", sub="6 dishes")
        s.card(160, 54, 96, 44, "hatch", "lilac", sub="channel")
        for i in range(3):
            s.card(294, 8 + i * 48, 112, 38, f"helper {i + 1}", "mint")
        s.card(444, 54, 96, 44, "table", "lilac", sub="channel")
        s.card(578, 54, 112, 44, "caller", "sky", sub="for loop")
        s.line(122, 76, 154, 76, "ln", head=True)
        for y in (27, 75, 123):
            s.line(256, 76, 288, y, "ln", head=True)
        for y1, y2 in ((27, 68), (75, 76), (123, 84)):
            s.line(406, y1, 438, y2, "ln", head=True)
        s.line(540, 76, 572, 76, "ln", head=True)
        s.card(166, 164, 380, 36, "closer: team.joinAll(), then table.close()", "acc")
        s.line(350, 142, 350, 164, "ln-b")
        s.line(492, 164, 492, 104, "ln", head=True)
        return s.svg()
    s = Svg(340, 280, label)
    for i, (name, sub, hue) in enumerate((("produce { }", "6 dishes", "sky"), ("hatch", "channel", "lilac"), ("3 helpers", "one dish each", "mint"),
                                          ("table", "channel", "lilac"), ("caller", "for loop", "sky"))):
        s.card(10, 6 + i * 56, 132, 42, name, hue, sub=sub)
        if i:
            s.line(76, i * 56 - 8, 76, i * 56, "ln", head=True)
    s.card(170, 118, 160, 42, "closer", "acc", sub="joinAll, then close")
    s.line(142, 139, 170, 139, "ln-b")
    s.line(210, 160, 150, 190, "ln", head=True)
    return s.svg()

FIG3 = figure("The closer waits for the three helpers, and only then closes the table channel",
              "The coroutines and the two channels of `TeamTable`. A dotted line is the wait of `joinAll()`, and the arrow from the closer is `close()`.",
              teamfig(True), teamfig(False),
              "With this closer, `TeamTable` printed 6 plates and the end of the loop after 232 to 240 ms, in three runs on the test Mac. With an early close, a helper got `ClosedSendChannelException`.")

# ------------------------------------------------------------------ part 5
K_SELECT = """val answer = coroutineScope {
    val corner = async { cornerBakery.ask() }      // answers after 300 ms
    val market = async { marketBakery.ask() }      // answers after 120 ms
    val first = select {
        corner.onAwait { it }
        market.onAwait { it }
        onTimeout(500) { "we bake our own bread" }
    }
    corner.cancel(); market.cancel()               // end the calls that lost
    first
}"""
J_SELECT = """// Java equivalent: anyOf completes with the first future, and completeOnTimeout adds the fallback
Object first = CompletableFuture.anyOf(corner, market)
    .completeOnTimeout("we bake our own bread", 500, TimeUnit.MILLISECONDS)
    .join();
corner.cancel(true); market.cancel(true);          // only marks the futures: the calls run on"""

S4 = """`select` waits for more than one thing, and runs the clause of the thing that is ready first. The other clauses do not run.

A cook phones two bakeries for bread. The corner bakery answers after 300 ms, and the market bakery after 120 ms. With no answer in 500 ms, the cook bakes:

""" + pair(K_SELECT, J_SELECT) + """

A clause is one thing that `select` waits for. The clauses of the library are `deferred.onAwait`, `channel.onReceive`, `channel.onSend(value)` and `onTimeout(ms)`. The library marks `onTimeout` with `@ExperimentalCoroutinesApi`.

`SelectFirst` runs the race two times. The first round includes the start work of the library, so read the second. One run on the test Mac printed:

```text
  the call to the corner bakery ended with a cancel after 139 ms
round 1, after 142 ms: market bakery: plenty of sourdough
  the call to the corner bakery ended with a cancel after 123 ms
round 2, after 123 ms: market bakery: plenty of sourdough
two ready clauses, 1000 rounds: select took the first clause 1000 times, selectUnbiased 499 times
```

The answer of the market bakery came after 123 to 130 ms in round 2 of three runs. With `-Pargs=100`, the limit is 100 ms, and the timer won: `nobody answered within 100 ms: we bake our own bread`.

Two rules matter:

1. `select` prefers the first clause. When two clauses are ready at the same time, the first clause in the code wins: 1,000 of 1,000 rounds. `selectUnbiased` picks at random, and it took the first clause 485 to 505 times in six runs.
2. The cancel of the calls that lost is your work. The cancel ended the call to the corner bakery at its `delay`, at 123 ms.

The Java twin shows the difference of rule 2. `cancel(true)` only marked the future: `isCancelled()` was `true`, and the call ran to its end, after 301 to 306 ms.

The lab function `firstOffer` is this code for a list of shops: `select { calls.forEach { c -> c.onAwait { it } } }`.

To join streams, use the Flow operators `merge` and `combine`. Keep `select` for one question: which of these is first?

Next action: run the box below, and write the answer that you expect for a limit of 100 ms."""

LABEL4 = ("Three parties: the corner bakery, the cook with select, and the market bakery. The cook asks the corner bakery, which needs 300 milliseconds, "
          "and the market bakery, which needs 120 milliseconds. The market bakery answers first, at 123 milliseconds, and select returns that answer. "
          "Then the code cancels the call to the corner bakery.")
PARTIES4 = [(("Corner bakery", "Corner"), "mint"), (("Cook with select", "Cook"), "sky"), (("Market bakery", "Market"), "mint")]
ROWS4 = [("call", 1, 0, ("ask: it needs 300 ms", "ask: 300 ms")),
         ("call", 1, 2, ("ask: it needs 120 ms", "ask: 120 ms")),
         ("reply*", 2, 1, ("answers first: 123 ms", "first: 123 ms")),
         ("note", 1, ("select returns the answer", "select returns"), "sky"),
         ("call", 1, 0, "cancel")]
FIG4 = figure("The market bakery answered first, so select took its answer, and the code cancelled the call to the corner bakery",
              "Round 2 of `SelectFirst`, from the top to the bottom. The cook asks the two bakeries at the same time.",
              sequence(LABEL4, PARTIES4, ROWS4), sequence(LABEL4, PARTIES4, ROWS4, wide=False),
              "One run on the test Mac. Three runs: 123 to 130 ms. `onTimeout(500)` did not run. In the Java twin, the cancelled call to the corner bakery ran to its end, at 301 to 306 ms.")

# ------------------------------------------------------------------ part 6
K_PROBE = """fun OvenProbe.readings(): Flow<Reading> = callbackFlow {
    val registration = register { reading -> trySend(reading) }   // runs on the thread of the probe
    awaitClose { registration.unregister() }                      // runs when the collector stops
}"""
J_PROBE = """// Java equivalent: Flux.create gives the listener a sink, and onDispose runs the cleanup
Flux<Reading> readings(OvenProbe probe) {
    return Flux.create(sink -> {
        Registration registration = probe.register(sink::next);
        sink.onDispose(registration::unregister);
    });
}"""

S5 = """Use `callbackFlow` to make a `Flow` from a listener API. End its block with `awaitClose`, and remove the listener there.

A `flow { }` block calls `emit` from its own coroutine only. A listener API is different. You give it a function, the callback, and its own thread calls that function for each new value. An old oven probe has such an API:

""" + pair(K_PROBE, J_PROBE) + """

`callbackFlow` has a channel inside. The callback puts each reading into the channel with `trySend`, and the collector receives from the channel. `trySend` never blocks the thread of the probe. It fails when the buffer of the channel is full, and the default buffer has 64 places.

`ProbeBridge` has a probe that calls its listeners each 50 ms, from a thread with the name `probe`. One run on the test Mac printed:

```text
with awaitClose, collected on the thread main:
  54 C from the thread probe
  58 C from the thread probe
  62 C from the thread probe
  listeners left: 0
with no awaitClose:
  IllegalStateException: 'awaitClose { yourCallbackOrListener.cancel() }' should be used in the end of callbackFlow block.
Otherwise, a callback/listener may leak in case of external cancellation.
See callbackFlow API documentation for the details.
  listeners left: 1
```

The output was the same in three runs. The callback ran on the thread `probe`, and the collector ran on `main`: the channel moved the readings between the two.

`awaitClose` pauses the block until the collector stops. Here `take(3)` stopped the collector, and the block of `awaitClose` removed the listener.

With no `awaitClose`, the block ends directly after `register`. `callbackFlow` then throws `IllegalStateException`, and the listener stays in the probe. This is the bug in the start code of the lab.

The Java twin uses `Flux.create` of Reactor, with `sink.onDispose` for the cleanup. Reactor does not check for it. With no `onDispose`, the three readings came, one listener stayed, and no exception showed it.

Two related tools: for a callback that runs one time, use `suspendCancellableCoroutine`. For your own coroutines, `channelFlow` is the same builder: each coroutine that you `launch` in it can `send`.

Next action: run the box below, and compare the two lines `listeners left`."""

def levels(s, x, y, cards, links):
    """Cards from the top to the bottom in a panel of 320 units. cards: (text, second line, hue).
    links, between two cards: "go" is an arrow, "stop" is a line that ends at a bar, None is no link."""
    for i, (t, sub, hue) in enumerate(cards):
        s.card(x + 25, y + i * 72, 270, 46, t, hue, sub=sub)
        if i and links[i - 1] == "go":
            s.line(x + 160, y + i * 72 - 23, x + 160, y + i * 72 - 5, "ln", True)
        elif i and links[i - 1] == "stop":
            s.line(x + 160, y + i * 72 - 23, x + 160, y + i * 72 - 12, "ln").line(x + 148, y + i * 72 - 12, x + 172, y + i * 72 - 12, "ln")


def probefig(wide):
    label = ("The block of callbackFlow with awaitClose and without it. With awaitClose: the block registers a listener, awaitClose pauses the block until take(3) stops the collector, the block unregisters the listener, "
             "and the probe has 0 listeners. With no awaitClose: the block registers a listener and ends at once with an IllegalStateException. The unregister never runs, and the probe still has 1 listener.")
    first = ("register { ... }", "the probe has 1 listener", "sky")
    a = [first, ("awaitClose", "waits: 3 readings come", "mint"), ("unregister()", "take(3) stopped the collector", "sky"), ("The probe", "0 listeners left", "stone")]
    b = [first, ("The block ends", "IllegalStateException", "stone"), ("unregister()", "never runs", "ghost"), ("The probe", "1 listener left", "acc")]
    return compare(label, 264, ("With awaitClose", lambda s, x, y: levels(s, x, y, a, ["go"] * 3)), ("With no awaitClose", lambda s, x, y: levels(s, x, y, b, ["go", "stop", None])), wide)

FIG5 = figure("With no awaitClose, callbackFlow threw IllegalStateException, and one listener stayed in the probe",
              "The steps of the block in two flows of `ProbeBridge`, with `take(3)`. The line stops where the block ends too early.",
              probefig(True), probefig(False),
              "From the output of `ProbeBridge` on the test Mac, the same in three runs. The Reactor twin with no `onDispose` printed three readings, and one listener stayed.")

# ------------------------------------------------------------------ part 7
K_BP = """ovenReadings().collect { draw(it) }              // plain: the probe waits for the screen
ovenReadings().buffer().collect { draw(it) }     // the probe runs ahead, and no reading is lost
ovenReadings().conflate().collect { draw(it) }   // the screen gets the newest reading
ovenReadings().collectLatest { draw(it) }        // a new reading cancels the old draw"""
J_BP = """// Java equivalent, with Reactor
readings().concatMap(this::draw, 0);                          // asks for one reading at a time
readings().onBackpressureBuffer().concatMap(this::draw, 0);   // keeps each reading
readings().onBackpressureLatest().concatMap(this::draw, 0);   // keeps the newest reading
readings().switchMap(this::draw);                             // a new reading cancels the old draw"""

S6 = """Choose the operator by the values that you can lose. `buffer` loses none, `conflate` drops old values, and `collectLatest` cancels old work.

Each of the three puts a channel between the flow and its collector. In `FlowBackpressure`, a probe gives three readings, one each 100 ms. The screen of the fridge needs 300 ms to draw one reading:

""" + pair(K_BP, J_BP) + """

One run on the test Mac printed:

```text
1 2 3  plain:         1255 ms
1 2 3  buffer():      1033 ms
1 3  conflate():    725 ms
start 1, start 2, start 3, done 3  collectLatest: 621 ms
```

The readings were the same in three runs, and the times differed by 20 ms at most. Each line has a reason:

- Plain: the probe waits for the screen. The time is (100 + 300) x 3 = 1,200 ms, and the run added 55 ms.
- `buffer()`: the probe runs ahead into the channel. The time is 100 + 3 x 300 = 1,000 ms.
- `conflate()`: the channel keeps only the newest reading. Reading 2 came while the screen drew reading 1, and reading 3 replaced it.
- `collectLatest`: a new reading cancels the block for the old reading. Only the block for reading 3 ended.

`conflate` drops a value only when the collector is busy. With a screen that needs 50 ms (`-Pargs=50`), it printed `1 2 3`.

When is each one correct? `conflate` fits a thermometer, and it never fits a list of orders. `collectLatest` fits work that only the newest value needs, such as the time that the roast still needs. It is wrong for work with an effect that you cannot undo, because a cancelled block is possibly half done.

The plain flow is the safe default. Reactor has the same three choices, and its twin printed the same readings. The times were 1,020 to 1,027 ms, 718 to 725 ms, and 616 to 625 ms.

Next action: run the box below with `-Pargs=50`, and write the four lines that you expect."""

rows6 = [("Plain flow", 1255, "1 2 3 in 1,255 ms", "sky"), ("buffer()", 1033, "1 2 3 in 1,033 ms", "mint"),
         ("conflate()", 725, "1 3 in 725 ms", "peach"), ("collectLatest", 621, "only 3 in 621 ms", "lilac")]
aria6 = ("Bars: the readings that the screen showed, and the time. A plain flow showed 1, 2 and 3 in 1,255 milliseconds. buffer showed 1, 2 and 3 "
         "in 1,033 milliseconds. conflate showed 1 and 3 in 725 milliseconds. collectLatest ended only the block for reading 3, in 621 milliseconds.")
FIG6 = figure("conflate() showed readings 1 and 3 in 725 ms, and dropped reading 2",
              "The readings that the screen showed, and the time for the three readings, in milliseconds. A reading comes each 100 ms, and the screen needs 300 ms.",
              bars(rows6, 1300, aria6, accent=2), pbars(rows6, 1300, aria6, 2),
              "One run of `FlowBackpressure` on the test Mac. Three runs: 1,244 to 1,255 ms, 1,033 to 1,037 ms, 713 to 733 ms, and 621 to 635 ms.")

# ------------------------------------------------------------------ worked example
W_K1 = """suspend fun oneLoop(cookies: Int): Int {
    var inBox = 0
    var boxes = 0
    for (ball in 1..cookies) {
        bake(ball)                                  // 20 ms, one cookie at a time
        if (++inBox == BOX) { boxes++; inBox = 0 }
    }
    return boxes
}"""
W_J1 = """// Java equivalent of the one loop
static int oneLoop(int cookies) throws InterruptedException {
    int inBox = 0, boxes = 0;
    for (int ball = 1; ball <= cookies; ball++) {
        bake(ball);                                 // 20 ms, one cookie at a time
        if (++inBox == BOX) { boxes++; inBox = 0; }
    }
    return boxes;
}"""
W_K2 = """suspend fun threeStations(cookies: Int): Int = coroutineScope {
    // 1. shape: one coroutine, and room for 24 balls
    val balls = produce(capacity = 24) {
        for (ball in 1..cookies) send(ball)
    }"""
W_J2 = """static int threeStations(int cookies) throws InterruptedException {
    // 1. shape: one thread, and room for 24 balls
    BlockingQueue<Integer> balls = new ArrayBlockingQueue<>(24);
    Thread.ofVirtual().start(() -> {
        for (int ball = 1; ball <= cookies; ball++) putQuietly(balls, ball);
        putQuietly(balls, LAST);
    });"""
W_K3 = """    // 2. bake: 12 coroutines, because the oven has 12 places
    val baked = Channel<Int>(capacity = 48)
    val bakers = List(12) { launch { for (ball in balls) baked.send(bake(ball)) } }
    launch { bakers.joinAll(); baked.close() }"""
W_J3 = """    // 2. bake: 12 threads, because the oven has 12 places
    BlockingQueue<Integer> baked = new ArrayBlockingQueue<>(48);
    List<Thread> bakers = new ArrayList<>();
    for (int i = 0; i < 12; i++) bakers.add(Thread.ofVirtual().start(() -> {
        for (int ball = takeQuietly(balls); ball != LAST; ball = takeQuietly(balls)) putQuietly(baked, bake(ball));
        putQuietly(balls, LAST);   // give the marker to the next baker
    }));
    Thread.ofVirtual().start(() -> { joinAll(bakers); putQuietly(baked, LAST); });"""
W_K4 = """    // 3. pack: one coroutine, boxes of 12
    var inBox = 0
    var boxes = 0
    for (cookie in baked) {
        if (++inBox == BOX) { boxes++; inBox = 0 }
    }
    boxes
}"""
W_J4 = """    // 3. pack: this thread, boxes of 12
    int inBox = 0, boxes = 0;
    for (int cookie = baked.take(); cookie != LAST; cookie = baked.take()) {
        if (++inBox == BOX) { boxes++; inBox = 0; }
    }
    return boxes;
}"""

# ------------------------------------------------------------------ the record
L = {
 "id": "co-09",
 "format": 2,
 "title": "Channels, select and pipelines",
 "minutes": 75,
 "goal": "By the end, you can choose the capacity of a channel, and close the channel at the correct time. You can build a team of coroutines on one channel, and take the first of some answers with `select`. You can make a flow from a listener API.",
 "before": [
  {"id": "co-01", "idea": "A coroutine that pauses frees its thread, and goes on later."},
  {"id": "co-03", "idea": "`coroutineScope` waits for its children, and the failure of one child cancels the others."},
  {"id": "co-08", "idea": "A `SharedFlow` gives each value to each subscriber."}
 ],
 "warmup": {
  "q": "A cook sends five plates with no wait into `Channel<Int>(2)`. A helper receives them, and needs 100 ms for each plate. How many of the five `send` calls return at once?",
  "options": ["Two: the capacity of the channel", "Three: one plate for the helper, and two that wait", "Five: `send` never waits on a channel with a buffer", "None: each `send` waits for the helper"],
  "answer": 1,
  "why": "On the test Mac, `ChannelCapacities` printed `[0, 0, 0, 110, 220]` ms for the five sends, the same list in three runs. Plate 1 went directly to the helper, who waited at the channel. Plates 2 and 3 took the two places. The cook then waited with plate 4 until the helper took a plate, 110 ms later."
 },
 "sections": [
  {"h": "A channel is the hatch between coroutines, and its shelf sets the pace", "body": S0, "figure": FIG0,
   "refs": [{"title": "Channels (Kotlin documentation)", "url": "https://kotlinlang.org/docs/channels.html", "kind": "read"}],
   "try": {"title": "Send five plates through four channels", "minutes": 4,
    "steps": ["Read `ChannelCapacities.kt`, and write the five times that you expect for each capacity.",
              "Run the command of the box from the `labs` folder.",
              "Compare the line `capacity 2` with your times.",
              "Run the Java twin. It has three queues, because the JDK has no conflated queue."],
    "code": demo("ChannelCapacities"),
    "expect": "Rendezvous: one `send` returns each 100 ms, at 3, 110, 219, 328 and 434 ms on the test Mac. Capacity 2: three sends return at 0 ms, and then one at 110 ms and one at 220 ms. Unlimited: all five at 0 ms. Conflated: all five at 0 or 1 ms, and the helper received `[1, 5]` only. Your times differ by some milliseconds.\n\nThe Java twin printed the same pattern for its three queues: `SynchronousQueue`, `ArrayBlockingQueue(2)` and `LinkedBlockingQueue`."}},
  {"h": "A receiver stops only when the channel is closed", "body": S1, "figure": FIG1,
   "refs": [{"title": "produce (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.channels/produce.html", "kind": "docs"}],
   "try": {"title": "Find the helper that waits", "minutes": 3,
    "steps": ["Read `LastPlate.kt`, and write which of the four helpers waits with no end.",
              "Run the command of the box, and compare.",
              "Run the Java twin, and find the marker value in its code."],
    "code": demo("LastPlate"),
    "expect": "The line `no close()` says that the helper still waited after 1,009 to 1,017 ms on the test Mac. The lines `close()` and `produce { }` end after 314 to 325 ms. The line with three plates that wait ends after 0 or 1 ms, with all three plates served. Then come `ClosedSendChannelException`, `ClosedReceiveChannelException`, and `isClosed = true`.\n\nThe Java twin: with no marker, the helper still waited after 1,001 to 1,007 ms. With a marker, the loop ended after 311 to 318 ms."}},
  {"h": "A team on one channel limits the work to the size of the team", "body": S2, "no_figure": NO2,
   "refs": [{"title": "Channels: fan-out and fan-in (Kotlin documentation)", "url": "https://kotlinlang.org/docs/channels.html#fan-out", "kind": "read"}],
   "try": {"title": "Give 20 dishes to a team", "minutes": 4,
    "steps": ["Read `FanOutFanIn.kt`, and write the time and the peak that you expect for 4 helpers.",
              "Run the command of the box.",
              "Run it with `-Pargs=1`, with `-Pargs=10` and with `-Pargs=async`. Write the peak of each run.",
              "Run the Java twin with the same four arguments."],
    "code": demo("FanOutFanIn"),
    "expect": "On the test Mac, four helpers took 576 to 671 ms, with a peak of 4. One helper took 2,212 to 2,344 ms, and ten helpers took 292 to 344 ms. With `async`, all 20 dishes started at once: 164 to 191 ms, and a peak of 20. Each dish takes a random time, so your times differ.\n\nThe Java twin took 589 to 636 ms with four threads, 2,024 to 2,150 ms with one, and 291 to 313 ms with ten. With a virtual thread for each dish, it took 198 to 225 ms. The peaks were 4, 1, 10 and 20."}},
  {"h": "Fan in to one table, and close it after the last helper", "body": S3, "figure": FIG3,
   "refs": [{"title": "coroutineScope (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines/coroutine-scope.html", "kind": "docs"}],
   "try": {"title": "Close the table at three different times", "minutes": 4,
    "steps": ["Read the `when` block of `TeamTable.kt`, and write the end that you expect for each closer.",
              "Run the command of the box, and compare the four lines.",
              "Run the Java twin, and compare its line `fails` with the Kotlin line."],
    "code": demo("TeamTable"),
    "expect": "On the test Mac: `joinAll` ended the loop after 232 to 240 ms with 6 plates. `early` gave `ClosedSendChannelException` after 116 to 121 ms, with 0 plates. `never` still waited after 1,001 to 1,011 ms, with 6 plates. `fails` gave `IOException` after 109 to 110 ms, with 2 helpers cancelled.\n\nThe Java twin: the loop ended after 228 to 252 ms. In its line `fails`, `get()` threw after 104 to 110 ms. The pool closed after 211 to 217 ms with 5 dishes cooked, and 0 or 2 plates were at the table."}},
  {"h": "Take the first answer with `select`", "body": S4, "figure": FIG4,
   "refs": [{"title": "Select expression (Kotlin documentation)", "url": "https://kotlinlang.org/docs/select-expression.html", "kind": "read"}],
   "try": {"title": "Phone two bakeries at the same time", "minutes": 4,
    "steps": ["Read `SelectFirst.kt`, and write the answer and the time that you expect for round 2.",
              "Run the command of the box.",
              "Run it with `-Pargs=100`, a limit of 100 ms. Write the answer that you expect before the run.",
              "Run the Java twin in the two modes, and find the time when the corner bakery call ends."],
    "code": demo("SelectFirst"),
    "expect": "With 500 ms, the answer is `market bakery: plenty of sourdough`. On the test Mac, it came after 141 to 148 ms in round 1, and after 123 to 130 ms in round 2. The call to the corner bakery ended with a cancel at the same time. With 100 ms, the timer won in each round, and the two calls ended with a cancel. The last line gave 1,000 for `select`, and 485 to 505 for `selectUnbiased`.\n\nThe Java twin gave the same answers. The call to the corner bakery ran to its end after 301 to 327 ms, also with `isCancelled() = true`. `anyOf` took the first of two complete futures 1,000 times of 1,000."}},
  {"h": "A flow from a listener: `callbackFlow`", "body": S5, "figure": FIG5,
   "refs": [{"title": "callbackFlow (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/callback-flow.html", "kind": "docs"}],
   "try": {"title": "Leave a listener in the probe", "minutes": 3,
    "steps": ["Read the two flow functions of `ProbeBridge.kt`, and write the result that you expect for each.",
              "Run the command of the box, and compare the two lines `listeners left`.",
              "Run the Java twin, and find the difference in its second block."],
    "code": demo("ProbeBridge"),
    "expect": "With `awaitClose`: the readings 54, 58 and 62 C from the thread `probe`, and `listeners left: 0`. With no `awaitClose`: `IllegalStateException`, with a message that names `awaitClose`, and `listeners left: 1`. The same in three runs on the test Mac.\n\nThe Java twin printed three readings in each block: 58, 62, 66 and then 70, 74, 78. With `onDispose`, no listener stayed. With no `onDispose`, one listener stayed, and Reactor threw no exception."}},
  {"h": "Three operators for a slow collector: buffer, conflate, collectLatest", "body": S6, "figure": FIG6,
   "refs": [{"title": "conflate (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/conflate.html", "kind": "docs"}],
   "try": {"title": "Time four flows with a slow screen", "minutes": 4,
    "steps": ["Read `FlowBackpressure.kt`, and write the readings and the time that you expect for each line.",
              "Run the command of the box.",
              "Run it with `-Pargs=50`, a screen that needs 50 ms. Write first if `conflate()` still drops a reading.",
              "Run the Java twin in the two modes."],
    "code": demo("FlowBackpressure"),
    "expect": "On the test Mac, the plain flow printed `1 2 3` in 1,244 to 1,255 ms, and `buffer()` printed `1 2 3` in 1,033 to 1,037 ms. `conflate()` printed `1 3` in 713 to 733 ms. `collectLatest` printed `start 1, start 2, start 3, done 3` in 621 to 635 ms. With 50 ms, each line showed all three readings. The plain flow took 495 to 504 ms, and the three others 376 to 392 ms.\n\nThe Java twin printed `1 2 3` in 1,310 to 1,330 ms with `concatMap`, and in 1,020 to 1,027 ms with `onBackpressureBuffer`. It printed `1 3` in 718 to 725 ms with `onBackpressureLatest`, and `3` in 616 to 625 ms with `switchMap`."}}
 ],
 "analogy": "An old house has a hatch between the kitchen and the dining room: a small window in the wall, with a shelf. The cook puts a plate on the shelf, and a helper on the other side carries it to the table. The shelf has two places. When it is full, the cook waits. When it is empty, the helper waits. Each plate goes to one helper, and one person eats it.\n\nThe picture breaks at the last plate. A real helper sees that the cook goes home. A coroutine at an empty channel sees nothing, and it waits until some code calls `close()`.",
 "in_your_world": "You meet a team on one channel when a job calls a service with a limit, such as 8 calls to a payment partner. You meet `callbackFlow` at each library with a listener: a message client, a sensor, a file watcher. You meet `conflate` in each screen that shows a live value. In a review, look for the line that closes each channel, and for a capacity of `UNLIMITED`: the elements wait in memory with no limit.",
 "mistake": "The usual mistake is a channel that no code closes. The loop `for (x in channel)` gets all the elements and then waits. The request never returns, and no exception and no log line shows the cause. In `LastPlate`, the helper still waited when the demo stopped it after 1,000 ms. Use `produce`, which closes its channel when its block ends. For a channel with more than one sender, close it from one coroutine, after `joinAll()` of the senders.",
 "compare": {
  "title": "A team with a limit: a thread pool, and coroutines on a channel",
  "java": {"title": "BreadRun.java", "src": "List<String> orderAll(List<String> loaves) throws Exception {\n    try (ExecutorService pool = Executors.newFixedThreadPool(8)) {          // 1. 8 threads: 8 calls at most\n        CompletionService<String> done = new ExecutorCompletionService<>(pool);\n        for (String loaf : loaves) done.submit(() -> bakery.order(loaf));     // 2. each task goes into the queue of the pool\n        List<String> tickets = new ArrayList<>();\n        for (int i = 0; i < loaves.size(); i++) tickets.add(done.take().get());   // 3. fan-in, in the order of the end\n        return tickets;\n    }   // get() throws the failure of one task; close() waits for the other tasks\n}"},
  "kotlin": {"title": "BreadRun.kt", "src": "suspend fun orderAll(loaves: List<String>): List<String> = coroutineScope {\n    val hatch = produce { for (loaf in loaves) send(loaf) }             // 2. one order at a time, to a free helper\n    val tickets = Channel<String>()\n    val team = List(8) { launch { for (loaf in hatch) tickets.send(bakery.order(loaf)) } }   // 1. 8 helpers\n    launch { team.joinAll(); tickets.close() }\n    val result = mutableListOf<String>()\n    for (t in tickets) result += t                                      // 3. fan-in, in the order of the end\n    result\n}   // one failure cancels the producer and each helper, and the caller gets the exception"},
  "note": "The two versions keep the bakery at 8 calls at the same time. They collect the tickets in the order in which the calls end. `FanOutFanIn` and its twin measured the same peaks for a team and for a pool.\n\nThe Java version uses 8 threads, which block while the bakery answers. It puts each task into the queue of the pool at the start. The Kotlin version uses 8 coroutines, which pause. Its rendezvous channel gives an order only to a free helper.\n\nThe larger difference is a failure. In `TeamTable`, the `IOException` of one dish cancelled the two other helpers, and the caller got it after 110 ms. In the Java twin, `get()` threw at the same time, but the pool cooked five dishes and closed after 211 to 217 ms."
 },
 "worked": {
  "title": "A bake sale with three stations",
  "steps": [
   {"say": "A house bakes cookies for a school sale. A cookie needs 20 ms in the oven, the oven has 12 places, and a box has 12 cookies. In one loop, the oven bakes one cookie at a time. `BakeSale` measured this loop on the test Mac. A batch of 120 cookies took 3,213 to 3,236 ms in three runs. In that time, 11 places of the oven stayed empty.",
    "code": W_K1, "lang": "kotlin", "alt_code": W_J1, "alt_lang": "java"},
   {"say": "A pipeline is a row of stations, with a channel between each pair. Station 1 shapes the dough. `produce` gives it a channel with room for 24 balls, and closes the channel after the last ball.",
    "code": W_K2, "lang": "kotlin", "alt_code": W_J2, "alt_lang": "java"},
   {"say": "Station 2 is a team of 12 bakers, one for each place of the oven. The bakers send into one channel, and a closer closes it after the last baker ends. The Java twin has no `close()`, so a marker value goes from baker to baker.",
    "code": W_K3, "lang": "kotlin", "alt_code": W_J3, "alt_lang": "java"},
   {"say": "Station 3 is one packer, so the count of the boxes needs no lock. The loop ends when `baked` is closed and empty, and `coroutineScope` returns when each station is done. `BakeSale` printed 10 boxes in 262 to 280 ms for this version: about 12 times as fast as the one loop.",
    "code": W_K4, "lang": "kotlin", "alt_code": W_J4, "alt_lang": "java"},
   {"say": "What occurs when the packer is slow? Run `BakeSale` with `-Pargs=slow`: 600 cookies, and a packer that needs 5 ms for each cookie. It printed `at most 85 of 600 cookies between the dough and a box`, in each of three runs. The number is the sum of the places: 48 in `baked`, 12 in the oven, 24 in `balls`, and 1 with the shaper. When these are full, each station before the packer waits. Backpressure goes from the last station to the first.",
    "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "A team of helpers, an oven probe and the first shop that answers",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/PipelineModel.kt", f"{lab}/main/{P}/CookAll.kt", f"{lab}/main/{P}/ProbeFlow.kt", f"{lab}/main/{P}/FirstOffer.kt"],
  "run": "./gradlew :coroutines:test --tests 'workbench.coroutines.l09.*'",
  "steps": [
   "Read `PipelineModel.kt` and the three stub files. Run the tests: on the test Mac, five of the seven failed.",
   "In `CookAll.kt`, build the team in a `coroutineScope`: `produce` the dishes, start `helpers` coroutines, and close the second channel after `joinAll()`.",
   "In `ProbeFlow.kt`, keep the `Registration` that `register` returns. End the block with `awaitClose { registration.unregister() }`.",
   "In `FirstOffer.kt`, start each call with `async`, and `select` on the `onAwait` clauses. Then cancel each call, and return the first offer.",
   "Run the tests two times, and write the result of each run."
  ],
  "hints": [
   "`produce` needs `@OptIn(ExperimentalCoroutinesApi::class)` on the function. Close the second channel from a coroutine of its own: `launch { team.joinAll(); done.close() }`.",
   "`awaitClose` is in the package `kotlinx.coroutines.channels`. It pauses until the collector stops, so it is the last line of the `callbackFlow` block.",
   "`select { calls.forEach { c -> c.onAwait { it } } }` is one `select` with one clause for each call. A cancel of a call that is done has no effect, so you can cancel each call."
  ],
  "done_when": "All seven tests in `ChannelsTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write a team of three from memory",
  "minutes": 5,
  "prompt": "Close this page. A kitchen has three sinks. Write `suspend fun washAll(pans: List<String>)`. It calls the suspend function `wash(pan)` for each pan, with three washes at the same time at most. Use a channel and three coroutines. The function returns when each pan is clean, and a failure of one wash cancels the others.\n\nCompare your code with the answer.",
  "answer": {"lang": "kotlin", "src": "@OptIn(ExperimentalCoroutinesApi::class)\nsuspend fun washAll(pans: List<String>) = coroutineScope {\n    val pile = produce { for (pan in pans) send(pan) }   // closed when the block ends\n    repeat(3) {\n        launch { for (pan in pile) wash(pan) }           // each pan goes to one helper\n    }\n}   // coroutineScope waits for the producer and the three helpers",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "// Java equivalent: a pool of 3 threads, and invokeAll to wait for each task\nvoid washAll(List<String> pans) throws Exception {\n    try (ExecutorService sinks = Executors.newFixedThreadPool(3)) {\n        List<Callable<Void>> tasks = pans.stream()\n            .<Callable<Void>>map(pan -> () -> { wash(pan); return null; })\n            .toList();\n        for (Future<Void> f : sinks.invokeAll(tasks)) f.get();   // throws the first failure\n    }   // a failure does not cancel the other washes\n}"}}
 },
 "recap": [
  "A `Channel` gives each element to exactly one receiver. Its capacity sets the pace of the sender: rendezvous, n places, unlimited or conflated.",
  "A `for` loop over a channel ends only when the channel is closed and empty. Call `close()` after the last `send`, or use `produce`.",
  "N coroutines on one channel keep at most N elements in work. For many senders into one channel, a closer calls `close()` after `joinAll()`.",
  "`select` runs the first clause that is ready, and it prefers the first clause in the code. The cancel of the other calls is your work.",
  "`callbackFlow` makes a flow from a listener API. Its block ends with `awaitClose`, which removes the listener.",
  "`buffer` keeps each value, `conflate` drops old values while the collector is busy, and `collectLatest` cancels the old block."
 ],
 "quiz": [
  {"q": "The code has `val hatch = Channel<String>()`. A coroutine calls `hatch.send(\"soup\")`, and then prints `sent`. No coroutine receives from `hatch`. What occurs?",
   "options": ["`sent` prints at once, because `send` puts the element into a buffer", "`send` pauses with no end, and `sent` does not print", "`send` throws `IllegalStateException`, because the channel has no receiver", "The channel drops the element, and `sent` prints after that"],
   "answer": 1,
   "why": "The default capacity is rendezvous: the channel has no place, so `send` waits until a receiver takes the element. In `ChannelCapacities`, each rendezvous `send` returned only when the helper took the plate, one each 100 ms. With no receiver, the coroutine waits with no end, and no exception shows it."},
  {"q": "Three helpers send their results into the channel `done`, and the caller runs `for (r in done)`. The code calls `done.close()` directly after it starts the helpers. What occurs?",
   "options": ["The loop gets each result, and then it ends without an error", "The loop waits with no end, because `close()` came too early", "A `send` of a helper throws `ClosedSendChannelException`", "`close()` pauses until the three helpers are done with their work"],
   "answer": 2,
   "why": "A closed channel accepts no element, so the first `send` after the close throws. `TeamTable` printed `ClosedSendChannelException` after 116 to 121 ms for this case, with 0 plates at the table. `close()` does not wait. Put it in a coroutine of its own, after `team.joinAll()`."},
  {"q": "A collector starts this flow. What occurs?\n\n```kotlin solo\ncallbackFlow {\n    probe.register { trySend(it) }\n}\n```",
   "options": ["The readings come until the collector stops, and then the listener goes away", "No reading comes, and the collector waits for the first one with no end", "The library removes the listener for you when the block of the flow ends", "`callbackFlow` throws `IllegalStateException`"],
   "answer": 3,
   "why": "The block ends directly after `register`, with no `awaitClose`. `ProbeBridge` printed the `IllegalStateException` of this case, and the probe still had 1 listener. `awaitClose { ... }` keeps the block open until the collector stops, and then removes the listener."},
  {"q": "A screen shows the minutes that a roast still needs. One calculation takes 300 ms, and a probe gives a reading each 100 ms. Only the newest result is of use, and an old calculation must stop at once. Which operator fits?",
   "options": ["`collectLatest { }`", "`conflate()`, because it keeps the newest reading", "`buffer()`, because it loses no reading", "A channel with `Channel.UNLIMITED`"],
   "answer": 0,
   "why": "`collectLatest` cancels the block in work when a new reading comes. In `FlowBackpressure`, it started three blocks and ended only the block for reading 3. `conflate` drops readings, but it ends each calculation that it starts. `buffer` and an unlimited channel do each old calculation."},
  {"q": "A Reactor pipeline uses `onBackpressureLatest()` for the readings of a thermometer. Which Kotlin Flow operator has the same effect?",
   "options": ["`buffer()`", "`conflate()`", "`collectLatest { }`", "`flowOn(Dispatchers.IO)`"],
   "answer": 1,
   "why": "The two keep only the newest value while the consumer is busy. The demo and its Reactor twin printed `1 3` for the two. `collectLatest` is the twin of `switchMap`, which cancels the work in progress. `buffer()` is the twin of `onBackpressureBuffer`.",
   "from": "rx-07"}
 ],
 "flashcards": [
  {"front": "What is the default capacity of `Channel<T>()`, and what does it mean for `send`?", "back": "`RENDEZVOUS`: no place. `send` pauses until a receiver takes the element."},
  {"front": "What does a `Channel.CONFLATED` channel do with a new element when one waits?", "back": "The new element replaces it. `send` never pauses, and a slow receiver gets only the newest element."},
  {"front": "More than one coroutine receives from one channel. How many of them get each element?", "back": "Exactly one. This is fan-out, and N receivers keep at most N elements in work."},
  {"front": "When does `for (x in channel)` end?", "back": "When the channel is closed and each element in it is received."},
  {"front": "Why must a `callbackFlow` block end with `awaitClose { ... }`?", "back": "It keeps the flow open until the collector stops, and then removes the listener. Without it, `callbackFlow` throws `IllegalStateException`."},
  {"front": "Two `select` clauses are ready at the same time. Which one wins?", "back": "The first clause in the code. `selectUnbiased` picks at random."},
  {"front": "What is the difference between `conflate()` and `collectLatest { }` for a slow collector?", "back": "`conflate` drops the values that come while the block runs. `collectLatest` cancels the block when a new value comes."}
 ],
 "terms": [
  {"term": "Channel", "plain": "A queue between coroutines. Each element goes to one receiver, and `send` and `receive` pause the coroutine and block no thread."},
  {"term": "Capacity", "plain": "The number of elements that can wait in a channel before `send` pauses."},
  {"term": "Rendezvous", "plain": "A channel with no place: the sender waits until a receiver takes the element."},
  {"term": "Backpressure", "plain": "A slow receiver slows the sender, so the work does not pile up between the two."},
  {"term": "Fan-out and fan-in", "plain": "Fan-out: more than one receiver on one channel. Fan-in: more than one sender into one channel."},
  {"term": "produce", "plain": "A builder that starts a coroutine with a new channel, and closes the channel when the block ends."},
  {"term": "select", "plain": "Waits for more than one clause, and runs the clause that is ready first."},
  {"term": "callbackFlow", "plain": "A flow builder with a channel inside. It makes a flow from the callbacks of a listener API."}
 ],
 "explain_back": {
  "prompt": "A friend wants to order 5,000 loaves for a festival with `loaves.map { async { bakery.order(it) } }.awaitAll()`. The bakery can take 8 calls at the same time. Tell the friend the problem, and how a channel with a team solves it.",
  "answer": "That code starts 5,000 coroutines at once, so the bakery gets 5,000 calls at the same time. In `FanOutFanIn`, the `async` mode had all 20 dishes in work at once. With a channel, one producer sends the orders into a rendezvous channel, and 8 coroutines loop over it. Each order goes to exactly one of them, so at most 8 calls run, and the producer waits until a helper is free. The helpers send the tickets into a second channel. A coroutine of its own closes that channel after `joinAll()`, so the loop of the caller can end. All of it is in one `coroutineScope`: one failed order cancels the producer and the other helpers, and the caller gets the exception."
 },
 "deeper": {
  "minutes": 10,
  "body": "The source of kotlinx.coroutines 1.11.0 marks two old tools. `actor { }` has the mark `@ObsoleteCoroutinesApi`. A coroutine that loops over a channel of messages does the same work, and the lesson on shared state calls this confinement. `BroadcastChannel` is deprecated with the level `ERROR`, and its message names `SharedFlow` as the replacement.\n\nThe default buffer of 64 comes from the property `kotlinx.coroutines.channels.defaultBuffer`. In the source, [`buffer()`](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/buffer.html), `channelFlow` and `callbackFlow` use this default when you give no size. When you calculate the memory of a pipeline, count these buffers too.\n\n`trySend` and `tryReceive` never pause, and they return a `ChannelResult`. They are for code that cannot pause, such as a callback. `trySendBlocking` is for a plain thread that can wait.\n\nThe [channels guide](https://kotlinlang.org/docs/channels.html#prime-numbers-with-pipeline) has a pipeline that finds prime numbers. Each prime gets its own coroutine, so the pipeline grows while it runs. It shows that coroutines and channels are small. For a real program, a fixed number of stations is easier to watch and to cancel.\n\nThe track on Kotlin Flow goes on from here. Its lesson on buffering explains how `buffer`, `conflate` and `flowOn` join their channels into one. Its lesson on bridges and tests comes back to `callbackFlow`."
 },
 "sources": [
  {"title": "Channels (Kotlin documentation)", "url": "https://kotlinlang.org/docs/channels.html"},
  {"title": "Select expression (Kotlin documentation)", "url": "https://kotlinlang.org/docs/select-expression.html"},
  {"title": "Channel (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.channels/-channel/"},
  {"title": "callbackFlow (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/callback-flow.html"},
  {"title": "kotlinx.coroutines 1.11.0 (source code)", "url": "https://github.com/Kotlin/kotlinx.coroutines/tree/1.11.0/kotlinx-coroutines-core"}
 ]
}
# the stage: the lesson in seven steps, at the top of the page (brief/gen/co09_stage.py)
from co09_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/co-09.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
