"""Lesson flow-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/flow-05.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0, Reactor 3.8.8). The runs are
listed in brief/retrofit/flow-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, compare, figure

lab = "labs/flows/src"
P = "kotlin/workbench/flows/l05"
J = "java/workbench/flows/l05"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :flows:demo -Pmain=workbench.flows.l05.{cls}"
def demo(name):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
            "file": f"{lab}/demo/{P}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                    "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}}
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

# Two helpers that the kit (fig2.py) does not have.
def marks(wide, label, rows, top_ms, scale, name_w=0):
    """Rows of marks on one time scale. rows: (name, text at the right, hue, [ms, ...] or [(ms, text), ...], index of the accent or None).
    A mark with a text is a card of 24 units. A mark with no text is a tick of 12 units. scale: the ms values under the rows."""
    if wide:
        W, x0, x1, row, first = 700, 24 + name_w, 616, 40, 8
    else:
        W, x0, x1, row, first = 340, 22, 318, 56, 4
    x = lambda ms: x0 + (x1 - x0) * ms / top_ms
    s = Svg(W, first + len(rows) * row + 24, label)
    for i, (name, right, hue, at, acc) in enumerate(rows):
        y = first + i * row
        if wide:
            s.text(10, y + 23, name, "lbl", "start")
            s.text(690, y + 23, right, "lbl num", "end")
            base = y + 18
        else:
            s.text(10, y + 15, name, "lbl", "start")
            s.text(330, y + 15, right, "lbl num", "end")
            base = y + 36
        s.line(x(0), base, x(top_ms), base, "axis")
        for n, m in enumerate(at):
            ms, txt = m if isinstance(m, tuple) else (m, None)
            h = "acc" if n == acc else hue
            if txt:
                s.card(x(ms) - 12, base - 12, 24, 24, txt, h)
            else:
                s.rect(x(ms) - 6, base - 10, 12, 20, "card " + h, rx=3)
    y = first + len(rows) * row + 16
    for ms in scale:
        t = f"{ms} ms" if ms else "0"
        if x(ms) + len(t) * 3.8 > W - 4:
            s.text(W - 8, y, t, "cap sm mute", "end")
        else:
            s.text(x(ms), y, t, "cap sm mute")
    return s.svg()

def fails(wide):
    """One flow of three fails: the scope cancels the other flow, and the caller gets the exception."""
    label = ("merge joins a table flow and a phone flow. At 210 ms the phone flow throws IllegalStateException. "
             "The scope of merge cancels the table flow: it ends with JobCancellationException at 210 ms. "
             "The caller gets the IllegalStateException of the phone flow.")
    if wide:
        s = Svg(700, 214, label)
        s.card(20, 16, 240, 50, "Table flow", "mint", sub="ended at 210 ms: cancelled")
        s.card(440, 16, 240, 50, "Phone flow", "acc", sub="threw at 210 ms")
        s.card(230, 96, 240, 46, "merge", "sky", sub="one scope for the two flows")
        s.card(200, 172, 300, 34, "Caller: IllegalStateException", "stone")
        s.line(560, 66, 476, 104, "ln", head=True)
        s.text(592, 92, "1 throws", "cap sm")
        s.line(230, 104, 148, 70, "ln", head=True)
        s.text(116, 92, "2 cancels", "cap sm")
        s.line(350, 142, 350, 168, "ln", head=True)
        s.text(410, 160, "3 throws again", "cap sm")
        return s.svg()
    s = Svg(340, 268, label)
    s.card(6, 8, 160, 50, "Table flow", "mint", sub="cancelled at 210 ms")
    s.card(174, 8, 160, 50, "Phone flow", "acc", sub="threw at 210 ms")
    s.card(50, 116, 240, 46, "merge", "sky", sub="one scope for the two flows")
    s.card(30, 224, 280, 34, "Caller: IllegalStateException", "stone")
    s.line(255, 58, 255, 112, "ln", head=True)
    s.text(292, 90, "1 throws", "cap sm")
    s.line(85, 116, 85, 62, "ln", head=True)
    s.text(124, 90, "2 cancels", "cap sm")
    s.line(170, 162, 170, 220, "ln", head=True)
    s.text(232, 196, "3 throws again", "cap sm")
    return s.svg()

# ------------------------------------------------------------------ part 1
K_BUG = """dishes.flatMapMerge(concurrency = 4) { dish ->
    val plate = stove.cook(dish)        // a suspend call, 100 ms
    flowOf(plate)
}"""
J_BUG = """// Java equivalent with Reactor: flatMap with a blocking call in the mapper
dishes.flatMap(dish -> {
    Plate plate = stove.cookNow(dish);  // blocks for 100 ms
    return Mono.just(plate);
}, 4);"""
K_LANES = """fun <T, R> Flow<T>.mergeLanes(lanes: Int, transform: suspend (T) -> Flow<R>): Flow<R> = channelFlow {
    val permits = Semaphore(lanes)
    collect { value ->
        val inner = transform(value)          // runs here, for one value at a time
        permits.acquire()                     // wait for a free lane
        launch { try { inner.collect { send(it) } } finally { permits.release() } }
    }
}"""
J_LANES = """// Java equivalent: one loop builds each task, a semaphore limits the lanes, and each lane is a virtual thread
static void mergeLanes(List<String> dishes, int lanes, BlockingQueue<Plate> out) throws InterruptedException {
    Semaphore permits = new Semaphore(lanes);
    for (String dish : dishes) {
        Callable<Plate> inner = () -> stove.cookNow(dish);   // built here, for one dish at a time
        permits.acquire();                                   // wait for a free lane
        Thread.ofVirtual().start(() -> {
            try { out.put(inner.call()); } catch (Exception e) { /* omitted */ } finally { permits.release(); }
        });
    }
}"""
K_FIX = """dishes.flatMapMerge(concurrency = 4) { dish -> flow { emit(stove.cook(dish)) } }"""
J_FIX = """// Java equivalent with Reactor: the wait is inside the returned Mono
dishes.flatMap(dish -> stove.cook(dish), 4);   // cook returns a lazy Mono"""

S0 = """A ticket has ten dishes, and each dish cooks for 100 ms. The stove has four burners. How long does this order take? Write a number before you read on.

""" + pair(K_BUG, J_BUG) + """

`Burners` printed 1,000 ms, with one dish on the burners at most. That is the time of a plain `map`. The demo runs in virtual time: the test clock of `runTest` skips each `delay`. So the output was the same in three runs on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0).

`flatMapMerge` is a flattening operator. For each value of the outer flow (the ticket), the lambda returns an inner flow. The operator collects the inner flows into one flow of plates. `concurrency` is the number of inner flows that it collects at the same time.

The cause of the 1,000 ms is the place of the lambda. Build the operator by hand, and you see it:

""" + pair(K_LANES, J_LANES) + """

One coroutine reads the ticket. For each dish, it calls `transform`, takes a permit, and starts a coroutine that collects the inner flow. That coroutine is a lane. The call of `transform` is in the one coroutine that reads the ticket, before the permit. The library has the same form: `flatMapMerge` is `map(transform).flattenMerge(concurrency)`, and its documentation says that it "calls transform sequentially".

That one coroutine is the head cook at the pass. If the lambda cooks the dish, the head cook cooks it alone, and the four burners stay empty. Only the returned flow gets a burner. So put the slow call there:

""" + pair(K_FIX, J_FIX) + """

With this version, `Burners` printed 300 ms, with four dishes on the burners. The Reactor twin runs in real time. The blocking mapper took 1,041 to 1,066 ms, and the lazy `Mono` took 312 to 322 ms.

With no `concurrency` argument, the limit is `DEFAULT_CONCURRENCY`. The demo printed 16 for it, and the ten dishes were done at 100 ms. The default of Reactor's `flatMap` is 256. Not measured on the test Mac. Source: `Queues.SMALL_BUFFER_SIZE` in reactor-core 3.8. Write the number that the stove can take.

**The lambda only builds the inner flow. Put the slow work in the inner flow.**

Next action: do the box below, and write the time of `lambda called for roast` and of `start cooking roast` before you run the demo."""

def stove(wide):
    label = ("Two time plans for ten dishes of 100 milliseconds, with the same five lanes: the head cook and four burners. With the cooking in the lambda, "
             "the head cook cooks the ten dishes one after the other, the four burners stay empty, and the end is at 1,000 milliseconds. With the cooking in "
             "the inner flow, the head cook only builds the flows, the burners cook four, four and two dishes, and the end is at 300 milliseconds.")
    lanes, x0, k = ["Head cook", "Burner 1", "Burner 2", "Burner 3", "Burner 4"], 84, 0.234       # k: units for 1 ms
    def plan(slow):
        def draw(s, x, y):
            for i, name in enumerate(lanes):
                s.text(x, y + i * 30 + 18, name, "cap", "start")
                s.line(x + x0, y + i * 30 + 28, x + x0 + 1000 * k, y + i * 30 + 28, "axis")
            if slow:
                s.rect(x + x0, y + 2, 1000 * k, 22, "bar acc", rx=3)
                for d in range(1, 10):
                    s.line(x + x0 + d * 100 * k, y + 3, x + x0 + d * 100 * k, y + 23, "ln")
                for i in range(1, 5):
                    s.text(x + x0 + 500 * k, y + i * 30 + 18, "empty", "cap sm mute")
            else:
                s.text(x + x0 + 6, y + 18, "only builds the flows", "cap sm", "start")
                for d in range(10):
                    s.rect(x + x0 + d // 4 * 100 * k, y + (d % 4 + 1) * 30 + 2, 100 * k, 22, "bar mint", rx=3)
            end = 1000 if slow else 300
            s.line(x + x0 + end * k, y + (26 if slow else 30), x + x0 + end * k, y + 156, "ln-r")
            s.text(x + x0 + end * k, y + 170, f"{end:,} ms", "lbl num", "end" if slow else "middle")
            s.text(x + x0, y + 170, "0", "cap sm num")
        return draw
    return compare(label, 176, ("Cook in the lambda", plan(True)), ("Cook in the inner flow", plan(False)), wide)

FIG0 = figure("With the slow work in the lambda, the four burners stay empty, and in the inner flow they cook four dishes at a time",
              "The time of ten dishes of 100 ms in two versions of `flatMapMerge(concurrency = 4)`. The head cook is the coroutine that runs the lambda. A burner is a lane.",
              stove(True), stove(False),
              "From `Burners` on the test Mac, in virtual time: 1,000 ms with one dish on the burners at most, and 300 ms with four.")

# ------------------------------------------------------------------ part 2
K_TRIO = """orders().flatMapConcat { n -> dish(n) }     // one order at a time
orders().flatMapMerge { n -> dish(n) }      // each order in its own lane
orders().flatMapLatest { n -> dish(n) }     // only the newest order"""
J_TRIO = """// Java equivalent with Reactor: the same three operators
orders().concatMap(n -> dish(n));
orders().flatMap(n -> dish(n));
orders().switchMap(n -> dish(n));"""

S1 = """A table sends three orders, 100 ms apart. Each order opens an inner flow with two parts: part a comes after 50 ms, and part b comes 150 ms later. With `flatMapConcat`, when does order 2 come in?

""" + pair(K_TRIO, J_TRIO) + """

Most persons say 100 ms. `FlatMapTrio` printed 300 ms, and the run ended at 800 ms. The source of `flattenConcat` is one line: `collect { value -> emitAll(value) }`. It has no second coroutine and no channel. The inner flow runs inside the `emit` of the outer flow. So the `delay(100)` before the next order starts only when the two parts are done.

Put `buffer()` before `flatMapConcat`, and the outer flow runs in its own coroutine. The orders came at 0, 100 and 200 ms, and the run ended at 600 ms.

`flatMapMerge` gives each order its own lane. The orders came at 0, 100 and 200 ms. The parts came in the order of completion: part 2-a at 150 ms, before part 1-b at 200 ms. The run ended at 400 ms.

`flatMapLatest` keeps only the newest order. A new order cancels the inner flow that is in work. The demo printed these lines:

```text
  100 ms  outer emits 2
  100 ms    inner 1 cancelled: ChildCancelledException: Child of the scoped flow was cancelled
```

Parts 1-b and 2-b never came, and the run ended at 400 ms. This is the operator for a search box, where each new letter makes the old search of no use. Its source is `transformLatest`, the operator below `collectLatest`. So it also waits for the cleanup of the cancelled flow.

The Reactor twin runs in real time. `flatMap` ended after 415 to 431 ms and `switchMap` after 424 to 428 ms, the same as Flow. `concatMap` is different: order 2 came at 208 to 218 ms, and the run ended after 631 to 641 ms. The timer of the Reactor source ran while the first dish cooked. A `flow { }` block cannot do that, because it waits inside `emit`.

Next action: do the box below, and draw the three rows of the figure on paper before you run the demo."""

def trio(wide):
    label = ("The times at which the outer flow emitted orders 1, 2 and 3, on one scale from 0 to 800 milliseconds. "
             "flatMapConcat: 0, 300 and 600 ms, done at 800 ms. buffer() before flatMapConcat: 0, 100 and 200 ms, done at 600 ms. "
             "flatMapMerge: 0, 100 and 200 ms, done at 400 ms. flatMapLatest: 0, 100 and 200 ms, done at 400 ms.")
    fast = [(0, "1"), (100, "2"), (200, "3")]
    rows = [("flatMapConcat", "800 ms", "sky", [(0, "1"), (300, "2"), (600, "3")], 1),
            ("buffer().flatMapConcat" if wide else "buffer(), then flatMapConcat", "600 ms", "sky", fast, None),
            ("flatMapMerge", "400 ms", "sky", fast, None),
            ("flatMapLatest", "400 ms", "sky", fast, None)]
    return marks(wide, label, rows, 800, (0, 300, 600, 800), name_w=196)

FIG1 = figure("With flatMapConcat, order 2 came at 300 ms and not at 100 ms: the outer flow waits inside emit",
              "The time at which the outer flow emitted each of three orders, and the time at which the run ended, in `FlatMapTrio`.",
              trio(True), trio(False),
              "From `FlatMapTrio` in virtual time, the same in three runs on the test Mac. Each inner flow takes 200 ms.")

# ------------------------------------------------------------------ part 3
K_JOIN = """readings.zip(dial) { c, d -> "$c of $d" }          // pairs by position
combine(readings, dial) { c, d -> "$c of $d" }     // the newest value of each flow"""
J_JOIN = """// Java equivalent with Reactor: the same two operators
Flux.zip(readings, dial, (c, d) -> c + " of " + d);
Flux.combineLatest(readings, dial, (c, d) -> c + " of " + d);"""

S2 = """Use `combine` when each value of one flow needs the newest value of the other flow. Use `zip` only when value n of one flow belongs to value n of the other.

The oven door has a screen that shows the reading and the target. Two flows feed it. The thermometer sends a reading each 100 ms: 150, 152, and up to 160 degrees. A person turns the dial to 180 at 250 ms, and to 200 at 550 ms.

""" + pair(K_JOIN, J_JOIN) + """

`zip` pairs by position: the first value with the first value, then the second with the second. `OvenDial` printed two lines for it: `150 of 180` at 250 ms and `152 of 200` at 550 ms. Then the dial flow ended, and `zip` stopped the readings with `AbortFlowException`. That is the exception that `take` uses.

`zip` also held the thermometer: reading 152 came at 350 ms, and not at 200 ms. The source of `zip` collects the first flow in the coroutine of the caller, with no buffer. Only the second flow gets its own coroutine, with a rendezvous channel. So the `emit` of a reading waits for a dial value.

The screen needs each reading with the newest dial value. That is `combine`. It starts one coroutine for each flow and keeps the newest value of each. It emits nothing before each flow has a value. After that, each new value from the two flows gives one output.

`OvenDial` printed six lines for `combine`. The first line is `152 of 180` at 250 ms: reading 152 replaced reading 150 before the dial had a value. The dial change at 550 ms gave `158 of 200` at once. With a dial that is never turned, `combine` printed no line.

Reactor has the same two operators. `Flux.zip` gave the same two pairs, but its thermometer was not held: reading 152 came at 208 to 216 ms. `Flux.combineLatest` gave the same six lines as `combine`.

Next action: do the box below, and write the first line of `zip` and of `combine` before you run the demo."""

def joins(wide):
    label = ("Five rows on one time scale from 0 to 650 milliseconds. The dial has values at 250 and 550 ms. "
             "With zip, the thermometer emitted readings at 100 and 350 ms, and the screen got lines at 250 and 550 ms: 2 lines. "
             "With combine, the thermometer emitted readings at 100, 200, 300, 400, 500 and 600 ms, "
             "and the screen got lines at 250, 300, 400, 500, 550 and 600 ms: 6 lines.")
    rows = [("Dial", "2 values", "peach", [250, 550], None),
            ("Readings with zip", "2 readings", "peach", [100, 350], 1),
            ("Lines with zip", "2 lines", "sky", [250, 550], None),
            ("Readings with combine", "6 readings", "peach", [100, 200, 300, 400, 500, 600], None),
            ("Lines with combine", "6 lines", "mint", [250, 300, 400, 500, 550, 600], None)]
    return marks(wide, label, rows, 650, (0, 250, 550), name_w=190)

FIG2 = figure("zip gave the screen 2 lines and held reading 152 until 350 ms, and combine gave it 6 lines",
              "The time of each value of the dial, of each reading and of each line on the screen, in `OvenDial`.",
              joins(True), joins(False),
              "From `OvenDial` in virtual time, the same in three runs on the test Mac. With no operator, a reading comes each 100 ms.")

# ------------------------------------------------------------------ part 4
K_SLOW = """combine(ticks, flowOf(180)) { i, d -> "$i/$d" }
    .collect { screen.draw(it); delay(100) }        // the screen is slow"""
J_SLOW = """// Java equivalent with Reactor: combineLatest before a subscriber that takes one value at a time
Flux.combineLatest(ticks, Flux.just(180), (i, d) -> i + "/" + d)
    .concatMap(v -> screen.draw(v).delayElement(Duration.ofMillis(100)), 1);"""

S3 = """A slow collector behind `combine` does not get each value. The thermometer sends 10 readings, one each 10 ms. `combine` joins them with one dial value, 180. The screen needs 100 ms for each line. Which readings does it show?

""" + pair(K_SLOW, J_SLOW) + """

`SlowBoard` printed readings 1, 3, 5, 7, 9 and 10, at 10, 110, 210, 310, 410 and 510 ms. The thermometer also became slow. It sent reading 4 at 40 ms and reading 5 at 120 ms. It sent reading 10 at 330 ms, and not at 100 ms.

The cause is in the source of `combine`. Each flow has a coroutine that sends its updates into one channel. The capacity of that channel is the number of flows, which is 2 here. A loop takes the updates in batches. It reads until it gets a second update from the same flow, and then it calls your lambda one time.

While the screen draws, the updates wait in the channel. When the channel is full, the `send` of the thermometer waits.

So `combine` with a slow collector skips values and slows its sources. It does not keep only the newest value, as `conflate()` does. Write the operator that you want after `combine`:

| After `combine(...)` | The screen showed |
|---|---|
| no operator | 1, 3, 5, 7, 9, 10 |
| `.conflate()` | 1 and 10 |
| `.buffer(3)` | 8 values: 1 to 5, 7, 9, 10 |
| `.buffer(10)` | all 10, done at 1,010 ms |

`buffer(Channel.UNLIMITED)` gave the same result as `buffer(10)`. For a screen, a skipped reading is no loss. A log that needs each reading next to its dial value must get each pair.

Reactor's `combineLatest` kept each pair. The Java twin printed all 10 lines, the last after 1,096 to 1,108 ms.

Do not build on the pairs of two flows that never suspend. For the flows `a0, a1, a2` and `b0, b1, b2`, Flow gave `a0b0, a1b1, a2b2`. Reactor gave `a2b0, a2b1, a2b2`.

Next action: do the box below, and write the readings of the first block before you run the demo."""

NOFIG3 = "The table of this part gives the readings behind each operator, and bars would show the same four rows with less in them."

# ------------------------------------------------------------------ part 5
K_MERGE = """merge(tableOrders, phoneOrders)                    // each order when it comes"""
J_MERGE = """// Java equivalent with Reactor
Flux.merge(tableOrders, phoneOrders);"""

S4 = """`merge` joins flows of one type and makes no pairs: each value goes out when it comes. The kitchen gets orders through two doors. An order from a table comes each 100 ms, and an order by phone comes each 70 ms.

""" + pair(K_MERGE, J_MERGE) + """

`OneFails` printed `phone-0` at 70 ms, `table-0` at 100 ms and `phone-1` at 140 ms. The run was done at 300 ms, when the last flow ended. The source of `merge` is a `channelFlow` with one `launch` for each flow, and it has no limit for the number of flows.

Now the phone line fails at 210 ms. What occurs with the table flow?

```text
  200 ms      kitchen got table-1
  210 ms    table ended: JobCancellationException: Parent job is Cancelling
  210 ms  the caller caught IllegalStateException: the phone line is down
```

The table flow was cancelled at 210 ms, and the caller got the exception of the phone flow. The third order of the table never came. The demo printed the same two last lines for `combine`, and for `flatMapMerge` with an inner flow that fails.

The cause is the same for each operator of this lesson. The operator starts its coroutines in one scope. The lesson on exceptions showed the rule of a scope: a child that fails cancels its parent, and the parent cancels the other children.

So one burnt dish stops the full ticket. The place of a `catch` sets what stays. A `catch` in the inner flow ends one lane, and the other lanes continue. A `catch` after the operator gets the failure when the other lanes are cancelled. The worked example runs the two places.

Reactor does the same. The Java twin printed `table ended: cancelled` and the same exception for `Flux.merge`, `Flux.combineLatest` and `flatMap`.

The lesson on errors, completion, retries and timeouts starts at this point. It shows what `catch` sees and what a `retry` runs again.

Next action: do the box below, and write the last two lines of the second block before you run the demo."""

FIG4 = figure("When the phone flow failed at 210 ms, merge cancelled the table flow, and the caller got the exception",
              "The three events of the second block of `OneFails`, in their order.",
              fails(True), fails(False),
              "From `OneFails` in virtual time, the same in three runs on the test Mac. `combine` and `flatMapMerge` printed the same two events.")

# ------------------------------------------------------------------ the record
DOC = "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/"
SRC = "https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/kotlinx-coroutines-core/common/src/flow/"
RSRC = "https://github.com/reactor/reactor-core/blob/3.8.x/reactor-core/src/main/java/reactor/"
L = {
 "id": "flow-05",
 "format": 2,
 "title": "Flattening and combining: flatMap, zip and combine",
 "minutes": 70,
 "goal": "By the end, you can put the slow call of a `flatMapMerge` where it runs on more than one lane. You can say when `flatMapConcat`, `flatMapMerge` and `flatMapLatest` take the next value. You can select `zip`, `combine` or `merge` for two flows, and say what one failure does to the other flow.",
 "before": [
  {"id": "flow-01", "idea": "In a plain flow, `emit` is a call into the collector. It returns when the collector is done with the value."},
  {"id": "flow-03", "idea": "In a `channelFlow`, more than one coroutine sends into one channel, and the collector takes the values from it."},
  {"id": "co-06", "idea": "In a scope, a child that fails cancels its parent, and the parent cancels the other children."}
 ],
 "warmup": {
  "q": "`dishes.flatMapMerge(concurrency = 4) { d -> val plate = stove.cook(d); flowOf(plate) }` gets 10 dishes. Each `cook` call suspends for 100 ms. How long does the order take?",
  "options": ["100 ms: the ten dishes cook at the same time", "300 ms: three rounds of 4, 4 and 2 dishes", "1,000 ms", "No time: the code does not compile"],
  "answer": 2,
  "why": "`Burners` printed 1,000 ms for this line, with one dish on the burners at most. `flatMapMerge` calls the lambda in the one coroutine that reads the outer flow, for one dish at a time. Only the returned flows run at the same time. With `flow { emit(stove.cook(d)) }` in the lambda, the demo printed 300 ms."
 },
 "sections": [
  {"h": "The `flatMapMerge` lambda runs for one dish at a time, before a burner is free", "body": S0, "figure": FIG0,
   "refs": [{"title": "flatMapMerge (kotlinx.coroutines API)", "url": DOC + "flat-map-merge.html", "kind": "docs"}],
   "try": {"title": "Find the place of the lambda", "minutes": 5,
    "steps": ["Read `Burners.kt`. For the block with five dishes on two burners, write the time of `lambda called for roast` and of `start cooking roast`.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Compare the block `the cooking is IN the lambda` with the block before it: the end time and the dishes on the burners.",
              "Run the Reactor twin. Its times are real."],
    "code": demo("Burners"),
    "expect": "The first block prints 1,000 ms for `map` and for the cooking in the lambda. It prints 300 ms for the cooking in the returned flow, and 100 ms with the default limit of 16. `flatMapMerge(1)` prints 1,000 ms.\n\nWith five dishes on two burners, the lambda runs for soup, salad and roast at 0 ms. The roast starts to cook at 100 ms. That block ends at 450 ms with 2 dishes on the burners. With the cooking in the lambda, the block ends at 800 ms with 1 dish. `mergeLanes` prints the same lines as the first of the two blocks. The output was the same in three runs on the test Mac.\n\nThe Reactor twin took 1,041 to 1,066 ms and 312 to 322 ms for the ten dishes. Its two blocks ended after 464 to 479 ms and 817 to 838 ms. Your times are different."}},
  {"h": "One at a time, in lanes, or only the newest: `flatMapConcat`, `flatMapMerge` and `flatMapLatest`", "body": S1, "figure": FIG1,
   "refs": [{"title": "flatMapConcat (kotlinx.coroutines API)", "url": DOC + "flat-map-concat.html", "kind": "docs"},
            {"title": "flatMapLatest (kotlinx.coroutines API)", "url": DOC + "flat-map-latest.html", "kind": "docs"}],
   "try": {"title": "Draw the three time lines", "minutes": 5,
    "steps": ["Read `FlatMapTrio.kt`. For each of the three operators, write the times of `outer emits` and the end time.",
              "Run the command of the box, and compare. Then read the block with `buffer()`.",
              "Read the last block: the outer flow emits and then waits 100 ms, and each inner flow takes 200 ms. Write its three end times.",
              "Run the Reactor twin, and find the operator with different times."],
    "code": demo("FlatMapTrio"),
    "expect": "`flatMapConcat`: the outer flow emits at 0, 300 and 600 ms, and the run ends at 800 ms. `flatMapMerge` and `flatMapLatest`: the outer flow emits at 0, 100 and 200 ms, and the run ends at 400 ms. With `flatMapLatest`, parts 1-b and 2-b do not come. With `buffer()` before `flatMapConcat`, the run ends at 600 ms. The last block prints 900 ms, 600 ms and 400 ms. The output was the same in three runs on the test Mac.\n\nIn the Reactor twin, `concatMap` emitted order 2 at 208 to 218 ms and ended after 631 to 641 ms. `flatMap` ended after 415 to 431 ms, and `switchMap` after 424 to 428 ms. Your times are different."}},
  {"h": "`zip` pairs by position, and `combine` uses the newest value of each flow", "body": S2, "figure": FIG2,
   "refs": [{"title": "zip (kotlinx.coroutines API)", "url": DOC + "zip.html", "kind": "docs"},
            {"title": "combine (kotlinx.coroutines API)", "url": DOC + "combine.html", "kind": "docs"}],
   "try": {"title": "Feed the oven screen in two ways", "minutes": 4,
    "steps": ["Read `OvenDial.kt`. Write the number of lines that `zip` shows, and the time of the second reading.",
              "Run the command of the box, and compare. Then write the first line of `combine`.",
              "Read the third block: a dial that is never turned.",
              "Run the Reactor twin, and find the time of reading 152 with `Flux.zip`."],
    "code": demo("OvenDial"),
    "expect": "`zip` shows `150 of 180` at 250 ms and `152 of 200` at 550 ms. Reading 152 comes at 350 ms, and the readings end with `AbortFlowException: Flow was aborted, no more elements needed`. `combine` shows six lines, from `152 of 180` at 250 ms to `160 of 200` at 600 ms. With a dial that is never turned, `combine` shows no line and is done at 600 ms. The output was the same in three runs on the test Mac.\n\nReactor's `zip` gave the same two pairs, at 251 to 260 ms and at 555 to 571 ms. Its reading 152 came at 208 to 216 ms. `combineLatest` gave the same six lines. Your times are different."}},
  {"h": "A slow collector makes `combine` skip values and slow its sources", "body": S3, "no_figure": NOFIG3,
   "refs": [{"title": "Combine.kt at the tag 1.11.0: combineInternal and zipImpl (kotlinx.coroutines source)", "url": SRC + "internal/Combine.kt", "kind": "read"}],
   "try": {"title": "Draw from a busy source", "minutes": 4,
    "steps": ["Read the first block of `SlowBoard.kt`. Write the readings that the screen shows, and the time at which the thermometer emits 5.",
              "Run the command of the box, and compare.",
              "Read the four blocks with `conflate()` and `buffer`. Write the number of readings for each one, and compare.",
              "Run the Java twin, and count its lines."],
    "code": demo("SlowBoard"),
    "expect": "The screen shows 1, 3, 5, 7, 9 and 10, at 10, 110, 210, 310, 410 and 510 ms. The thermometer emits 4 at 40 ms, 5 at 120 ms and 10 at 330 ms. With `conflate()`, the screen shows 1 at 10 ms and 10 at 110 ms. With `buffer(UNLIMITED)` and with `buffer(10)`, it gets all 10 values at 1,010 ms. With `buffer(3)`, it gets 8 values at 810 ms.\n\nThe last block prints `[a0b0, a1b1, a2b2]`. The output was the same in three runs on the test Mac.\n\nThe Java twin prints 10 lines, the first after 126 to 127 ms and the last after 1,096 to 1,108 ms. Its last block prints `[a2b0, a2b1, a2b2]`. Your times are different."}},
  {"h": "`merge` gives each value when it comes, and one failure cancels the other flows", "body": S4, "figure": FIG4,
   "refs": [{"title": "merge (kotlinx.coroutines API)", "url": DOC + "merge.html", "kind": "docs"}],
   "try": {"title": "Let the phone line fail", "minutes": 4,
    "steps": ["Read `OneFails.kt`. Write the order of the first four lines of the first block.",
              "Run the command of the box, and compare.",
              "In the second block, find the line of the table flow at 210 ms. Compare the last two lines of blocks 2, 3 and 4.",
              "Run the Reactor twin."],
    "code": demo("OneFails"),
    "expect": "The first block prints `phone-0` at 70 ms, `table-0` at 100 ms, `phone-1` at 140 ms and `table-1` at 200 ms. It is done at 300 ms. Blocks 2, 3 and 4 end with `table ended: JobCancellationException: Parent job is Cancelling` and `the caller caught IllegalStateException: the phone line is down`, at 210 ms. The output was the same in three runs on the test Mac.\n\nThe Reactor twin prints `table ended: cancelled` and the same exception in its three blocks with a failure, at 210 to 220 ms. Your times are different."}}
 ],
 "analogy": "A table orders ten dishes on one ticket. The head cook stands at the pass, the counter where the orders come in. The head cook reads the ticket, one line at a time, and gives each dish to a helper at a free burner. The stove has four burners, so four dishes cook at the same time. The helpers put the plates on one table when they are ready. If the head cook cooks each dish at the pass, the helpers stand at empty burners.\n\nThe picture breaks at `flatMapConcat`. A real waiter goes back to the table while a dish cooks. In `flatMapConcat`, the outer flow waits inside `emit` until the dish is done.",
 "in_your_world": "You meet this where one request starts more requests: a list of order ids, and one HTTP call for each id. Find each `flatMapMerge` in your code, and read its lambda. A suspend call before the returned flow runs for one value at a time.\n\nFirst ask if you need the operator. The documentation of `flatMapMerge` and of `flatMapConcat` says: \"we discourage its usage in a regular application-specific flows\". If one call after the other is sufficient, `map` with a suspend call does the work. Use `flatMapMerge` for a limit on calls at the same time, and `flatMapLatest` for a search box.\n\nFor two flows, ask the question of the screen: pairs by position, or the newest of each? Most screens need `combine`.",
 "mistake": "The usual mistake is the slow call in the lambda: `flatMapMerge(4) { dish -> val plate = stove.cook(dish); flowOf(plate) }`. It reads as four calls at the same time. In `Burners`, ten dishes took 1,000 ms with it, with one dish on the burners. The lambda runs in the one coroutine that reads the outer flow. Return `flow { emit(stove.cook(dish)) }`: the demo then printed 300 ms.",
 "compare": {
  "title": "Flattening and combining in Kotlin Flow and in Reactor",
  "java": {"title": "Reactor", "src": "Flux<Plate> plates  = dishes.flatMap(d -> stove.cook(d), 4);          // 312 to 322 ms for ten dishes\nFlux<Plate> inOrder = dishes.concatMap(d -> stove.cook(d));           // order 2 at 208 to 218 ms\nFlux<Plate> ordered = dishes.flatMapSequential(d -> stove.cook(d), 4);\nFlux<Hit> hits      = letters.switchMap(q -> recipes.search(q));\nFlux<Gap> byNumber  = Flux.zip(readings, dial, Gap::of);              // the readings are not held\nFlux<Gap> latest    = Flux.combineLatest(readings, dial, Gap::of);    // a slow subscriber got 10 of 10\nFlux<Order> orders  = Flux.merge(tableOrders, phoneOrders);"},
  "kotlin": {"title": "Kotlin Flow", "src": "@OptIn(ExperimentalCoroutinesApi::class)\nfun pipelines() {\n    val plates   = dishes.flatMapMerge(4) { d -> flow { emit(stove.cook(d)) } }   // 300 ms for ten dishes\n    val inOrder  = dishes.flatMapConcat { d -> flow { emit(stove.cook(d)) } }  // order 2 at 300 ms\n    // no flatMapSequential: see the worked example\n    val hits     = letters.flatMapLatest { q -> recipes.search(q) }\n    val byNumber = readings.zip(dial) { c, d -> Gap.of(c, d) }                  // reading 152 at 350 ms\n    val latest   = combine(readings, dial) { c, d -> Gap.of(c, d) }             // a slow collector got 6 of 10\n    val orders   = merge(tableOrders, phoneOrders)\n}"},
  "note": "Each operator has a twin, and the demos gave the same order of values for `flatMap` and `flatMapMerge`, and for `switchMap` and `flatMapLatest`. The differences come from the way a value moves.\n\nIn Flow, a value moves with a suspend call. So the code above an `emit` waits for it. `flatMapConcat` held the outer flow: order 2 came at 300 ms, and in Reactor at 208 to 218 ms. `zip` held the thermometer: reading 152 came at 350 ms, and in Reactor at 208 to 216 ms.\n\nA slow collector is the second difference. `combine` showed 6 of 10 readings and slowed the thermometer. `combineLatest` showed all 10.\n\nThe defaults are also different: 16 lanes in Flow, and 256 in Reactor. The 256 is from the source of Reactor, and not from a run. Flow has no `flatMapSequential`."
 },
 "worked": {
  "title": "Cook a ticket on four burners",
  "steps": [
   {"say": "The stove has four burners. The lambda builds the inner flow, and the cooking runs in the lane. `Ticket` printed 10 plates for ten dishes of 100 ms, done at 300 ms, with 4 dishes on the burners at most.",
    "code": "@OptIn(ExperimentalCoroutinesApi::class)\nfun cookAll(dishes: Flow<String>, hob: Hob): Flow<String> =\n    dishes.flatMapMerge(concurrency = 4) { dish ->   // 1. the lambda only builds the inner flow\n        flow { emit(hob.cook(dish)) }                 // 2. the cooking runs in the lane\n    }", "lang": "kotlin",
    "alt_code": "// Java equivalent with Reactor: flatMap with a limit, and the wait inside the returned Mono\nFlux<String> cookAll(Flux<String> dishes) {\n    return dishes.flatMap(dish -> cook(dish), 4);     // cook returns a lazy Mono\n}", "alt_lang": "java"},
   {"say": "Soup takes 300 ms, salad 100 ms and roast 200 ms, and the salad burns. Catch the failure in the inner flow of that dish, so only that lane ends. `Ticket` printed `bread for salad at 100, roast at 200, soup at 300`.",
    "code": "dishes.flatMapMerge(concurrency = 4) { dish ->\n    flow { emit(hob.cook(dish)) }\n        .catch { e -> if (e is BurntDish) emit(\"bread for $dish\") else throw e }   // 3. in the lane\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent with Reactor: the error operator is on the inner Mono\ndishes.flatMap(dish -> cook(dish)\n        .onErrorResume(BurntDish.class, e -> Mono.just(\"bread for \" + dish)), 4);", "alt_lang": "java"},
   {"say": "Compare a `catch` after `flatMapMerge`. `Ticket` printed one plate: `bread basket at 100`. The soup and the roast ended with `JobCancellationException` at 100 ms. A `catch` at this place can only replace the full order.",
    "code": "dishes.flatMapMerge(concurrency = 4) { dish -> flow { emit(hob.cook(dish)) } }\n    .catch { e -> if (e is BurntDish) emit(\"bread basket\") else throw e }   // the other dishes are cancelled", "lang": "kotlin",
    "alt_code": "// Java equivalent with Reactor: an error operator after flatMap gets the error of the full stream\ndishes.flatMap(dish -> cook(dish), 4)\n        .onErrorResume(BurntDish.class, e -> Mono.just(\"bread basket\"));", "alt_lang": "java"},
   {"say": "The kitchen log needs the plates in the order of the ticket. Flow has no `flatMapSequential`. Start each dish with `async`, and await the dishes in order. The buffer has n - 2 places, because one dish is in `await` and one is in `async`.",
    "code": "fun <T, R> Flow<T>.mapConcurrentOrdered(n: Int, f: suspend (T) -> R): Flow<R> = flow {\n    coroutineScope {\n        this@mapConcurrentOrdered\n            .map { value -> async { f(value) } }   // 4. start the dish\n            .buffer(n - 2)                          // 5. n dishes at most are started and not yet emitted\n            .collect { emit(it.await()) }           // 6. emit in the order of the ticket\n    }\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent with Reactor: the operator is in the library\nFlux<String> ordered = dishes.flatMapSequential(dish -> cook(dish), 4);", "alt_lang": "java"},
   {"say": "Check it with a run. The ticket has 20 dishes of 100 ms. `Ticket` printed 1,000, 700, 500 and 300 ms for n = 2, 3, 4 and 8. It had n dishes on the burners at most. Reactor's `flatMapSequential` took 1,050 to 1,065 ms, 535 to 540 ms and 316 to 329 ms for 2, 4 and 8. Run the demo with `./gradlew :flows:demo -Pmain=workbench.flows.l05.TicketKt`.",
    "code": "val plates = dishes.asFlow().mapConcurrentOrdered(4) { hob.cook(it) }.toList()\n// done at 500 ms, most on the burners = 4, in the order of the ticket: true", "lang": "kotlin",
    "alt_code": "Flux.fromIterable(twenty).flatMapSequential(d -> cook(d, Set.of()), 4).doOnNext(plates::add).blockLast();\n// done after 535 to 540 ms, most on the burners = 4, in the order of the ticket: true", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Cook a ticket on four burners and feed the oven screen",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/FanOut.kt", f"{lab}/main/{P}/OvenScreen.kt", f"{lab}/main/{P}/Model.kt"],
  "run": "./gradlew :flows:test --tests 'workbench.flows.l05.*'",
  "steps": [
   "Run the tests: all 8 fail. Two failures of `cookAll` show `expected: 4 but was: 1` for the dishes on the burners.",
   "In `FanOut.kt`, correct `cookAll`, and keep the limit of 4. Run the tests: on the test Mac, 5 failed.",
   "Write `cookAllOrSubstitute`: a `Burnt` from one dish becomes `substitute(dish)` for that dish only. Throw each other failure again.",
   "In `OvenScreen.kt`, write `ovenGaps`. Use the two flows of the test, and write the first line and its time before you run the tests.",
   "Run the tests two times."
  ],
  "hints": [
   "In `cookAll`, the lambda returns `flow { emit(stove.cook(dish)) }` and does no other work.",
   "A `catch` after `flatMapMerge` is too late. With such a version, the test got one plate, `(?, substitute, 100)`, in place of three. Put the `catch` on the inner flow.",
   "`ovenGaps` needs the newest value of each flow. With `zip`, the test showed two lines: `[(250, 150/180), (550, 152/200)]`. `flatMapMerge` needs `@OptIn(ExperimentalCoroutinesApi::class)`."
  ],
  "done_when": "All 8 tests in `FlatteningTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write a fan-out with a limit from memory",
  "minutes": 5,
  "prompt": "Close this page and the lab. Write `fun <T, R> Flow<T>.mergeLanes(lanes: Int, transform: suspend (T) -> Flow<R>): Flow<R>` with `channelFlow`, a `Semaphore` and `launch`. Then answer: which line of your code runs for one value at a time? Why must the slow call not be in `transform`?",
  "answer": {"lang": "kotlin", "src": "fun <T, R> Flow<T>.mergeLanes(lanes: Int, transform: suspend (T) -> Flow<R>): Flow<R> = channelFlow {\n    val permits = Semaphore(lanes)\n    collect { value ->                          // 1. one coroutine reads the outer flow\n        val inner = transform(value)            // 2. FOR ONE VALUE AT A TIME, before a permit\n        permits.acquire()                       // 3. wait for a free lane\n        launch {                                // 4. one coroutine for each lane\n            try { inner.collect { send(it) } }  //    each result goes into the one channel\n            finally { permits.release() }\n        }\n    }\n}\n// transform runs in the coroutine that reads the outer flow. A slow call there stops the read of the next value.\n// Only the flow that transform returns is collected in a lane. Burners printed the same lines for mergeLanes(2)\n// and for flatMapMerge(2).",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "static <T, R> void mergeLanes(Iterable<T> outer, int lanes, Function<T, Callable<R>> transform,\n                              BlockingQueue<R> out) throws InterruptedException {\n    Semaphore permits = new Semaphore(lanes);\n    for (T value : outer) {                         // 1. one thread reads the outer source\n        Callable<R> inner = transform.apply(value); // 2. for one value at a time, before a permit\n        permits.acquire();                          // 3. wait for a free lane\n        Thread.ofVirtual().start(() -> {            // 4. one virtual thread for each lane\n            try { out.put(inner.call()); }\n            catch (Exception e) { Thread.currentThread().interrupt(); }\n            finally { permits.release(); }\n        });\n    }\n}"}}
 },
 "recap": [
  "`flatMapMerge` calls the lambda for one value at a time, in the coroutine that reads the outer flow. With the cooking in the lambda, ten dishes took 1,000 ms. With the cooking in the returned flow, they took 300 ms.",
  "`flatMapConcat` runs each inner flow inside the `emit` of the outer flow: order 2 came at 300 ms. `flatMapMerge` gives each inner flow a lane, and `flatMapLatest` cancels the old inner flow.",
  "`zip` pairs by position and holds its first flow: 2 lines, and reading 152 at 350 ms. `combine` uses the newest value of each flow: 6 lines.",
  "Behind `combine`, a slow collector got 6 of 10 readings, and the thermometer became slow. `conflate()` or `buffer(n)` after `combine` sets the behaviour.",
  "`merge` gives each value when it comes. In `merge`, `combine` and `flatMapMerge`, one flow that fails cancels the other flows, and the caller gets its exception."
 ],
 "quiz": [
  {"q": "Which call runs for up to 4 dishes at the same time?\n\n```kotlin solo\ndishes.flatMapMerge(4) { d ->\n    val card = cookbook.open(d)                // suspends for 50 ms\n    flow { emit(stove.cook(d, card)) }         // suspends for 100 ms\n}\n```",
   "options": ["The two calls: the full lambda runs in a lane", "Only `stove.cook`", "Only `cookbook.open`: the inner flows run in sequence", "No call: a `flow { }` in a lambda is cold"],
   "answer": 1,
   "why": "The lambda runs in the one coroutine that reads the outer flow, for one dish at a time. Only the returned flow gets a lane. So the 50 ms of `open` add up, and the cooking runs on four lanes. In `Burners`, the cooking in the lambda took 1,000 ms for ten dishes."},
  {"q": "`merge(tableOrders, phoneOrders)` runs, and the phone flow throws `IllegalStateException` at 210 ms. The table flow has one more order at 300 ms. What does the kitchen get?",
   "options": ["The last table order at 300 ms, and then the exception", "The exception at 210 ms, and no more orders", "The last table order, and no exception", "A `JobCancellationException` at 210 ms"],
   "answer": 1,
   "why": "`OneFails` printed `table ended: JobCancellationException: Parent job is Cancelling` at 210 ms, and the caller caught the `IllegalStateException`. The flows of `merge` run in one scope. A child that fails cancels the scope, and the scope cancels the other flows."},
  {"q": "The oven screen shows each reading of the thermometer with the newest dial value. Readings come each 100 ms, and the dial changes two times. Which operator is correct?",
   "options": ["`readings.zip(dial)`", "`merge(readings, dial)`", "`readings.flatMapLatest { dial }`", "`combine(readings, dial)`"],
   "answer": 3,
   "why": "`combine` keeps the newest value of each flow. In `OvenDial`, it printed six lines, one for each update after 250 ms. `zip` printed two lines, and it held reading 152 until 350 ms. `merge` makes no pairs."},
  {"q": "`combine(ticks, flowOf(180))` feeds a screen that needs 100 ms for each line. The ticks are 1 to 10, 10 ms apart. What does the screen show?",
   "options": ["All ten values, 100 ms apart", "Only 1 and 10", "1, 3, 5, 7, 9 and 10", "1, and then an overflow error"],
   "answer": 2,
   "why": "`SlowBoard` printed 1, 3, 5, 7, 9 and 10. The channel of `combine` has one place for each flow. While the screen draws, a newer update replaces an older one in the batch, and a full channel makes the thermometer wait. All ten is the result of Reactor's `combineLatest`, or of `buffer(10)` after `combine`. Only 1 and 10 is the result of `conflate()`."},
  {"q": "The lesson on a flow from scratch measured that `emit` returns when the collector is done. Three orders come 100 ms apart, and each inner flow takes 200 ms. With `flatMapConcat`, when does the outer flow emit order 3?",
   "options": ["At 200 ms", "At 400 ms", "At 600 ms", "At 800 ms"],
   "answer": 2,
   "why": "`FlatMapTrio` printed `outer emits 3` at 600 ms. `flatMapConcat` collects each inner flow inside the `emit` of the outer flow. So each order costs 200 ms for the inner flow and 100 ms for the `delay` after it. The answer 200 ms is the time with `flatMapMerge`.",
   "from": "flow-01"}
 ],
 "flashcards": [
  {"front": "In `flatMapMerge`, does the lambda run for more than one value at the same time?", "back": "No. It runs for one value at a time, in the coroutine that reads the outer flow. Only the returned flows run at the same time."},
  {"front": "What is the default `concurrency` of `flatMapMerge`?", "back": "16: `DEFAULT_CONCURRENCY`. With it, ten dishes of 100 ms were done at 100 ms."},
  {"front": "Where does the outer flow wait while an inner flow of `flatMapConcat` runs?", "back": "Inside its `emit`. The operator has no second coroutine and no channel. `buffer()` before it lets the outer flow continue."},
  {"front": "`flatMapLatest` gets a new value while an inner flow runs. What occurs?", "back": "It cancels the inner flow with `ChildCancelledException`, and starts the inner flow of the new value."},
  {"front": "How does `zip` make its pairs, and when does it end?", "back": "By position: value n with value n. It ends with the shorter flow. It holds its first flow until the other flow has a value."},
  {"front": "When does `combine` emit its first value?", "back": "When each flow has a value. After that, it emits one output for each new value."},
  {"front": "One flow of a `merge` fails. What occurs with the other flows?", "back": "They are cancelled: `JobCancellationException: Parent job is Cancelling`. The caller gets the exception of the flow that failed."}
 ],
 "terms": [
  {"term": "Flattening", "plain": "To change a flow of flows into one flow of values. Each outer value gives one inner flow."},
  {"term": "Inner flow", "plain": "The flow that the lambda of a `flatMap` operator returns for one outer value. In the kitchen, the recipe of one dish."},
  {"term": "Lane", "plain": "One coroutine that collects one inner flow. `concurrency` is the number of lanes: the burners of the stove."},
  {"term": "Order of completion", "plain": "The results go out when they are ready, and not in the order of their inputs."},
  {"term": "zip", "plain": "An operator that pairs value n of one flow with value n of a second flow, and ends with the shorter flow."},
  {"term": "combine", "plain": "An operator that keeps the newest value of each flow, and emits one output for each new value."},
  {"term": "merge", "plain": "An operator that gives the values of two or more flows in the order in which they come."}
 ],
 "explain_back": {
  "prompt": "A helper uses `flatMapMerge(concurrency = 8)`, and the kitchen log shows one dish on the stove at a time. Say why, give the correction, and say how one burnt dish does not stop the other dishes. Use the head cook at the pass.",
  "answer": "`flatMapMerge` has one head cook at the pass: one coroutine reads the dishes and calls the lambda, for one dish at a time. The 8 burners are the lanes, and only the flow that the lambda returns is collected on a burner. The helper cooks the dish in the lambda and returns `flowOf(plate)`. So the head cook cooks each dish, and the burners stay empty. In the demo, ten dishes of 100 ms took 1,000 ms. The correction is `flow { emit(stove.cook(dish)) }` in the lambda: the demo then printed 300 ms with four burners. For a burnt dish, put `catch` on the inner flow of that dish and emit a substitute there. A `catch` after `flatMapMerge` comes too late: the lane that failed cancelled the other lanes, and the demo printed one plate."
 },
 "deeper": {
  "minutes": 8,
  "body": "The facts of this box are from the source of kotlinx.coroutines 1.11.0, in [`operators/Merge.kt`](" + SRC + "operators/Merge.kt) and [`internal/Merge.kt`](" + SRC + "internal/Merge.kt). Only the first has a run in this lesson.\n\n`flattenMerge(1)` returns `flattenConcat()`. In `Burners`, `flatMapMerge(1)` took 1,000 ms for ten dishes, with one dish on the burners. A limit of 0 fails in a `require`, with the message \"Expected positive concurrency level, but had 0\".\n\n`DEFAULT_CONCURRENCY` reads the system property `kotlinx.coroutines.flow.defaultConcurrency`, with the default 16. The property and the constant have the annotation `@FlowPreview`. The three `flatMap` operators have `@ExperimentalCoroutinesApi`. The two annotations ask for an opt-in at the level of a warning.\n\n`flattenMerge` with a limit above 1 is a channel flow, as `buffer` is. Its documentation says that it is \"buffered by default\". A `buffer` or a `flowOn` directly after it changes the one channel: this is the fusion from the lesson on buffers.\n\n`flatMapX(f)` is `map(f).flattenX()`. If you have a `Flow<Flow<T>>`, use `flattenConcat()` or `flattenMerge()` directly.\n\n`combine` is a short form of `combineTransform`. With `combineTransform`, the lambda has a collector, so it can emit no value or more than one value for an update. `combine` and `zip` are in [`operators/Zip.kt`](" + SRC + "operators/Zip.kt), and their work is in [`internal/Combine.kt`](" + SRC + "internal/Combine.kt)."
 },
 "sources": [
  {"title": "flatMapMerge (kotlinx.coroutines API)", "url": DOC + "flat-map-merge.html"},
  {"title": "combine (kotlinx.coroutines API)", "url": DOC + "combine.html"},
  {"title": "operators/Merge.kt at the tag 1.11.0: flatMapConcat, flatMapMerge, flatMapLatest, merge (kotlinx.coroutines source)", "url": SRC + "operators/Merge.kt"},
  {"title": "internal/Combine.kt at the tag 1.11.0: combineInternal and zipImpl (kotlinx.coroutines source)", "url": SRC + "internal/Combine.kt"},
  {"title": "Queues.java in reactor-core 3.8: SMALL_BUFFER_SIZE, the default concurrency of flatMap", "url": RSRC + "util/concurrent/Queues.java"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/flow05_stage.py)
from flow05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/flow-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
