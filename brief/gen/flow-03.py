"""Lesson flow-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/flow-03.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0, Reactor 3.8.8). The runs are
listed in brief/retrofit/flow-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, tw

lab = "labs/flows/src"
P = "kotlin/workbench/flows/l03"
J = "java/workbench/flows/l03"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :flows:demo -Pmain=workbench.flows.l03.{cls}"
def demo(name):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
            "file": f"{lab}/demo/{P}/{name}.kt",
            "alt": {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                    "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}}
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

# Helpers that the kit (fig2.py) does not have.
def cols(heads, rows, label, wide, arrows=False, h=46):
    """Two columns with the same rows. rows: pairs of (text, small text or None, hue). arrows: each column is a sequence.
    From brief/gen/flow-01.py."""
    gap = 16 if arrows else 10
    n = len(rows)
    if wide:
        s = Svg(700, 24 + n * (h + gap) - gap + 6, label)
        for j, x in enumerate((50, 370)):
            s.text(x + 140, 15, heads[j], "cap sm mute")
            for i, row in enumerate(rows):
                text, sub, hue = row[j]
                y = 24 + i * (h + gap)
                s.card(x, y, 280, h, text, hue, sub=sub)
                if arrows and i < n - 1:
                    s.line(x + 140, y + h + 2, x + 140, y + h + gap - 3, "ln", head=True)
        return s.svg()
    block = 22 + n * (h + gap) - gap + 14
    s = Svg(340, 2 * block - 8, label)
    for j in (0, 1):
        top = j * block
        s.text(170, top + 14, heads[j], "cap sm mute")
        for i, row in enumerate(rows):
            text, sub, hue = row[j]
            y = top + 22 + i * (h + gap)
            s.card(20, y, 300, h, text, hue, sub=sub)
            if arrows and i < n - 1:
                s.line(170, y + h + 2, 170, y + h + gap - 3, "ln", head=True)
    return s.svg()

def lanes(rows, label, wide):
    """Two cases, one below the other: the cause, what the code does, and the result. From brief/gen/co05.py.
    rows: two lists of three (text, small text, hue). One card has the hue acc."""
    if wide:
        s = Svg(700, 136, label)
        for i, row in enumerate(rows):
            y = 10 + i * 66
            for (x, w), (text, sub, hue) in zip(((10, 206), (246, 208), (484, 206)), row):
                s.card(x, y, w, 50, text, hue, sub=sub)
            s.line(219, y + 25, 242, y + 25, "ln", head=True).line(457, y + 25, 480, y + 25, "ln", head=True)
        return s.svg()
    s = Svg(340, 430, label)
    for i, row in enumerate(rows):
        for j, (text, sub, hue) in enumerate(row):
            y = 6 + i * 218 + j * 70
            s.card(10, y, 320, 48, text, hue, sub=sub)
            if j < 2:
                s.line(170, y + 48, 170, y + 64, "ln", head=True)
    return s.svg()

# ------------------------------------------------------------------ part 1
K_ORDER = """deliveryItems()                      // prints "read <item> on <thread>", and then emits the item
    .flowOn(io)
    .collect { item ->
        delay(30)                    // put it in the pantry, and write it in the pantry book
        println("stored  %-6s on %s".format(item, Thread.currentThread().name))
    }"""
J_ORDER = """// Java equivalent: a reader thread puts items in a BlockingQueue with 64 places, and main takes them
BlockingQueue<String> hatch = new ArrayBlockingQueue<>(64);
Thread reader = new Thread(() -> { /* prints "read", and calls hatch.put(item) for each line, then put(END) */ }, "io-thread");
reader.start();

for (String item = hatch.take(); !item.equals(END); item = hatch.take()) {
    Thread.sleep(30);                // put it in the pantry, and write it in the pantry book
    System.out.printf("stored  %-6s on %s%n", item, Thread.currentThread().getName());
}"""

S0 = """`flowOn(io)` moves the reader to a different thread, and it also changes the order of the lines. Read the code below, and write the order of the six lines before you run it.

A dispatcher is the part of the coroutines library that selects the thread of a coroutine. Here `io` is a dispatcher with one thread, `io-thread`. `deliveryItems()` reads three lines of a delivery note: it prints `read`, and then it emits the item. The collector needs 30 ms to put an item in the pantry.

""" + pair(K_ORDER, J_ORDER) + """

With no `flowOn`, the lines come in the order of the lesson on a flow from scratch: `read`, `stored`, `read`, `stored`, each on `main`. With `flowOn(io)`, `FlowOnOrder` printed this in each of three runs on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0):

```text
read    flour  on io-thread
read    eggs   on io-thread
read    milk   on io-thread
stored  flour  on main
stored  eggs   on main
stored  milk   on main
```

The reader went ahead: three `read` lines came before the first `stored` line. So each `emit` returned before the collector was done with the value. A flow with no buffer cannot do that, because `emit` is a call into the collector. Something between the two sides now holds the values.

The Java twin shows what holds them. A thread with the name `io-thread` puts the items in a `BlockingQueue` with 64 places, and `main` takes them out. It printed the same six lines.

Why not `withContext(io)` around the read and the `emit`? The lesson on the three checks of `flow { }` showed the result: `Flow invariant is violated`. The collector runs inside `emit`, so an `emit` on `io-thread` runs the collector on `io-thread`.

That is a bug in this kitchen. The pantry book is not thread-safe: only one thread may write in it. To move the reader and not the collector, the call between the two must go. That needs a second coroutine, and a place for the values between the two.

Next action: do the box below, and write the two orders before you run the demo."""

def order(wide):
    label = ("The order of six lines in two runs of the demo FlowOnOrder. With no flowOn: read flour, stored flour, read eggs, stored eggs, read milk, "
             "stored milk, each on the thread main. With flowOn(io): read flour, read eggs and read milk on io-thread, and then stored flour, "
             "stored eggs and stored milk on main.")
    rows = [(("read flour", "main", "mint"), ("read flour", "io-thread", "mint")),
            (("stored flour", "main", "sky"), ("read eggs", "io-thread", "mint")),
            (("read eggs", "main", "mint"), ("read milk", "io-thread", "acc")),
            (("stored eggs", "main", "sky"), ("stored flour", "main", "sky")),
            (("read milk", "main", "mint"), ("stored eggs", "main", "sky")),
            (("stored milk", "main", "sky"), ("stored milk", "main", "sky"))]
    return cols(("No flowOn: one line at a time", "flowOn(io): three reads first"), rows, label, wide, h=40)

FIG0 = figure("With flowOn(io), the reader read all three lines before the collector stored the first item",
              "The order of the six lines of `FlowOnOrder`, from the top to the bottom: no `flowOn` on the left, `flowOn(io)` on the right. The small text is the thread.",
              order(True), order(False),
              "From `FlowOnOrder` on the test Mac, the same output in three runs. The Java twin with a `BlockingQueue` printed the six lines of the right column.")

# ------------------------------------------------------------------ part 2
K_MY = """@OptIn(ExperimentalCoroutinesApi::class)                      // produce is experimental in 1.11.0
fun <T> Flow<T>.myFlowOn(dispatcher: CoroutineDispatcher, capacity: Int = 64): Flow<T> = flow {
    coroutineScope {
        val hatch = produce(dispatcher, capacity = capacity) { // the second cook, behind the wall
            this@myFlowOn.collect { send(it) }                 // the emit of the upstream is now a send
        }
        for (value in hatch) emit(value)                       // this emit is in the coroutine of the collector
    }
}"""
J_MY = """// Java equivalent: an executor for the upstream, and a queue with 64 places between the two sides
static <T> void flowOn(ExecutorService executor, Consumer<Consumer<T>> upstream, Consumer<T> downstream)
        throws InterruptedException {
    BlockingQueue<Object> hatch = new ArrayBlockingQueue<>(64);
    executor.execute(() -> {
        upstream.accept(value -> put(hatch, value));     // the emit of the upstream is now a put
        put(hatch, END);
    });
    for (Object v = hatch.take(); v != END; v = hatch.take()) downstream.accept((T) v);
}"""

S1 = """Write `flowOn` from two tools of the lesson on channels. A channel is a queue between coroutines: `send` waits if it is full, and `receive` waits if it is empty. `produce` starts a coroutine that sends into a new channel, and returns the receive side.

""" + pair(K_MY, J_MY) + """

Read it as a kitchen with a wall. The wall has a hatch, and the hatch has a shelf with 64 places. Behind the wall, a second cook works on `io`: the `produce` coroutine. That cook puts each plate on the shelf. Before the wall, a loop takes each plate from the shelf and calls `emit`. That `emit` runs in the coroutine of the collector, so the context check passes.

`flowOn` of the library does the same. Its source runs `coroutineScope { collector.emitAll(produceImpl(this)) }`, and the upstream gets a `SendingCollector`, where `emit` is `channel.send(value)`. The capacity is `Channel.BUFFERED`, which is 64.

`HandMadeFlowOn` measures how far the producer goes. The collector holds the first value and does not return. The demo counts the `emit` calls that return in that time. On the test Mac, the count was the same in three runs:

```text
plain                          emit calls returned while the collector held value 1:   0 (received 200)
myFlowOn(io, 64)               emit calls returned while the collector held value 1:  65 (received 200)
flowOn(io)                     emit calls returned while the collector held value 1:  65 (received 200)
```

The 65 are 64 values on the shelf and one value in the collector. Then the next `send` waits for a free place. So `flowOn` does not remove backpressure. The producer no longer waits for the collector: it waits for a place on the shelf.

The demo also prints the stack of the collector after `flowOn(io)`. Its top frames are your lambda and `emitAllImpl`, the loop that empties the channel. No frame of your `flow { }` block is in it, because the block runs in a different coroutine.

The last block collects with `take(1)`. The reader printed `the finally block ran on io-thread`: when the collector stops, the scope cancels the coroutine behind the wall.

Next action: do the box below, and write the three counts before you run the demo."""

def ahead(wide):
    label = ("The number of emit calls that returned while the collector held value 1, of 200 values. A plain flow: 0. myFlowOn(io) with a channel of "
             "64 places: 65. flowOn(io) of the library: 65. myFlowOn(io) with a channel of 10 places: 11.")
    rows = [("A plain flow", 0, "0", "stone"), ("myFlowOn(io), 64 places", 65, "65", "sky"), ("flowOn(io)", 65, "65", "sky"),
            ("myFlowOn(io), 10 places", 11, "11", "mint")]
    return bars(rows, 65, label, accent=2, wide=wide, ref=(64, "the channel: 64 places"))

FIG1 = figure("With flowOn(io), 65 emit calls returned while the collector held value 1: 64 in the channel and 1 in the collector",
              "The number of `emit` calls that returned while the collector held the first of 200 values, in `HandMadeFlowOn`.",
              ahead(True), ahead(False),
              "From `HandMadeFlowOn` on the test Mac, the same counts in three runs. The row with 10 places is from a run with `-Pargs=10`.")

# ------------------------------------------------------------------ part 3
K_TWO = """flow { for (i in 1..2) { log("emit", i); emit(i) } }
    .map { log("map1", it); it }
    .flowOn(io)                                // wall 1: the code above it runs on io
    .map { log("map2", it); it }
    .flowOn(cpu)                               // wall 2: map2 runs on cpu
    .collect { log("collect", it) }            // the collector stays on main"""
J_TWO = """// Java equivalent with Reactor: subscribeOn moves the source, and publishOn moves the steps below it
Flux.range(1, 2)
    .doOnNext(i -> log("emit", i))
    .map(i -> { log("map1", i); return i; })
    .subscribeOn(io)
    .publishOn(cpu)
    .map(i -> { log("map2", i); return i; })
    .toStream()                                // gives the values to the caller thread through a queue
    .forEach(i -> log("collect", i));"""

S2 = """`flowOn` moves the code above it, up to the `flowOn` before it. It moves nothing below it. Two `flowOn` calls make two walls and three rooms.

""" + pair(K_TWO, J_TWO) + """

`FlowOnThreads` runs in the debug mode of the coroutines library. The JVM property `kotlinx.coroutines.debug` adds the number of the coroutine to the name of the thread. On the test Mac, the first block printed this in three runs:

```text
  emit     1      thread=io-thread @coroutine#3
  map1     1      thread=io-thread @coroutine#3
  emit     2      thread=io-thread @coroutine#3
  map1     2      thread=io-thread @coroutine#3
  map2     1      thread=cpu-thread @coroutine#2
  collect  1      thread=main @coroutine#1
  map2     2      thread=cpu-thread @coroutine#2
  collect  2      thread=main @coroutine#1
```

The output has three coroutines, so the chain has two channels. `emit` and `map1` are above `flowOn(io)`. `map2` is above `flowOn(cpu)` and below `flowOn(io)`. The collector did not move.

Read a chain from the bottom up, because `flowOn` looks only up. Reactor is different. Its `publishOn` moves the steps below it, and its `subscribeOn` moves the source. The Java twin needs the two operators for the same three rooms. It printed `emit` and `map1` on `io-thread-2`, `map2` on `cpu-thread-1`, and `collect` on `main`.

The usual error comes from the direction. A person puts `flowOn(io)` at the end of the chain, to move the slow read. The second block of the demo has such a chain: read, parse, store, and then `flowOn(io)`. It printed:

```text
  read     flour  thread=io-thread @coroutine#4
  parse    flour  thread=io-thread @coroutine#4
  store    flour  thread=io-thread @coroutine#4
```

The store ran behind the wall, on `io-thread`. That is the thread where the pantry book must not go. The third block puts `flowOn(io)` directly below `parse`. Then each `store` line printed `thread=main @coroutine#1`.

The rule is one line.

**Put `flowOn` directly below the last line that must move.**

`flowOn` does not move the collector. If the code of the collector blocks a thread, put the `collect` call in `withContext`, as the lesson on Flow basics showed.

Next action: do the box below, and write the thread of each of the four steps before you run the demo."""

def rooms(wide):
    label = ("The chain in order: emit, map1, flowOn(io), map2, flowOn(cpu), collect. An arrow from flowOn(io) goes to the thread io-thread, which ran "
             "emit and map1, the steps above it. An arrow from flowOn(cpu) goes to the thread cpu-thread, which ran only map2, the step between the two "
             "flowOn calls. collect has no flowOn below it, and it stayed on the thread main.")
    steps = [("emit", 72, "sky"), ("map1", 72, "sky"), ("flowOn(io)", 106, "acc"), ("map2", 106, "sky"), ("flowOn(cpu)", 114, "stone"), ("collect", 90, "sky")]
    if wide:
        s, x, at = Svg(700, 122, label), 8, []
        gap = (684 - sum(w for _, w, _ in steps)) / 5
        for i, (t, w, hue) in enumerate(steps):
            s.card(x, 6, w, 42, t, hue)
            at.append((x, x + w))
            if i:
                s.line(x - gap + 3, 27, x - 3, 27, "ln", True)
            x += w + gap
        for a, b, name in ((0, 1, "io-thread"), (3, 3, "cpu-thread"), (5, 5, "main")):
            s.card(at[a][0], 76, at[b][1] - at[a][0], 38, name, "mint")
        for i, end in ((2, 1), (4, 3)):      # each flowOn sets the thread of the steps before it
            c = (at[i][0] + at[i][1]) / 2
            s.line(c, 51, c, 95, "ln").line(c, 95, at[end][1] + 5, 95, "ln", True)
        return s.svg()
    s = Svg(340, 6 * 54 - 2, label)
    for i, (t, _, hue) in enumerate(steps):
        s.card(10, 4 + i * 54, 170, 38, t, hue)
        if i:
            s.line(95, 4 + i * 54 - 13, 95, i * 54 + 1, "ln", True)
    for a, b, name in ((0, 1, "io-thread"), (3, 3, "cpu-thread"), (5, 5, "main")):
        s.card(206, 4 + a * 54, 124, (b - a) * 54 + 38, name, "mint")
    for i in (2, 4):
        s.line(183, 23 + i * 54, 268, 23 + i * 54, "ln").line(268, 23 + i * 54, 268, (i - 1) * 54 + 47, "ln", True)
    return s.svg()

FIG2 = figure("Each flowOn moved only the steps above it, up to the flowOn before it",
              "The steps of the chain in the order of the code, and the thread that ran each one. An arrow from a `flowOn` goes to the thread that it gives to the steps before it.",
              rooms(True), rooms(False),
              "The threads are from the first block of `FlowOnThreads` on the test Mac, the same in three runs. The debug names showed three coroutines.")

# ------------------------------------------------------------------ part 4
K_CASES = """ahead("collector on main, flowOn(io)") { it.flowOn(io) }
withContext(io) { ahead("collector on io, flowOn(io)") { it.flowOn(io) } }
withContext(Dispatchers.Default) { ahead("on Default, flowOn(IO)") { it.flowOn(Dispatchers.IO) } }

ahead("flowOn(io).flowOn(cpu)") { it.flowOn(io).flowOn(cpu) }
ahead("flowOn(io).map.flowOn(cpu)") { f -> f.flowOn(io).map { it }.flowOn(cpu) }"""
J_CASES = """// Java equivalent with Reactor: of two subscribeOn calls in sequence, the call nearest to the source moves the source
Flux.range(1, 2)
    .doOnNext(i -> log("emit", i))             // printed: thread=io-thread-2
    .subscribeOn(io)
    .subscribeOn(cpu)
    .blockLast();"""

S3 = """`flowOn` builds a channel only if the dispatcher changes. `FlowOnCases` uses the count of the part before: the number of `emit` calls that return while the collector holds value 1. A count of 0 says that no channel is there.

""" + pair(K_CASES, J_CASES) + """

On the test Mac, the five rows printed these counts in three runs:

- Collector on `main`, `flowOn(io)`: 65. One channel.
- Collector on `io`, `flowOn(io)`: 0. The dispatcher is the same object, so no channel.
- Collector on `Dispatchers.Default`, `flowOn(Dispatchers.IO)`: 65. The two dispatchers are different objects.
- `flowOn(io).flowOn(cpu)`: 65. One channel for two calls.
- `flowOn(io).map { }.flowOn(cpu)`: 130. Two channels.

Two `flowOn` calls in sequence fuse into one operator, and the first call, the one nearest to the source, sets the dispatcher. The demo printed `emit 1` on `io-thread`. The text of `flowOf(1, 2, 3).flowOn(Dispatchers.IO).flowOn(Dispatchers.Default)` ends with `ChannelFlowOperatorImpl[context=Dispatchers.IO]`. That text is a debug aid and not an API.

A `map` between the two calls stops the fusion. Then each channel holds 64 values, and each of the two coroutines below holds one: 64 + 64 + 1 + 1 = 130.

A `flowOn` with no dispatcher also builds no channel. With `flowOn(CoroutineName("renamed"))`, the demo printed:

```text
  emit     1      thread=main @renamed#1
  collect  1      thread=main @coroutine#1
  emit     2      thread=main @renamed#1
  collect  2      thread=main @coroutine#1
```

The lines alternate on `main`, as in a plain flow. The upstream has the same coroutine number, 1, with a different name.

One element is not permitted. `flowOf(1).flowOn(Job())` threw at the call of `flowOn`, with no `collect`: `IllegalArgumentException: Flow context cannot contain job in it.`

Reactor has a rule that looks the same for `subscribeOn`. In the Java twin, the source ran on `io-thread-2` with `subscribeOn(io).subscribeOn(cpu)`.

Next action: do the box below, and write the five counts before you run the demo."""

def cases(wide):
    """Bars on one scale. The claim is about a bar of 0, so the accent is on its name and not on the bar."""
    label = ("The number of emit calls that returned while the collector held value 1, in five cases. A collector on main with flowOn(io): 65. "
             "A collector on io with flowOn(io): 0, so no channel. A collector on Dispatchers.Default with flowOn(Dispatchers.IO): 65. "
             "Two flowOn calls in sequence: 65, one channel. Two flowOn calls with a map between them: 130, two channels.")
    rows = [(("main, flowOn(io)", "main, flowOn(io)"), 65, "sky"), (("io, flowOn(io)", "io, flowOn(io)"), 0, "stone"), (("Default, flowOn(IO)", "Default, flowOn(IO)"), 65, "sky"),
            (("flowOn(io).flowOn(cpu)", "Two flowOn calls"), 65, "sky"), (("flowOn(io).map { }.flowOn(cpu)", "Two calls and a map"), 130, "mint")]
    mark = "one channel: 64 + 1"
    if wide:
        left, span = 286, 350
        s = Svg(700, 30 + 5 * 36 + 6, label)
        s.line(left + span / 2, 22, left + span / 2, 30 + 5 * 36, "ln-r").text(left + span / 2, 14, mark, "cap mute")
        s.line(left, 28, left, 30 + 5 * 36, "axis")
        for i, (name, val, hue) in enumerate(rows):
            y = 30 + i * 36
            if val:
                s.text(14, y + 21, name[0], "lbl", "start").rect(left, y + 4, span * val / 130, 26, "bar " + hue, rx=3)
            else:
                s.card(6, y + 2, tw(name[0]) + 18, 30, name[0], "acc")
                s.rect(left, y + 4, 2, 26, "bar stone", rx=1).text(left + 12, y + 21, "no channel", "cap mute", "start")
            s.text(690, y + 21, str(val), "lbl num", "end")
        return s.svg()
    s = Svg(340, 26 + 5 * 50, label)
    s.line(150, 20, 150, 26 + 5 * 50 - 6, "ln-r").text(150, 13, mark, "cap sm mute")
    for i, (name, val, hue) in enumerate(rows):
        y = 26 + i * 50
        if val:
            s.text(10, y + 17, name[1], "lbl", "start").rect(10, y + 23, 280 * val / 130, 18, "bar " + hue, rx=3)
        else:
            s.card(4, y - 1, tw(name[1]) + 16, 23, name[1], "acc")
            s.rect(10, y + 25, 2, 18, "bar stone", rx=1).text(22, y + 38, "no channel", "cap sm mute", "start")
        s.text(330, y + 37, str(val), "lbl num", "end")
    return s.svg()

FIG3 = figure("With a collector that is on io, flowOn(io) let 0 emit calls go ahead: the same dispatcher gives no channel",
              "The number of `emit` calls that returned while the collector held the first of 200 values, in five cases of `FlowOnCases`.",
              cases(True), cases(False),
              "From `FlowOnCases` on the test Mac, the same counts in three runs. `io` and `cpu` are dispatchers with one thread each.")

# ------------------------------------------------------------------ part 5
K_BAD = """flow {
    coroutineScope {
        launch { emit("grill-1") }
        launch { emit("oven-1") }
    }
}"""
J_BAD = """// Java equivalent: two threads call one consumer, and nothing stops two calls at the same time
Thread.ofVirtual().start(() -> grill.forEach(collector::accept));
Thread.ofVirtual().start(() -> oven.forEach(collector::accept));"""
K_BOTH = """fun bothCooks(grill: Flow<Plate>, oven: Flow<Plate>): Flow<Plate> = channelFlow {
    launch { grill.collect { send(it) } }
    launch { oven.collect { send(it) } }
}"""
J_BOTH = """// Java equivalent with Reactor: Flux.create gives a sink that more than one thread can call, and you complete it
Flux<Plate> both = Flux.create(sink -> {
    Thread g = Thread.ofVirtual().start(() -> grill.forEach(sink::next));
    Thread o = Thread.ofVirtual().start(() -> oven.forEach(sink::next));
    Thread.ofVirtual().start(() -> { join(g); join(o); sink.complete(); });
});"""

S4 = """One cook works at the grill and one at the oven. The diner wants one flow that gives the plates of the two cooks when they are ready. The first idea is a `flow { }` with one `launch` for each cook.

""" + pair(K_BAD, J_BAD) + """

`ChannelFlowDemo` collects that flow. It failed on the first value, the same in three runs on the test Mac:

```text
  Emission from another coroutine is detected.
  		Child of StandaloneCoroutine{Active}@63e2203c, expected child of BlockingCoroutine{Active}@1efed156.
  		FlowCollector is not thread-safe and concurrent emissions are prohibited.
  		To mitigate this restriction please use 'channelFlow' builder instead of 'flow'
```

This is the rule for the `Job` in the context check. Two coroutines can call `emit` at the same time, and then the code of the collector runs two times at the same moment. So `SafeCollector` refuses each `emit` from a coroutine that `launch` started.

The message names the builder for this work:

""" + pair(K_BOTH, J_BOTH) + """

`channelFlow { }` is a flow with a channel of 64 places, as `flowOn` builds one. Its block has a `ProducerScope` as the receiver. That scope is a `CoroutineScope`, so the block can call `launch`. It is also a `SendChannel`, so each child can call `send`.

The second block of the demo has two cooks on threads of the library, and a collector on `main`. In one run on the test Mac, it printed:

```text
  t= 10 builder block returns (children still running) thread=main
  t= 46 sent grill-0                                   thread=DefaultDispatcher-worker-1
  t= 46 collect grill-0                                thread=main
  ...
  t=104 collect oven-1                                 thread=main
  t=105 channelFlow completed after both children      thread=main
```

Each `collect` line was on `main` in three runs. The block returned after 9 to 10 ms, and the flow completed after 105 to 114 ms. The flow waits for each child: the channel closes when the block and all its children are done. Your times are different.

The Reactor twin has no channel between the two sides. Its subscriber ran on the threads of the cooks: the `collect` lines printed `grill-cook` and `oven-cook`.

Next action: do the box below, and write the thread of the `collect` lines before you run the demo."""

def fanin(wide):
    label = ("Two builders with two launched cooks. flow with launch: each cook calls emit from its own coroutine, SafeCollector refuses the first "
             "emit, and collect throws IllegalStateException. channelFlow with launch: each cook calls send into one channel of 64 places, "
             "the collector gets the four plates on the thread main, and the flow completes after the two cooks.")
    rows = [(("launch { emit(x) }", "in flow { }, for each cook", "stone"), ("launch { send(x) }", "in channelFlow { }, for each cook", "stone")),
            (("emit from a second coroutine", "SafeCollector refuses it", "bad"), ("send into one channel", "64 places, as flowOn builds", "sky")),
            (("collect throws", "IllegalStateException", "bad"), ("4 plates, each on main", "the flow ends after the two cooks", "acc"))]
    return cols(("flow { } with launch", "channelFlow { } with launch"), rows, label, wide, arrows=True)

FIG4 = figure("channelFlow gave the plates of two cooks to one collector on main, and flow { } with launch threw on the first emit",
              "Two cooks in `launch`, in two builders: `flow { }` on the left, `channelFlow { }` on the right. An arrow is \"and then\".",
              fanin(True), fanin(False),
              "From `ChannelFlowDemo` on the test Mac, three runs. The times of the lines changed from run to run, and the threads did not.")

# ------------------------------------------------------------------ part 6
K_PROD = """coroutineScope {
    val hatch = flow { at("upstream started"); for (i in 1..4) { emit(i); at("emitted $i") } }
        .buffer(1)
        .produceIn(this)
    at("produceIn returned a ReceiveChannel")
    delay(100)
    at("receive: ${hatch.receive()}")
    hatch.cancel()
    at("cancelled the channel")
}"""
J_PROD = """// Java equivalent: a thread that fills a BlockingQueue starts at once, with no consumer
BlockingQueue<Integer> hatch = new ArrayBlockingQueue<>(1);
Thread producer = new Thread(() -> {
    at("producer started");
    try {
        for (int i = 1; i <= 4; i++) { hatch.put(i); at("put " + i); }
    } catch (InterruptedException e) {
        at("producer interrupted");
    }
}, "producer");
producer.start();
Thread.sleep(100);
at("take: " + hatch.take());"""

S5 = """`produceIn(scope)` gives you the channel with no flow around it. It starts a coroutine in your scope that collects the flow, and it returns the receive side at once.

""" + pair(K_PROD, J_PROD) + """

A flow is cold: it runs when a collector calls `collect`. This channel is hot: its producer runs with no receiver. In one run of `ProduceIn` on the test Mac, the first block printed:

```text
  t=  7 produceIn returned a ReceiveChannel            thread=main
  t= 23 upstream started                               thread=main
  t= 27 emitted 1                                      thread=main
  t=125 receive: 1                                     thread=main
  t=126 cancelled the channel                          thread=main
  t=127 the scope ended                                thread=main
```

The upstream started and emitted value 1 about 100 ms before the first `receive` call. Then it waited: `buffer(1)` gives the channel one place, and the place was full. The order of the lines was the same in three runs. The times changed by some milliseconds.

The `cancel()` call is not optional. The producer is a child of your scope, and a scope waits for each child. The second block of the demo receives one value and does not cancel. It runs in `withTimeoutOrNull(300)`, and it printed:

```text
  t=305 the scope did not end: the timeout cancelled it thread=main
```

The producer waited for a free place, and the scope waited for the producer. So the rule for `produceIn` has two parts: read the channel to its end, or cancel it.

When do you use it? Use it if code needs the values as a channel, for example in a `select` expression. For all other work, collect the flow.

The Java twin has a thread that fills a `BlockingQueue` with one place. It put value 1 before `main` took a value. Then it was in the state `WAITING` until `main` interrupted it. Java has no scope that waits for the thread.

Next action: do the box below, and write the line that comes after `produceIn returned` before you run the demo."""

def hot(wide):
    label = ("Two cases of produceIn in a scope. With cancel: the producer starts with no receiver and emits value 1, the code receives one value "
             "and calls cancel, and the scope ends. With no cancel: the producer starts and emits value 1, the code receives one value, "
             "and the scope did not end in 300 milliseconds.")
    rows = [[("The producer starts", "it emits 1, no receiver", "sky"), ("receive one value", "then cancel()", "stone"),
             ("The scope ends", "at about 127 ms", "mint")],
            [("The producer starts", "it emits 1, no receiver", "sky"), ("receive one value", "no cancel()", "stone"),
             ("The scope does not end", "the timeout: 300 ms", "acc")]]
    return lanes(rows, label, wide)

FIG5 = figure("With no cancel, the scope of produceIn did not end in 300 ms: the scope waits for the producer",
              "Two blocks of `ProduceIn`: with `cancel()` in the first row, and with no `cancel()` in the second row.",
              hot(True), hot(False),
              "From `ProduceIn` on the test Mac, three runs. The scope with `cancel()` ended at 127 to 132 ms. The timeout of the second block printed at 305 to 313 ms.")

# ------------------------------------------------------------------ the record
SRC = "https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/kotlinx-coroutines-core/"
DOC = "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/"
L = {
 "id": "flow-03",
 "format": 2,
 "title": "Context and threads: flowOn, the invariant, and channelFlow",
 "minutes": 70,
 "goal": "By the end, you can say what `flowOn` builds, and which part of a chain it moves. You can give the threads of a chain with two `flowOn` calls, and collect two producers into one flow with `channelFlow`.",
 "before": [
  {"id": "flow-02", "idea": "`flow { }` checks that `emit` runs in the context of the collector. `withContext` around `emit` throws `Flow invariant is violated`."},
  {"id": "co-09", "idea": "A channel is a queue between coroutines: `send` waits if it is full, and `receive` waits if it is empty."},
  {"id": "co-04", "idea": "A dispatcher selects the thread of a coroutine, and `withContext` runs one block with a different dispatcher."}
 ],
 "warmup": {
  "q": "A flow reads three lines and emits each item, with no wait. The collector needs 30 ms for each item. You add `.flowOn(io)` before `collect`. What is the order of the `read` and `stored` lines?",
  "options": ["read 1, stored 1, read 2, stored 2, read 3, stored 3", "read 1, read 2, read 3, and then stored 1, stored 2, stored 3",
              "stored 1, stored 2, stored 3, and then the three reads", "The flow throws `Flow invariant is violated`"],
  "answer": 1,
  "why": "`FlowOnOrder` printed three `read` lines on `io-thread`, and then three `stored` lines on `main`, in each run on the test Mac. With a different dispatcher, `flowOn` runs the reader in a second coroutine, with a channel of 64 places between the two. The `emit` of the reader is then a `send` into the channel, and it does not wait for the collector. The error message is for `withContext` around `emit`."
 },
 "sections": [
  {"h": "Predict the order: with `flowOn`, the reader goes ahead of the collector", "body": S0, "figure": FIG0,
   "refs": [{"title": "flowOn (kotlinx.coroutines API)", "url": DOC + "flow-on.html", "kind": "docs"}],
   "try": {"title": "Run the delivery note with and with no flowOn", "minutes": 3,
    "steps": ["Read `FlowOnOrder.kt`. It collects the delivery note two times: plain, and with `.flowOn(io)`. Write the two orders.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Run the Java twin, and find the queue in its code."],
    "code": demo("FlowOnOrder"),
    "expect": "The plain block prints `read` and `stored` in turns, each on `main`. The block with `flowOn(io)` prints three `read` lines on `io-thread`, and then three `stored` lines on `main`. The Java twin prints those same six lines. The output was the same in three runs on the test Mac."}},
  {"h": "What `flowOn` builds: a second coroutine and a channel with 64 places", "body": S1, "figure": FIG1,
   "refs": [{"title": "ChannelFlow.kt at the tag 1.11.0 (kotlinx.coroutines source)", "url": SRC + "common/src/flow/internal/ChannelFlow.kt", "kind": "read"}],
   "try": {"title": "Build flowOn by hand, and count", "minutes": 5,
    "steps": ["Read `myFlowOn` and `ahead` in `HandMadeFlowOn.kt`. Write the three counts: plain, `myFlowOn(io)` and `flowOn(io)`.",
              "Run the command of the box, and compare.",
              "Add `-Pargs=10` to the command: a channel with 10 places in `myFlowOn`. Write its count first, and then run it.",
              "Find your `flow { }` block in the stack that the demo prints.",
              "Run the Java twin, and read its last block."],
    "code": demo("HandMadeFlowOn"),
    "expect": "The counts are 0, 65 and 65, and each version received all 200 values. With `-Pargs=10`, `myFlowOn` gives 11, and `flowOn(io)` stays at 65. The stack has six lines: your lambda two times, three frames of `emitAllImpl`, and `BaseContinuationImpl.resumeWith`. The `flow { }` block is not in it. The last block prints `collected 1, and wants no more`, and then `reader: the finally block ran on io-thread`.\n\nThe Java twin prints `collected flour on main` with a stack of four frames. Its last block prints `after 200 ms: 65 put calls returned, and the reader thread is WAITING`. The output was the same in three runs on the test Mac."}},
  {"h": "Two `flowOn` calls: two walls and three rooms", "body": S2, "figure": FIG2,
   "refs": [{"title": "Flow context (Kotlin documentation)", "url": "https://kotlinlang.org/docs/flow.html#flow-context", "kind": "read"}],
   "try": {"title": "Count the rooms", "minutes": 5,
    "steps": ["Read the first chain of `FlowOnThreads.kt`. Write the thread of `emit`, `map1`, `map2` and `collect`.",
              "Run the command of the box, and count the coroutine numbers in the first block.",
              "Read the second and the third block: find the thread of each `store` line.",
              "Run the Java twin, and compare its three blocks."],
    "code": demo("FlowOnThreads"),
    "expect": "`emit` and `map1` run on `io-thread @coroutine#3`, `map2` on `cpu-thread @coroutine#2`, and `collect` on `main @coroutine#1`. In the second block, each `store` line is on `io-thread`. In the third block, each `store` line is on `main @coroutine#1`. The threads were the same in three runs on the test Mac. The order of the lines of two threads can change: in the third block, `store flour` came before or after `parse eggs`.\n\nThe Java twin prints `io-thread-2`, `cpu-thread-1` and `main` for the first chain. With only `subscribeOn(io)`, its `store` lines are on `io-thread-2`."}},
  {"h": "Where `flowOn` builds no channel, and where it builds two", "body": S3, "figure": FIG3,
   "refs": [{"title": "Context.kt at the tag 1.11.0: flowOn and its fusion (kotlinx.coroutines source)", "url": SRC + "common/src/flow/operators/Context.kt", "kind": "read"}],
   "try": {"title": "Find the channels with a count", "minutes": 5,
    "steps": ["Read `FlowOnCases.kt`. For each of the five `ahead` rows, write the count.",
              "Run the command of the box, and compare.",
              "Read the first block: find the name and the number of the coroutine that ran `emit`.",
              "Run the Java twin, and find the thread of `emit` in each block."],
    "code": demo("FlowOnCases"),
    "expect": "The first block prints `emit` on `main @renamed#1` and `collect` on `main @coroutine#1`, in turns. The counts are 65, 0, 65, 65 and 130. After the counts, `emit 1` prints on `io-thread`. The text of the two calls in sequence is `ChannelFlowOperatorImpl[context=Dispatchers.IO]`, and the last line is `IllegalArgumentException: Flow context cannot contain job in it.`\n\nThe Java twin prints `emit` on `io-thread-2` for the two `subscribeOn` calls. For the two `publishOn` calls, it prints `emit` on `main` and `after` on `cpu-thread-1`. The output was the same in three runs on the test Mac."}},
  {"h": "`channelFlow`: more than one coroutine sends into one channel", "body": S4, "figure": FIG4,
   "refs": [{"title": "channelFlow (kotlinx.coroutines API)", "url": DOC + "channel-flow.html", "kind": "docs"}],
   "try": {"title": "Give two cooks one hatch", "minutes": 4,
    "steps": ["Run the command of the box. Read the error of the `flow { }` block first.",
              "In the `channelFlow` block, find the thread of the `sent` lines and the thread of the `collect` lines.",
              "Compare two times: the line `builder block returns`, and the line `channelFlow completed`.",
              "Run the Java twin, and find the thread of its `collect` lines."],
    "code": demo("ChannelFlowDemo"),
    "expect": "The first block prints `Emission from another coroutine is detected`, and the line that names `channelFlow`. In the second block, the `sent` lines are on a `DefaultDispatcher-worker` thread, and each `collect` line is on `main`. On the test Mac, the block returned at 9 to 10 ms, and the flow completed at 105 to 114 ms, after the two cooks. Your times are different.\n\nIn the Java twin, the `collect` lines are on `grill-cook` and `oven-cook`, and the flux completed at 174 to 179 ms."}},
  {"h": "`produceIn`: a channel in your scope that runs with no receiver", "body": S5, "figure": FIG5,
   "refs": [{"title": "produceIn (kotlinx.coroutines API)", "url": DOC + "produce-in.html", "kind": "docs"}],
   "try": {"title": "Start a producer with no receiver", "minutes": 4,
    "steps": ["Read the first block of `ProduceIn.kt`. Write the lines that you expect before `receive: 1`.",
              "Run the command of the box, and compare.",
              "Read the second block, which has no `cancel()`. Find its last line in the output.",
              "Run the Java twin, and find the state of the producer thread."],
    "code": demo("ProduceIn"),
    "expect": "The first block prints `produceIn returned a ReceiveChannel`, `upstream started` and `emitted 1`. About 100 ms later, it prints `receive: 1`, `cancelled the channel` and `the scope ended`. The second block prints `receive: 1`, and at about 300 ms `the scope did not end: the timeout cancelled it`. The order was the same in three runs on the test Mac, and the times changed by some milliseconds.\n\nThe Java twin prints `put 1` before `take: 1`, then `the producer thread is WAITING`, and then `producer interrupted`."}}
 ],
 "analogy": "The van of the grocer brings a delivery note with one line for each item. A reader in the back room reads the note, and the reading is slow. The pantry book stays on the kitchen table, and only one person writes in it. A wall is between the back room and the kitchen.\n\nThe wall has a hatch with a shelf of 64 places. The reader puts each item on the shelf, and the person at the table takes it and writes the line. Persons do not go through the wall.\n\nThe picture breaks in two places. A real shelf does not stop the reader: this shelf makes the reader wait when it is full. And when the person at the table stops, the work in the back room is cancelled.",
 "in_your_world": "You meet this in each repository that returns a `Flow` from a blocking driver or a file. The code that blocks must run on `Dispatchers.IO`, and the code of the caller must stay in the context of the caller. Find each `flowOn` in your code, and read its chain from the bottom up. Check that no code above it must stay with the collector. Examples are a client that is not thread-safe, and a write in a transaction of the caller.\n\nAlso look at the tests. A `flowOn(Dispatchers.IO)` that is not injected makes a `runTest` test wait in real time.",
 "mistake": "The usual mistake is to read `flowOn` in the direction of Reactor's `publishOn`. A person puts `flowOn(io)` at the end of the chain, to move only the slow read. `flowOn` moves all code above it. In `FlowOnThreads`, the chain read, parse, store, `flowOn(io)` printed each `store` line on `io-thread`. With `flowOn(io)` directly below `parse`, each `store` line was on `main`. Read the chain from the bottom up, and put `flowOn` directly below the last line that must move.",
 "compare": {
  "title": "flowOn by hand: a channel in Kotlin, a BlockingQueue in Java",
  "java": {"title": "HandMadeFlowOnJava.java (shortened)", "src": "static <T> void flowOn(ExecutorService executor, Consumer<Consumer<T>> upstream, Consumer<T> downstream)\n        throws InterruptedException {\n    BlockingQueue<Object> hatch = new ArrayBlockingQueue<>(64);\n    executor.execute(() -> {\n        upstream.accept(value -> put(hatch, value));   // blocks its thread if the queue is full\n        put(hatch, END);                               // a queue has no close: an end marker\n    });\n    for (Object v = hatch.take(); v != END; v = hatch.take()) downstream.accept((T) v);\n}"},
  "kotlin": {"title": "HandMadeFlowOn.kt (shortened)", "src": "fun <T> Flow<T>.myFlowOn(dispatcher: CoroutineDispatcher, capacity: Int = 64): Flow<T> = flow {\n    coroutineScope {\n        val hatch = produce(dispatcher, capacity = capacity) {\n            this@myFlowOn.collect { send(it) }         // suspends the coroutine if the channel is full\n        }                                              // produce closes the channel at the end of its block\n        for (value in hatch) emit(value)\n    }\n}"},
  "note": "The two versions have the same three parts. They are a second worker, a queue with 64 places, and a loop on the side of the caller. In the two demos, 65 calls returned while the consumer held the first value.\n\nThe difference shows when the consumer stops. In Kotlin, `take(1)` left the `coroutineScope`, and the scope cancelled the `produce` coroutine: the reader printed `the finally block ran on io-thread`. In Java, nothing stopped the reader. After 200 ms, its thread was in the state `WAITING` on a full queue, and `main` had to interrupt it.\n\nTwo more differences are in the code. A full `BlockingQueue` blocks a thread, and a full channel suspends a coroutine. A queue has no close, so the Java version sends an end marker. `produce` closes its channel when its block ends."
 },
 "worked": {
  "title": "Make a flow with `flowOn` run in virtual time",
  "steps": [
   {"say": "A reader gets one line each second from the site of the grocer. The first version has the dispatcher in the code. A test with `runTest` passes, but it is slow. `TestTime` printed `virtual=0 ms`, and a real time of 3,095 to 3,107 ms in three runs on the test Mac. `Dispatchers.Default` is not a part of the test scheduler, so each `delay` waits in real time.",
    "code": "fun slowFeed() = flow { repeat(3) { delay(1_000); emit(it) } }   // one line each second\n\nrunTest {\n    slowFeed().flowOn(Dispatchers.Default).toList()   // virtual=0 ms, wall=3107 ms\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent: an executor in the code makes the test wait in real time\nExecutorService io = Executors.newFixedThreadPool(4);\nList<Integer> lines = CompletableFuture.supplyAsync(() -> readThreeLinesSlowly(), io).join();   // 3 s of real time", "alt_lang": "java"},
   {"say": "Give the dispatcher as a parameter. The program gives `Dispatchers.IO`, and a test gives a different one. This is the signature of the lab function `importDelivery`.",
    "code": "fun importDelivery(reader: LineReader, pantry: Pantry, io: CoroutineDispatcher): Flow<DeliveryLine> =\n    flow { while (true) emit(reader.readLine() ?: break) }\n        .map { parseDeliveryLine(it) }\n        .flowOn(io)                                  // 1. the wall uses the parameter\n        .onEach { pantry.store(it) }                 // 2. below the wall: the context of the collector", "lang": "kotlin",
    "alt_code": "// Java equivalent: the Executor is a constructor argument\nfinal class DeliveryImport {\n    private final Executor io;                        // 1. a parameter\n    DeliveryImport(Executor io) { this.io = io; }\n\n    CompletableFuture<List<DeliveryLine>> readAll(LineReader reader) {\n        return CompletableFuture.supplyAsync(() -> parseAll(reader), io);   // 2. used here\n    }\n}", "alt_lang": "java"},
   {"say": "For a test of the times, give a test dispatcher that uses the scheduler of the test. Its `delay` calls move the virtual clock. `TestTime` printed `virtual=3000 ms`, and a real time of 2 to 3 ms. `flowOn` still builds its channel, because a second `StandardTestDispatcher` is a different dispatcher object.",
    "code": "runTest {\n    slowFeed().flowOn(StandardTestDispatcher(testScheduler)).toList()\n    // virtual=3000 ms, wall=2 ms\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent: a direct executor runs the task on the test thread, with no pool\nExecutor direct = Runnable::run;\nList<DeliveryLine> all = new DeliveryImport(direct).readAll(fakeReader).join();", "alt_lang": "java"},
   {"say": "For a test of the threads, give a real executor with one thread that has a name, and record the thread names in the fakes. The lab test does this: it checks that `readLine` ran on `test-io`, and that `pantry.store` did not. Run the demo with `./gradlew :flows:demo -Pmain=workbench.flows.l03.TestTimeKt`.",
    "code": "val io = Executors.newSingleThreadExecutor { r -> Thread(r, \"test-io\") }.asCoroutineDispatcher()\nfun threadName() = Thread.currentThread().name.substringBefore(\" @\")   // cut the debug text\n\nval reader = LineReader { readOn += threadName(); lines.removeFirstOrNull() }\nval pantry = Pantry { storedOn += threadName() }\n// after the collect: readOn has only \"test-io\", and storedOn has only the test thread", "lang": "kotlin",
    "alt_code": "ExecutorService io = Executors.newSingleThreadExecutor(r -> new Thread(r, \"test-io\"));\nLineReader reader = () -> { readOn.add(Thread.currentThread().getName()); return lines.poll(); };\n// after the run: readOn has only \"test-io\"", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Move only the reader, and give two cooks one hatch",
  "minutes": 12,
  "files": [f"{lab}/main/{P}/DeliveryImport.kt"],
  "run": "./gradlew :flows:test --tests 'workbench.flows.l03.*'",
  "steps": [
   "Run the tests: on the test Mac, three of the five failed. One message lists the threads that called `pantry.store`.",
   "Correct `importDelivery`: move one line. Run the tests: two fail, with `Emission from another coroutine is detected`.",
   "Write `bothCooks` with `channelFlow`: one `launch` for each cook, and `send` where the stub calls `emit`.",
   "Run the tests two times."
  ],
  "hints": [
   "`flowOn` moves the operators above it. Find the lines that must run on `io`, and put `flowOn` directly below the last one.",
   "In `channelFlow { }`, `this` is a `ProducerScope`: a `CoroutineScope` for `launch`, and a `SendChannel` for `send`. You do not close the channel or join the children.",
   "The cooks of the test use `delay`. The children of `channelFlow` get the test dispatcher, so the test runs in virtual time. The flow completes at 390 ms, with the last plate of the slow cook."
  ],
  "done_when": "All five tests in `DeliveryImportTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write flowOn by hand from memory",
  "minutes": 5,
  "prompt": "Close this page. Write `myFlowOn(dispatcher)` with `flow { }`, `coroutineScope`, `produce` and a `for` loop on the channel. Then answer with no run. Where does the block of the upstream run? Where does your `emit` run? How many `emit` calls of the upstream return while the collector holds the first value?",
  "answer": {"lang": "kotlin", "src": "@OptIn(ExperimentalCoroutinesApi::class)\nfun <T> Flow<T>.myFlowOn(dispatcher: CoroutineDispatcher): Flow<T> = flow {\n    coroutineScope {\n        val hatch = produce(dispatcher, capacity = 64) {\n            this@myFlowOn.collect { send(it) }       // the upstream: in a second coroutine, on the dispatcher\n        }\n        for (value in hatch) emit(value)             // this emit: in the coroutine of the collector\n    }\n}\n// 65 emit calls return: 64 values in the channel, and one in the collector",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "static <T> void flowOn(ExecutorService executor, Consumer<Consumer<T>> upstream, Consumer<T> downstream)\n        throws InterruptedException {\n    BlockingQueue<Object> hatch = new ArrayBlockingQueue<>(64);\n    executor.execute(() -> {                             // the upstream: on a thread of the executor\n        upstream.accept(value -> put(hatch, value));\n        put(hatch, END);\n    });\n    for (Object v = hatch.take(); v != END; v = hatch.take()) downstream.accept((T) v);   // on the caller thread\n}\n// 65 put calls return: 64 values in the queue, and one in the consumer"}}
 },
 "recap": [
  "The collector runs inside `emit`. To move the producer and not the collector, the call between the two must go.",
  "With a different dispatcher, `flowOn` runs the upstream in a second coroutine, with a channel of 64 places. The producer went 65 `emit` calls ahead.",
  "`flowOn` moves the code above it, up to the `flowOn` before it. Two calls gave three coroutines: `io-thread`, `cpu-thread` and `main`.",
  "The same dispatcher gives no channel: the count was 0. Two calls in sequence fuse, and the call nearest to the source sets the dispatcher.",
  "`channelFlow` lets each child `send` into one channel, and the flow completes after the last child. `flow { }` refuses an `emit` from `launch`.",
  "`produceIn` starts the producer with no receiver. Read the channel to its end or cancel it, because the scope waits."
 ],
 "quiz": [
  {"q": "A chain is `flow { emit(1) }.map { a(it) }.flowOn(io).map { b(it) }.collect { c(it) }`. Where do `a`, `b` and `c` run?",
   "options": ["All three on `io`", "`a` on `io`, and `b` and `c` in the context of the collector", "`a` and `b` on `io`, and `c` in the context of the collector", "`a` in the context of the collector, and `b` and `c` on `io`"],
   "answer": 1,
   "why": "`flowOn` moves the code above it, and nothing below it. In the third block of `FlowOnThreads`, `parse` is above `flowOn(io)` and printed `io-thread`. `store` is below it and printed `main @coroutine#1`. The answer with `a` and `b` on `io` reads `flowOn` in the direction of Reactor's `publishOn`."},
  {"q": "A collector holds the first value and does not return. The upstream is `flow { repeat(200) { emit(it) } }.flowOn(io)`, and the collector is on `main`. How many `emit` calls return in that time?",
   "options": ["0", "1", "64", "65"],
   "answer": 3,
   "why": "`HandMadeFlowOn` printed 65 for `flowOn(io)`, in each run on the test Mac. The channel between the two coroutines has 64 places, and one more value is in the collector. The answer 0 is the count of a plain flow, where `emit` is a call into the collector."},
  {"q": "A chain has two calls in sequence: `flowOf(1, 2).flowOn(Dispatchers.IO).flowOn(Dispatchers.Default)`. Which dispatcher runs the upstream?",
   "options": ["`Dispatchers.IO`: the two calls fuse, and the call nearest to the source sets the dispatcher", "`Dispatchers.Default`: the last call sets the dispatcher", "The two dispatchers in sequence, with two channels", "No dispatcher of the two: the upstream runs on the thread of the collector"],
   "answer": 0,
   "why": "`FlowOnCases` printed `ChannelFlowOperatorImpl[context=Dispatchers.IO]` for this chain. With `flowOn(io).flowOn(cpu)`, it printed `emit 1` on `io-thread`, and a count of 65: one channel. A `map` between the two calls gave 130: two channels."},
  {"q": "You have two flows, `grill` and `oven`. You want one flow that gives the plates of the two when they are ready. Which code does that?",
   "options": ["`flow { coroutineScope { launch { grill.collect { emit(it) } }; launch { oven.collect { emit(it) } } } }`", "`flow { withContext(Dispatchers.IO) { grill.collect { emit(it) } } }`", "`channelFlow { launch { grill.collect { send(it) } }; launch { oven.collect { send(it) } } }`", "`flow { grill.collect { emit(it) }; oven.collect { emit(it) } }`"],
   "answer": 2,
   "why": "In `channelFlow`, each child can call `send`, and the flow completes after the two children: `ChannelFlowDemo` printed each `collect` line on `main`. The `flow { }` with `launch` printed `Emission from another coroutine is detected`. The last answer compiles, but it is sequential: the plates of the oven start after the grill is done."},
  {"q": "The lesson on the three checks of `flow { }` collected two flows. `flow { coroutineScope { emit(1) } }` passed, and `flow { coroutineScope { launch { emit(1) } } }` failed. Why did the second flow fail?",
   "options": ["`launch` always uses a different dispatcher", "The `emit` is in a different coroutine, and two such coroutines can call a collector at the same time", "`coroutineScope` is not permitted in `flow { }`", "The `launch` runs after the flow completed"],
   "answer": 1,
   "why": "The context check lets a different `Job` pass only if it is a scope in the coroutine of the collector, as `coroutineScope` is. `launch` starts a different coroutine, and its message says: `FlowCollector is not thread-safe and concurrent emissions are prohibited`. The message names `channelFlow`. `launch` keeps the dispatcher of its parent.",
   "from": "flow-02"}
 ],
 "flashcards": [
  {"front": "Why does `flow { }` refuse `withContext(Dispatchers.IO) { emit(x) }`?", "back": "The collector runs inside `emit`, so it then runs on a thread of the IO pool. Use `flowOn` on the upstream."},
  {"front": "What does `flowOn(io)` build if `io` is not the dispatcher of the collector?", "back": "A second coroutine that runs the upstream on `io` and sends into a channel of 64 places. A loop emits each value in the coroutine of the collector."},
  {"front": "Which part of a chain does `flowOn` move?", "back": "Only the code above it, up to the `flowOn` before it. The collector does not move."},
  {"front": "Does `.flowOn(CoroutineName(\"x\"))` build a channel?", "back": "No. The dispatcher is the same, so the upstream runs in the same coroutine with a different name."},
  {"front": "`.flowOn(A).flowOn(B)` with nothing between the two: which dispatcher runs the upstream?", "back": "`A`. The two calls fuse into one operator with one channel, and the call nearest to the source sets the dispatcher."},
  {"front": "When does a `channelFlow` complete?", "back": "When its block and each coroutine that the block started are done. The block can return much earlier."},
  {"front": "Why is the dispatcher of `flowOn` a parameter?", "back": "`flowOn(Dispatchers.Default)` in `runTest` runs in real time: three `delay(1_000)` calls took about 3,100 ms, and the virtual clock showed 0 ms."}
 ],
 "terms": [
  {"term": "Dispatcher", "plain": "The part of the coroutines library that selects the thread of a coroutine."},
  {"term": "flowOn", "plain": "An operator that runs the code above it in a different context. With a different dispatcher, it uses a second coroutine and a channel."},
  {"term": "Channel", "plain": "A queue between coroutines: `send` waits if it is full, and `receive` waits if it is empty. In the kitchen, the hatch with its shelf."},
  {"term": "Fusion", "plain": "Two channel operators in sequence become one operator with one channel."},
  {"term": "channelFlow", "plain": "A builder with a channel. Each coroutine that its block starts can `send` into the channel."},
  {"term": "ProducerScope", "plain": "The receiver of the block of `channelFlow`: a `CoroutineScope` and a `SendChannel` in one object."},
  {"term": "produceIn", "plain": "An operator that starts a coroutine in your scope to collect a flow, and returns the channel. Read it to the end, or cancel it."},
  {"term": "Hot", "plain": "A source that runs with no receiver. A flow is cold: it runs in a `collect` call."}
 ],
 "explain_back": {
  "prompt": "A friend moved a blocking reader with `withContext(Dispatchers.IO) { emit(line) }`, and got `Flow invariant is violated`. Tell the friend why `flow { }` refuses that, and what `flowOn` does.",
  "answer": "In a flow, `emit` is a call into the collector, so the code of the collector runs inside `emit`. With `emit` inside `withContext(Dispatchers.IO)`, the collector runs on a thread of the IO pool, and the caller did not ask for that. `flow { }` checks each `emit` and refuses it. `flowOn` removes the call between the two sides. With a different dispatcher, it starts a second coroutine that runs all code above `flowOn`, and that coroutine sends each value into a channel of 64 places. On the side of the collector, a loop takes each value and calls the collector in its own coroutine. So the reader runs on IO and can go 65 values ahead, and the collector stays in its context. `flowOn` moves only the code above it, so put it directly below the read."
 },
 "deeper": {
  "minutes": 8,
  "body": "The documentation of [`flowOn`](" + DOC + "flow-on.html) has one warning for a chain on two dispatchers. Such a flow can lose elements that are in the channel when it is cancelled. For the import of a delivery note, the reader can read lines that the pantry does not get. So count the lines that are stored, and not the lines that are read.\n\nThe decision for a channel is in `ChannelFlowOperator.collect`, in [`ChannelFlow.kt`](" + SRC + "common/src/flow/internal/ChannelFlow.kt). The function builds the new context. If that context is equal to the context of the collector, it collects the upstream directly. If only the dispatcher is equal, it runs the upstream in place with the new context: this is the case `flowOn(CoroutineName(\"renamed\"))`. In all other cases, it builds the channel. The compare is on dispatcher objects, and `FlowOnCases` showed it: `Dispatchers.Default` and `Dispatchers.IO` gave a channel.\n\nIn 1.11.0, `flowOn`, `channelFlow` and `produceIn` compile with no opt-in. `CoroutineScope.produce` needs `@OptIn(ExperimentalCoroutinesApi::class)`: the demo `HandMadeFlowOn` has that line. Use the operators of the library in your code, and keep `myFlowOn` as a model.\n\n`callbackFlow` is a `channelFlow` with one more check, in [`Builders.kt`](" + SRC + "common/src/flow/Builders.kt). If its block returns and the channel is not closed, it throws an `IllegalStateException` that tells you to call `awaitClose`. The lesson on bridges and tests uses it for a listener.\n\n`buffer()` is the same machine as `flowOn` with no change of the context, and it fuses with a `flowOn` next to it. The lesson on buffers opens that."
 },
 "sources": [
  {"title": "flowOn (kotlinx.coroutines API)", "url": DOC + "flow-on.html"},
  {"title": "channelFlow (kotlinx.coroutines API)", "url": DOC + "channel-flow.html"},
  {"title": "Context.kt at the tag 1.11.0: flowOn (kotlinx.coroutines source)", "url": SRC + "common/src/flow/operators/Context.kt"},
  {"title": "ChannelFlow.kt at the tag 1.11.0 (kotlinx.coroutines source)", "url": SRC + "common/src/flow/internal/ChannelFlow.kt"},
  {"title": "Asynchronous Flow: the flow context (Kotlin documentation)", "url": "https://kotlinlang.org/docs/flow.html#flow-context"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/flow03_stage.py)
from flow03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/flow-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
