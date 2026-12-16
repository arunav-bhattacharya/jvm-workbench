"""Lesson flow-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/flow-04.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0, Reactor 3.8.8). The runs are
listed in brief/retrofit/flow-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure

lab = "labs/flows/src"
P = "kotlin/workbench/flows/l04"
J = "java/workbench/flows/l04"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :flows:demo -Pmain=workbench.flows.l04.{cls}"
def demo(name, twin=True):
    """A Kotlin demo Foo.kt (class FooKt) and its Java twin FooJava.java, read from the lab files."""
    d = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{P}/{name}.kt"), "run": run(name + "Kt"),
         "file": f"{lab}/demo/{P}/{name}.kt"}
    if twin:
        d["alt"] = {"lang": "java", "title": f"{name}Java.java", "src": read(f"{lab}/demo/{J}/{name}Java.java"),
                    "run": run(name + "Java"), "file": f"{lab}/demo/{J}/{name}Java.java"}
    else:
        d["solo"] = True
    return d
def pair(kotlin, java):
    """A Kotlin fence and its Java twin, side by side, as the validator expects."""
    return f"```kotlin\n{kotlin}\n```\n\n```java\n{java}\n```"

# A helper that the kit (fig2.py) does not have.
def timeline(wide):
    """The run of LatestJoin with a cleanup of 50 ms, on one time scale from 0 to 700 ms."""
    label = ("A time line of collectLatest from 0 to 700 milliseconds. The producer emits value 1 at 100 ms and value 2 at 200 ms. "
             "Block 1 runs from 100 to 200 ms, and its cleanup from 200 to 250 ms. Block 2 runs from 250 to 350 ms. "
             "The producer emits value 3 at 350 ms, and not at 300 ms. The cleanup of block 2 runs from 350 to 400 ms. "
             "Block 3 runs from 400 to 700 ms and completes.")
    W = 700 if wide else 340
    x0, x1 = (40, 680) if wide else (12, 328)
    x = lambda ms: x0 + (x1 - x0) * ms / 700
    top, h = (64, 40) if wide else (70, 34)
    s = Svg(W, top + h + 50, label)
    # the blocks of the collector, and the two cleanups between them
    for a, b, hue, name in ((100, 200, "stone", "1"), (250, 350, "stone", "2"), (400, 700, "mint", "block 3: 300 ms")):
        s.rect(x(a), top, x(b) - x(a), h, "card " + hue, rx=4)
        s.text((x(a) + x(b)) / 2, top + h / 2 + 4.5, name if wide or len(name) > 1 else name, "lbl")
    for a, b in ((200, 250), (350, 400)):
        s.rect(x(a), top, x(b) - x(a), h, "card peach", rx=4)
    # the emit calls of the producer
    for ms, name, y in ((100, "emit 1", 30), (200, "emit 2", 30 if wide else 48)):
        s.text(x(ms), y, name, "cap sm")
        s.line(x(ms), y + 5, x(ms), top - 3, "ln", head=True)
    cw = 150
    cx = x(350) + (30 if wide else 40)
    s.card(cx - cw / 2, 8, cw, 28, "emit 3: 350 ms", "acc")
    s.line(x(350), 36, x(350), top - 3, "ln", head=True)
    # the scale
    y = top + h + 16
    for ms in ((0, 100, 200, 250, 350, 400) if wide else (0, 100, 200, 400)):
        s.text(x(ms), y, str(ms), "cap sm mute")
    s.text(x1, y, "700 ms", "cap sm mute", "end")
    s.text(x0, y + 22, "Peach: the cleanup of a cancelled block, 50 ms" if wide else "Peach: a cleanup of 50 ms", "cap sm", "start")
    return s.svg()

# ------------------------------------------------------------------ part 1
K_PROBE = """var returned = 0
val cook = flow { for (dumpling in 1..200) { emit(dumpling); returned = dumpling } }
launch { cook.buffer(10).collect { d -> eat(d) } }   // the diner holds dumpling 1
delay(100)
println(returned)                                    // and with no buffer? buffer(0)? buffer()?"""
J_PROBE = """// Java equivalent: a queue with 10 places between a cook thread and a diner thread
BlockingQueue<Integer> queue = new ArrayBlockingQueue<>(10);
Thread.ofPlatform().daemon().start(() -> {
    for (int dumpling = 1; dumpling <= 200; dumpling++) { put(queue, dumpling); returned.set(dumpling); }
});
queue.take();                                        // the diner holds dumpling 1
Thread.sleep(100);
System.out.println(returned.get());"""
K_HAND = """fun <T> Flow<T>.handMadeBuffer(n: Int): Flow<T> = flow {
    coroutineScope {
        val channel = produce(capacity = n) { collect { send(it) } }   // coroutine 2 runs the upstream
        channel.consumeEach { emit(it) }                               // the collector side gives each value on
    }
}"""
J_HAND = """// Java equivalent: a second thread runs the upstream and puts into a queue with n places
static <T> void handMadeBuffer(List<T> upstream, int n, Consumer<T> downstream) throws InterruptedException {
    BlockingQueue<T> queue = n == 0 ? new SynchronousQueue<>() : new ArrayBlockingQueue<>(n);
    Thread producer = Thread.ofVirtual().start(() -> upstream.forEach(v -> put(queue, v)));
    for (int i = 0; i < upstream.size(); i++) downstream.accept(queue.take());
    producer.join();
}"""

S0 = """A cook makes 200 dumplings, one at a time, and a diner eats them. Then the phone of the diner rings, and the diner holds dumpling 1. How many `emit` calls of the cook return in that time? Write a number for no buffer, for `buffer(0)`, for `buffer(10)` and for `buffer()`.

""" + pair(K_PROBE, J_PROBE) + """

`AheadProbe` printed 0, 1, 11 and 65, the same in three runs on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0). The 0 is the rule of a plain flow: `emit` is a call into the collector. The other numbers come from one mechanism. The documentation of `buffer` shows it in some lines:

""" + pair(K_HAND, J_HAND) + """

`buffer(n)` runs all code above it in a second coroutine. There, the `emit` of the cook is a `send` into a channel with n places. A channel is a queue between coroutines, and `send` returns when a place is free. The coroutine of the collector takes each value from the channel and calls the real `emit`. In the demo, `handMadeBuffer(10)` gave 11, the same as `buffer(10)`.

So the count is n + 1. With `buffer(10)`, dumplings 2 to 11 are in the channel, and dumpling 1 is in the hands of the diner. Then the next `send` waits. `flowOn` builds this machine to change the thread. `buffer` builds it to change the number of places.

`buffer(0)` has no place: a `send` waits for a `receive`. Channels name that a rendezvous. The second coroutine is still there, so one `emit` returned. `buffer()` uses `Channel.BUFFERED`, which is 64 places, so the count is 65. `buffer(Channel.UNLIMITED)` gave 200: the cook never waits, and the memory has no limit.

The system property `kotlinx.coroutines.channels.defaultBuffer` changes the 64 for each channel of the program. With the value 8, `buffer()` gave 9. The documentation says that its use is "highly discouraged". Write the number in the call.

**Behind `buffer(n)`, the producer goes n + 1 values ahead: n in the channel, and one in the collector.**

Next action: do the box below, and write a number for each of the seven rows before you run the demo."""

def ahead(wide):
    label = ("The number of emit calls that returned while the collector held value 1, of 200 values. No buffer: 0. buffer(0): 1. "
             "buffer(10): 11. handMadeBuffer(10): 11. buffer() with no size: 65.")
    rows = [("No buffer", 0, "0", "stone"), ("buffer(0)", 1, "1", "sky"), ("buffer(10)", 11, "11", "sky"),
            ("handMadeBuffer(10)", 11, "11", "mint"), ("buffer()", 65, "65", "sky")]
    return bars(rows, 65, label, accent=2, wide=wide)

FIG0 = figure("Behind buffer(10), 11 emit calls returned while the collector held value 1: 10 in the channel and 1 in the collector",
              "The number of `emit` calls that returned while the diner held the first of 200 dumplings, in `AheadProbe`.",
              ahead(True), ahead(False),
              "From `AheadProbe` on the test Mac, the same counts in three runs. `buffer(Channel.UNLIMITED)` gave 200, which is not in the figure.")

# ------------------------------------------------------------------ part 2
K_POL = """readings.buffer(10)                                   // full: the thermometer waits
readings.buffer(10, BufferOverflow.DROP_OLDEST)       // full: the oldest reading in the buffer is lost
readings.buffer(10, BufferOverflow.DROP_LATEST)       // full: the new reading is lost"""
J_POL = """// Java equivalent with Reactor: the onBackpressure operators
readings.onBackpressureBuffer(10);                    // full: the stream fails
readings.onBackpressureBuffer(10, r -> {}, BufferOverflowStrategy.DROP_OLDEST);
readings.onBackpressureBuffer(10, r -> {}, BufferOverflowStrategy.DROP_LATEST);"""

S1 = """A full buffer has an overflow policy. In the part before, a full channel made the producer wait: that is `BufferOverflow.SUSPEND`, the default. Two more policies do not wait. They lose a value.

Dumplings are the wrong food to lose, so take values where only the newest is of use. An oven has a thermometer, and a screen on the oven door shows each reading. The screen holds reading 1 while 200 readings come. Which readings does it show after that?

""" + pair(K_POL, J_POL) + """

`DropPolicies` printed these rows, the same in three runs on the test Mac:

```text
buffer(10)                  SUSPEND      showed 200 readings: [1, 2, 3] ... [199, 200]
buffer(10, DROP_OLDEST)                  showed  11 readings: [1, 191, 192] ... [199, 200]
buffer(10, DROP_LATEST)                  showed  11 readings: [1, 2, 3] ... [10, 11]
```

Reading 1 is in each row, because the screen had it before the channel was full. With `DROP_OLDEST`, each new reading pushes the oldest reading out of the full channel. The newest 10 stay, and 189 readings are lost. With `DROP_LATEST`, the channel keeps its first 10 readings, and each new reading is lost. With these two policies, `send` never waits.

Select the policy by the cost of one lost value. An old temperature has no use when a newer one is there, so the screen can lose readings. A lost plate of dumplings is a guest with no lunch, so plates get `SUSPEND`.

Reactor has the same two policies with the same names. In the Java twin, the row with `DROP_OLDEST` showed 1 and 191 to 200, and the row with `DROP_LATEST` showed 1 to 11.

One row is different. `onBackpressureBuffer(10)` with no strategy showed 1 to 11, and then it failed with this message: `The receiver is overrun by more signals than expected (bounded queue...)`. A full Flow buffer with `SUSPEND` does not fail. It makes the producer wait, and the screen showed all 200 readings.

Next action: do the box below, and write the readings of each row before you run the demo."""

def policies(wide):
    """Three panels with the same full channel at the moment when reading 12 comes."""
    label = ("The same full channel in three versions, at the moment when reading 12 comes. The channel has 10 places, and it holds readings 2 to 11, "
             "because the screen holds reading 1. SUSPEND: reading 12 waits outside, and the screen later showed all 200 readings. DROP_OLDEST: reading 2 "
             "goes out of the channel and is lost, and reading 12 goes in; the screen showed 1 and 191 to 200. DROP_LATEST: reading 12 is lost, and the channel "
             "does not change; the screen showed 1 to 11.")
    P = [("SUSPEND", "all 200", "mint"), ("DROP_OLDEST", "1, 191 to 200", "stone"), ("DROP_LATEST", "1 to 11", "stone")]
    w, ph = (216, 206) if wide else (320, 196)
    s = Svg(700, ph + 4, label) if wide else Svg(340, 3 * ph + 20, label)
    for k, (name, shown, hue) in enumerate(P):
        x, y = (10 + k * 232, 0) if wide else (10, k * (ph + 10))
        c = w / 10
        s.text(x + w / 2, y + 17, name, "lbl")
        new = (x + w - 78, y + 30, 78, 30)                                    # reading 12 comes at the right end of the channel
        if k == 2:
            s.card(*new, "12", "peach").card(x, y + 30, 102, 30, "12 is lost", "stone")
            s.line(x + w - 82, y + 45, x + 107, y + 45, "ln", True)
        else:
            s.card(*new, "12", "peach")
        ry = y + 92                                                           # the row of 10 places
        for i in range(10):
            s.rect(x + i * c, ry, c, 28, "card lilac", rx=2)
        s.text(x + c / 2, ry + 18.5, "2", "cap sm").text(x + w - c / 2, ry + 18.5, "11", "cap sm")
        if k == 0:
            s.text(x + w - 88, y + 49, "waits", "cap", "end")
        if k == 1:
            s.line(x + w - c / 2, y + 63, x + w - c / 2, ry - 5, "ln", True)
            s.line(x + c / 2, ry - 3, x + c / 2, y + 65, "ln", True)
            s.card(x, y + 30, 102, 30, "2 is lost", "acc")
        s.text(x + w / 2, ry + 50, "The screen showed", "cap sm mute")
        s.card(x + w / 2 - 75, ry + 60, 150, 34, shown, hue, "lbl num")
        if k < 2:
            s.line(x + w + 8, 10, x + w + 8, ph - 8, "axis") if wide else s.line(10, y + ph + 1, 330, y + ph + 1, "axis")
    return s.svg()

FIG1 = figure("A full buffer waits, loses the oldest reading, or loses the new reading",
              "The same channel in three versions, at the moment when reading 12 comes. Its 10 places hold readings 2 to 11, because the screen still holds reading 1.",
              policies(True), policies(False),
              "From `DropPolicies` with `buffer(10)` and 200 readings on the test Mac, the same in three runs. With each of the two drop policies, the screen showed 11 readings, and 189 were lost.")

# ------------------------------------------------------------------ part 3
K_CONF = """readings.conflate()                                        // one place: the newest reading replaces the reading that waits
readings.buffer(onBufferOverflow = BufferOverflow.DROP_OLDEST)   // no capacity: also one place
readings.buffer(64, BufferOverflow.DROP_OLDEST)            // 64 places"""
J_CONF = """// Java equivalent by hand: a queue with one place, and the producer does not wait
static void putNewest(BlockingQueue<Integer> place, int reading) {
    while (!place.offer(reading)) place.poll();            // full: the old reading goes out
}"""

S2 = """`conflate()` is the buffer for the case "only the newest". Its channel has one place, and a new value replaces the value that waits there. The producer never waits.

""" + pair(K_CONF, J_CONF) + """

The first block of `Conflate` has the stuck screen and 200 readings. It printed these rows in three runs on the test Mac. The last column is the text of `toString()` of the flow:

```text
conflate()                               showed   2: [1, 200]               capacity=0, onBufferOverflow=DROP_OLDEST
buffer(onBufferOverflow = DROP_OLDEST)   showed   2: [1, 200]               capacity=-2, onBufferOverflow=DROP_OLDEST
buffer(64, DROP_OLDEST)                  showed  65: [1, 137] ... [199, 200] capacity=64, onBufferOverflow=DROP_OLDEST
```

The second row is a trap. A person wants "the newest 64" and writes `buffer(onBufferOverflow = DROP_OLDEST)`, with no capacity. The capacity is then `Channel.BUFFERED`, the -2 in the output. With `SUSPEND`, `BUFFERED` gives 64 places. With a different policy, the source of `Channel` builds a channel with one place.

So that line is `conflate()` with a different name: the screen showed readings 1 and 200. If you want 64 places, write the number. The third row showed 65 readings: reading 1, and the newest 64.

`conflate()` loses a value only while the collector is busy. The second block has three readings, one each 100 ms, in virtual time:

```text
a drawing of 300 ms: showed [1, 3]     done at 700 ms
a drawing of  50 ms: showed [1, 2, 3]  done at 350 ms
```

A drawing that started is not cancelled. With a drawing of 300 ms, the screen was busy with reading 1 when readings 2 and 3 came, and reading 3 replaced reading 2. A screen that is faster than the thermometer showed each reading.

The Java twin has a queue with one place between two threads. It showed readings 1 and 200. With a drawing of 300 ms, it showed `[1, 3]` after 713 to 726 ms of real time.

Next action: do the box below, and write the readings of the three rows before you run the demo."""

def oneplace(wide):
    label = ("The number of readings that the screen showed, of 200, while it held reading 1. conflate(): 2. "
             "buffer with the policy DROP_OLDEST and no capacity: 2. buffer(64, DROP_OLDEST): 65.")
    rows = [("conflate()", 2, "2", "sky"),
            ("buffer(onBufferOverflow = DROP_OLDEST)" if wide else "No capacity, DROP_OLDEST", 2, "2", "sky"),
            ("buffer(64, DROP_OLDEST)", 65, "65", "mint")]
    return bars(rows, 65, label, accent=1, wide=wide)

FIG2 = figure("buffer(onBufferOverflow = DROP_OLDEST) showed 2 of 200 readings: with no capacity, its channel has one place",
              "The number of readings that the screen showed, of 200 that came while it held reading 1, in `Conflate`.",
              oneplace(True), oneplace(False),
              "From the first block of `Conflate` on the test Mac, the same counts in three runs. The two readings are 1 and 200.")

# ------------------------------------------------------------------ part 4
K_FUSE = """src.buffer(10).buffer(20)               // one channel with 30 places
src.buffer(10).map { it }.buffer(20)    // two channels: a map is between the two buffers"""

S3 = """`buffer(10).buffer(20)` does not build two channels. `Fusion` counted 31 `emit` calls for it. Each operator with a channel (`buffer`, `conflate`, `flowOn`, `channelFlow`, `produceIn`) looks at the flow before it. If that flow also has a channel, the operator adds no coroutine. It puts its settings into the channel that is there. The library names this fusion.

```kotlin solo
""" + K_FUSE + """
```

The demo prints the text of `toString()` and the two counts. On the test Mac, it printed these rows in three runs:

```text
buffer(10).buffer(20)              ChannelFlowOperatorImpl[capacity=30]                               ahead  31, received 200
buffer(10).buffer()                ChannelFlowOperatorImpl[capacity=10]                               ahead  11, received 200
buffer(10).conflate()              ChannelFlowOperatorImpl[capacity=0, onBufferOverflow=DROP_OLDEST]  ahead 200, received   2
conflate().buffer(10)              ChannelFlowOperatorImpl[capacity=10, onBufferOverflow=DROP_OLDEST] ahead 200, received  11
buffer(5).flowOn(IO)               ChannelFlowOperatorImpl[context=Dispatchers.IO, capacity=5]        ahead   6, received 200
```

The rules are short:

- Two sizes add: 10 + 20 is 30.
- `buffer()` with no size gives way to a size: `buffer(10).buffer()` has 10 places.
- A policy that is not `SUSPEND` replaces all settings before it. `buffer(10).conflate()` is `conflate()`.
- `flowOn` uses the same channel. `flowOn(IO).buffer(5)` printed the same text as `buffer(5).flowOn(IO)`.
- An operator between two buffers stops the fusion. `buffer(10).map { it }.buffer(20)` gave 32: 10 + 1 + 20 + 1.

Here the picture of a belt breaks. Two real belts in sequence hold the plates of the two belts. Fused buffers are one belt, and a policy at the end changes the full belt.

One sentence in the documentation of `conflate` reads differently. For a size that is set before it, it says "the buffer size is unchanged". The run shows capacity 0 and two values for `buffer(10).conflate()`. So for 10 places that lose the oldest value, write one call: `buffer(10, DROP_OLDEST)`.

The text of `toString()` is a debug aid, and not an API. For a test, count the `emit` calls that return while the collector holds a value, as the lab does.

Next action: do the box below, and write the capacity and the count of each chain before you run the demo."""

def fused(wide):
    label = ("The number of emit calls that returned while the collector held value 1. buffer(10): 11. buffer(10).buffer(20): 31, one channel "
             "with 30 places. buffer(10), then map, then buffer(20): 32, two channels. buffer(10).buffer(): 11. buffer(5).flowOn(IO): 6.")
    rows = [("buffer(10)", 11, "11", "stone"), ("buffer(10).buffer(20)", 31, "31", "sky"),
            ("buffer(10).map { it }.buffer(20)", 32, "32", "mint"), ("buffer(10).buffer()", 11, "11", "sky"),
            ("buffer(5).flowOn(IO)", 6, "6", "sky")]
    return bars(rows, 32, label, accent=1, wide=wide)

FIG3 = figure("buffer(10).buffer(20) let 31 emit calls return: the two buffers are one channel with 30 places",
              "The number of `emit` calls that returned while the collector held the first of 200 values, in `Fusion`.",
              fused(True), fused(False),
              "From `Fusion` on the test Mac, the same counts in three runs. The row `buffer(10)` is from `AheadProbe`.")

# ------------------------------------------------------------------ part 5
K_LATEST = """readings.collectLatest { reading ->
    try {
        draw(reading)                                              // 300 ms
    } catch (e: CancellationException) {
        withContext(NonCancellable) { wipeHalfDrawn(reading) }     // 50 ms
        throw e
    }
}"""
J_LATEST = """// Java equivalent with Reactor: switchMap cancels the inner publisher, and a cancel is a signal
readings.switchMap(reading -> draw(reading)
        .doOnCancel(() -> log("cancelled " + reading)));           // nothing waits for a cleanup"""
K_JOIN = """flow.collect { value ->
    previousFlow?.apply {
        cancel(ChildCancelledException())
        join()                                    // wait for the old block, with its cleanup
    }
    previousFlow = launch(start = CoroutineStart.UNDISPATCHED) { collector.transform(value) }
}"""

S4 = """The screen on the oven door changes to `collectLatest`: a new reading cancels the drawing that is in work. A cancelled drawing must first wipe the number that is half drawn. The wipe takes 50 ms, and it runs in `withContext(NonCancellable)`, so a cancel does not stop it. Readings come each 100 ms, and a drawing takes 300 ms. When does the thermometer emit reading 3?

""" + pair(K_LATEST, J_LATEST) + """

Most persons say 300 ms. `LatestJoin` runs in virtual time, and it printed these lines in three runs:

```text
t=200 emit 2
t=200 cancelled 1 (ChildCancelledException)
t=250 cleanup of 1 finished
t=250 start 2
t=350 emit 3
```

Reading 3 came at 350 ms, and the last line of the run is `t=700 done 3`. The cause is in the source of `transformLatest`, the operator below `collectLatest` and `mapLatest`:

```kotlin solo
""" + K_JOIN + """
```

The `join()` waits until the old block is done, with its cleanup. This code runs in the `collect` of the upstream, so the `join()` is inside the `emit` of the thermometer. The thermometer cannot start its next `delay(100)` before the wipe is complete.

The demo takes the time of the wipe as an argument. With 0 ms, reading 3 came at 300 ms and the run ended at 600 ms. With 150 ms, reading 3 came at 450 ms and the run ended at 900 ms.

Reactor's `switchMap` does not wait. The Java twin runs in real time. Reading 3 came at 317 to 333 ms, and the run ended at 619 to 643 ms.

Two rules follow. Keep the code of a cancelled block short. And use these operators only for work that you can throw away. A drawing on a screen changes nothing else. A block that writes each reading into a log is different: a cancelled block does not complete its line. That flow gets `buffer()`.

**Use `collectLatest` only for work that you can throw away, and keep its cleanup short.**

Next action: do the box below, and write the time of `emit 3` and of `done 3` before you run the demo."""

FIG4 = figure("With a cleanup of 50 ms, the producer emitted value 3 at 350 ms and not at 300 ms: emit waits for the cleanup",
              "One run of `LatestJoin` on a time scale in milliseconds. The grey blocks 1 and 2 are cancelled, and the green block 3 completes.",
              timeline(True), timeline(False),
              "From `LatestJoin` in virtual time, the same in three runs on the test Mac. With a cleanup of 0 ms, value 3 came at 300 ms. With 150 ms, it came at 450 ms.")

# ------------------------------------------------------------------ part 6
K_CANCEL = """launch {
    flow { for (i in 1..100) emit(i) }
        .buffer()
        .collect { seen += it; if (it == 3) cancel() }    // cancels its own coroutine, and does not suspend
}.join()"""
J_CANCEL = """// Java equivalent with Reactor: a subscriber cancels its subscription at value 3
Flux.range(1, 100).onBackpressureBuffer().subscribe(new BaseSubscriber<Integer>() {
    @Override protected void hookOnSubscribe(Subscription s) { request(Long.MAX_VALUE); }
    @Override protected void hookOnNext(Integer value) { seen.add(value); if (value == 3) cancel(); }
});"""

S5 = """A collector cancels its own coroutine when it gets value 3. Its code only computes: it does not suspend. How many values does it get after the cancel?

""" + pair(K_CANCEL, J_CANCEL) + """

`CancelBehindBuffer` printed these rows, the same in three runs on the test Mac:

```text
flow { }                           got  3 values in all:  0 after the cancel at 3
flow { }.buffer(10)                got 12 values in all:  9 after the cancel at 3
flow { }.buffer()                  got 66 values in all: 63 after the cancel at 3
flow { }.buffer().cancellable()    got  3 values in all:  0 after the cancel at 3
```

A cancel is a mark on the job. Code sees the mark at a suspension point, or at a check that the code makes. A plain `flow { }` makes the check in each `emit`, as the lesson on the three checks showed. So the first row has 0.

Behind a buffer, a different loop feeds the collector: the loop that empties the channel. In the source, `emitAllImpl` calls `ensureActive()` one time, before its loop. While the channel has values, a `receive` does not suspend. So the values that are in the channel come to the collector, after its cancel.

There are two corrections. `cancellable()` after the buffer makes the check before each value: the fourth row has 0. A collector that suspends also sees the mark. The last block of the demo calls `yield()` after each value, and it got 0 values after the cancel.

So this problem is only for a collector that computes and does not suspend. A collector that calls `delay` or waits for a file sees the cancel at that call.

The Reactor twin got 0 values after the cancel in each of its three rows, with and with no `onBackpressureBuffer`.

This is also the limit of a buffer. It changes one stream between one producer and one collector. The lesson on `flatMap` and `combine` starts more than one flow at the same time.

Next action: do the box below, and write the count of each row before you run the demo."""

def after(wide):
    label = ("The number of values that a collector got after it cancelled its coroutine at value 3, with a collector that does not suspend. "
             "flow with no buffer: 0. buffer(10): 9. buffer(): 63. buffer() and cancellable(): 0. buffer() with a collector that calls yield: 0.")
    rows = [("flow { }", 0, "0", "stone"), ("buffer(10)", 9, "9", "sky"), ("buffer()", 63, "63", "sky"),
            ("buffer().cancellable()", 0, "0", "mint"), ("buffer(), with yield()", 0, "0", "mint")]
    return bars(rows, 63, label, accent=2, wide=wide)

FIG5 = figure("Behind buffer(), a collector that does not suspend got 63 more values after its cancel: with cancellable(), 0",
              "The number of values that came after the collector cancelled its coroutine at value 3, in `CancelBehindBuffer`.",
              after(True), after(False),
              "From `CancelBehindBuffer` on the test Mac, the same counts in three runs. The source flow emits 100 values.")

# ------------------------------------------------------------------ the record
SRC = "https://github.com/Kotlin/kotlinx.coroutines/blob/1.11.0/kotlinx-coroutines-core/"
DOC = "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/"
L = {
 "id": "flow-04",
 "format": 2,
 "title": "Buffering: buffer, conflate, collectLatest and fusion",
 "minutes": 70,
 "goal": "By the end, you can say how far a producer goes ahead behind a chain of `buffer` and `conflate`. You can say which values such a chain loses. You can say what `collectLatest` waits for, and select the operator for values that must not be lost.",
 "before": [
  {"id": "flow-03", "idea": "With a different dispatcher, `flowOn` runs the upstream in a second coroutine, with a channel of 64 places. The producer went 65 `emit` calls ahead."},
  {"id": "flow-01", "idea": "In a plain flow, `emit` is a call into the collector. It returns when the collector is done with the value."},
  {"id": "co-09", "idea": "A channel is a queue between coroutines: `send` waits if it is full, and `receive` waits if it is empty."}
 ],
 "warmup": {
  "q": "A cook sends 200 dumplings into `.buffer(10)`. The diner holds dumpling 1 and does not return. How many `emit` calls of the cook return?",
  "options": ["0: `emit` always waits for the collector", "10: one for each place in the buffer", "11", "200: the buffer lets the cook complete"],
  "answer": 2,
  "why": "`AheadProbe` printed 11 for `buffer(10)`, in each run on the test Mac. `buffer(10)` runs the cook in a second coroutine that sends into a channel with 10 places. Dumplings 2 to 11 are in the channel, and dumpling 1 is in the hands of the diner. Then the next `send` waits. The answer 0 is the count with no buffer."
 },
 "sections": [
  {"h": "`buffer(n)`: a second coroutine and a channel with n places", "body": S0, "figure": FIG0,
   "refs": [{"title": "buffer (kotlinx.coroutines API)", "url": DOC + "buffer.html", "kind": "docs"}],
   "try": {"title": "Count the emit calls that return", "minutes": 4,
    "steps": ["Read `AheadProbe.kt`. Write a number for each of the seven rows of the first block.",
              "Run the command of the box from the `labs` folder, and compare.",
              "Add `-Pargs=8` to the command. It sets `kotlinx.coroutines.channels.defaultBuffer` to 8. Find the row that changes.",
              "Run the Java twin. Write its four numbers first."],
    "code": demo("AheadProbe"),
    "expect": "The rows give 0, 1, 2, 11, 11, 65 and 200, and each row has `eaten: 200`. The last block gives 4 for `handMadeBuffer(3)`, and 8 for two of them in sequence. With `-Pargs=8`, only `buffer()` changes, to 9. The Java twin prints 1, 2, 11 and 65: a thread blocks where a coroutine suspends. The output was the same in three runs on the test Mac."}},
  {"h": "A full buffer has three policies: wait, lose the oldest value, or lose the new value", "body": S1, "figure": FIG1,
   "refs": [{"title": "BufferOverflow (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.channels/-buffer-overflow/", "kind": "docs"}],
   "try": {"title": "Send 200 readings to a stuck screen", "minutes": 4,
    "steps": ["Read `DropPolicies.kt`. For each of the first three rows, write the readings that the screen shows.",
              "Run the command of the box, and compare.",
              "Run the Reactor twin. Find the row that fails, and read its message."],
    "code": demo("DropPolicies"),
    "expect": "`buffer(10)` shows all 200 readings. `buffer(10, DROP_OLDEST)` shows 11: reading 1, and then 191 to 200. `buffer(10, DROP_LATEST)` shows 11: readings 1 to 11. The last row, `buffer(0, DROP_LATEST)`, shows `[1, 2]`.\n\nThe Reactor twin gives the same lists for the two policies. `onBackpressureDrop()` shows `[1]`. `onBackpressureBuffer(10)` shows 11 readings and prints `ERROR The receiver is overrun by more signals than expected (bounded queue...)`. The output was the same in three runs on the test Mac."}},
  {"h": "`conflate()` has one place, and `buffer(onBufferOverflow = DROP_OLDEST)` also has one", "body": S2, "figure": FIG2,
   "refs": [{"title": "conflate (kotlinx.coroutines API)", "url": DOC + "conflate.html", "kind": "docs"}],
   "try": {"title": "Find the buffer with one place", "minutes": 4,
    "steps": ["Read the first block of `Conflate.kt`. For each of the four rows, write the number of readings that the screen shows.",
              "Run the command of the box, and compare. Read the capacity in the last column.",
              "Read the second block: write the readings and the time for a drawing of 300 ms and of 50 ms.",
              "Run the Java twin."],
    "code": demo("Conflate"),
    "expect": "`conflate()`, `buffer(Channel.CONFLATED)` and `buffer(onBufferOverflow = DROP_OLDEST)` show `[1, 200]`. `buffer(64, DROP_OLDEST)` shows 65 readings: 1, and 137 to 200. The second block prints `[1, 3]` at 700 ms, and `[1, 2, 3]` at 350 ms. The output was the same in three runs on the test Mac.\n\nThe Java twin shows `[1, 200]`. Its times are real: `[1, 3]` after 713 to 726 ms, and `[1, 2, 3]` after 372 to 393 ms. Your times are different."}},
  {"h": "Buffers in sequence fuse into one channel", "body": S3, "figure": FIG3,
   "refs": [{"title": "ChannelFlow.kt at the tag 1.11.0: the function fuse (kotlinx.coroutines source)", "url": SRC + "common/src/flow/internal/ChannelFlow.kt", "kind": "read"}],
   "try": {"title": "Read the settings of the one channel", "minutes": 4,
    "steps": ["Read `Fusion.kt`. For each chain, write the capacity, the policy and the count of `emit` calls.",
              "Run the command of the box. The middle column is `toString()`, and the right column is the count.",
              "Find the row `buffer(10).buffer(5, DROP_LATEST)`, and say which settings stay.",
              "Compare the last row with the row `buffer(10).buffer(20)`."],
    "code": demo("Fusion", twin=False),
    "expect": "`buffer()` and `buffer().buffer()` show `capacity=-2` and 65. `buffer(10).buffer(20)` shows `capacity=30` and 31. `buffer(10).conflate()` shows `capacity=0, onBufferOverflow=DROP_OLDEST`, and the collector received 2 values. `conflate().buffer(10)` received 11. The two rows with `flowOn(IO)` show `context=Dispatchers.IO, capacity=5` and 6.\n\n`buffer(10).buffer(5, DROP_LATEST)` shows `capacity=5, onBufferOverflow=DROP_LATEST`, and the collector received 6 values. The last row, with a `map` between the two buffers, shows `capacity=20` and 32. The output was the same in three runs on the test Mac."}},
  {"h": "`collectLatest` cancels the old block, and then waits for its cleanup", "body": S4, "figure": FIG4,
   "refs": [{"title": "collectLatest (kotlinx.coroutines API)", "url": DOC + "collect-latest.html", "kind": "docs"}],
   "try": {"title": "Measure the wipe", "minutes": 4,
    "steps": ["Read `LatestJoin.kt`. It runs in virtual time. Write the time of `emit 3` and of `done 3`.",
              "Run the command of the box, and compare.",
              "Add `-Pargs=150` to the command: a wipe of 150 ms. Write the two times first, and then run it.",
              "Run the Java twin with `switchMap`. Its times are real."],
    "code": demo("LatestJoin"),
    "expect": "With 50 ms, `emit 3` is at 350 and `done 3` at 700. With `-Pargs=150`, reading 2 starts at 350, `emit 3` is at 450, and `done 3` at 900. With `-Pargs=0`, the times are 300 and 600. The output was the same in three runs on the test Mac.\n\nThe Java twin prints `emit 3` at 317 to 333 ms and `done 3` at 619 to 643 ms. It has no line for a cleanup. Your times are different."}},
  {"h": "After a cancel, a collector that does not suspend still gets the values in the buffer", "body": S5, "figure": FIG5,
   "refs": [{"title": "cancellable (kotlinx.coroutines API)", "url": DOC + "cancellable.html", "kind": "docs"}],
   "try": {"title": "Cancel behind a buffer", "minutes": 3,
    "steps": ["Read `CancelBehindBuffer.kt`. For each of the five rows, write the number of values after the cancel.",
              "Run the command of the box, and compare.",
              "Run the Reactor twin."],
    "code": demo("CancelBehindBuffer"),
    "expect": "The rows give 0, 9, 63 and 0 values after the cancel. The row with `yield()` gives 0. The Reactor twin gives 0 in each of its three rows. The output was the same in three runs on the test Mac."}}
 ],
 "analogy": "At a family lunch, a cook makes dumplings, one at a time, and a diner eats them at the table. With no belt, the cook brings each dumpling to the table and waits there. Now put a belt with 10 places between the stove and the table. The cook puts each dumpling on the belt and goes back to the stove. When the phone of the diner rings, the cook still makes 10 more dumplings.\n\nA full belt has three rules. The cook waits for a free place. Or the oldest dumpling on the belt goes in the bin. Or the new dumpling goes in the bin.\n\nThe picture breaks in one place. Two real belts in sequence are two belts. Two buffers in sequence are one belt, with the sum of the places.",
 "in_your_world": "You meet this where a fast source feeds a slow consumer. Examples are rows from a database into a slow HTTP call, and sensor readings into a screen. Find each `buffer`, `conflate`, `collectLatest` and `mapLatest` in your code. For each one, ask what one lost value costs. A progress value or a position can use `conflate()`. A payment, a row or a message must not be lost, so it gets `buffer(n)` with the default policy.\n\nAlso look for a `buffer` call with a policy and no capacity. It has one place.",
 "mistake": "The usual mistake is `buffer(onBufferOverflow = BufferOverflow.DROP_OLDEST)`, written to keep the newest 64 values. With no capacity and a policy that is not `SUSPEND`, the channel has one place. In `Conflate`, the collector got 2 of 200 values with that line: value 1 and value 200. With `buffer(64, DROP_OLDEST)`, it got 65. Write the capacity in each `buffer` call that has a policy.",
 "compare": {
  "title": "The same policies in Kotlin Flow and in Reactor",
  "java": {"title": "Reactor (DropPoliciesJava.java, shortened)", "src": "readings.onBackpressureLatest();                           // [1, 200]\nreadings.onBackpressureBuffer(10, r -> {},\n        BufferOverflowStrategy.DROP_OLDEST);               // [1, 191 ... 200]\nreadings.onBackpressureBuffer(10, r -> {},\n        BufferOverflowStrategy.DROP_LATEST);               // [1 ... 11]\nreadings.onBackpressureDrop();                             // [1]\nreadings.onBackpressureBuffer(10);                         // [1 ... 11], and then an error"},
  "kotlin": {"title": "Kotlin Flow (DropPolicies.kt, shortened)", "src": "readings.conflate()                                        // [1, 200]\nreadings.buffer(10, BufferOverflow.DROP_OLDEST)            // [1, 191 ... 200]\nreadings.buffer(10, BufferOverflow.DROP_LATEST)            // [1 ... 11]\nreadings.buffer(0, BufferOverflow.DROP_LATEST)             // [1, 2]\nreadings.buffer(10)                                        // all 200: the producer waits"},
  "note": "The two libraries have the same policies, and the demos gave the same lists for them. The last row is the difference. A full Reactor buffer with no strategy failed with `The receiver is overrun by more signals than expected`. A full Flow buffer with `SUSPEND` made the producer wait, and the collector got all 200 values.\n\nThe cause is the model. In Reactor, the subscriber sends a number upstream with `request(n)`, and a source can ignore it. In a cold flow, `emit` does not return before the collector is ready. A flow can lose a value only where an operator puts a channel between two coroutines.\n\nTwo more differences are in this lesson. Flow buffers in sequence fuse into one channel. And `collectLatest` waits for the cleanup of the cancelled block, where `switchMap` does not. Reading 3 came at 350 ms in Flow, and at 317 to 333 ms in Reactor."
 },
 "worked": {
  "title": "Select the buffer for three kitchen flows",
  "steps": [
   {"say": "The oven screen shows the temperature. Readings come each 100 ms, and a drawing takes 300 ms. Only the newest reading is of use, and a drawing that started can complete. That is `conflate()`. `Pipelines` printed `[1, 3]`, done at 700 ms. With plain `map`, it printed all three at 1,200 ms.",
    "code": "val shown: Flow<Shown> = readings\n    .conflate()                       // 1. one place: a busy screen gets the newest reading next\n    .map { screen.draw(it) }          // 2. runs below the place, in the coroutine of the collector", "lang": "kotlin",
    "alt_code": "// Java equivalent with Reactor: the prefetch of concatMap must be 0\nFlux<Shown> shown = readings\n        .onBackpressureLatest()           // 1. keeps the newest reading\n        .concatMap(screen::draw, 0);      // 2. asks for one reading when a drawing is done", "alt_lang": "java"},
   {"say": "Check the Reactor twin with a run. In `PipelinesJava`, a prefetch of 0 showed `[1, 3]` after 719 to 725 ms. A prefetch of 1 showed `[1, 2, 3]` after 1,017 to 1,022 ms: `concatMap` asked for reading 2 while drawing 1 ran.",
    "code": "pipeline(\"conflate().map { draw(it) }\") { f -> f.conflate().map { draw(it) } }\n// showed [1, 3]     done at  700 ms", "lang": "kotlin",
    "alt_code": "pipeline(\"onBackpressureLatest().concatMap(draw, 1)\", f -> f.onBackpressureLatest().concatMap(PipelinesJava::draw, 1), true);\n// showed [1, 2, 3]  done at 1022 ms\npipeline(\"onBackpressureLatest().concatMap(draw, 0)\", f -> f.onBackpressureLatest().concatMap(PipelinesJava::draw, 0), true);\n// showed [1, 3]     done at  719 ms", "alt_lang": "java"},
   {"say": "The kitchen scale has a display, and a person adds flour. An old drawing must stop at once, and a drawing has no side effect. Cancel it with `mapLatest`. `Pipelines` printed `[3]`, done at 600 ms. Reactor's `switchMap` printed `[3]` after 626 to 638 ms.",
    "code": "@OptIn(ExperimentalCoroutinesApi::class)   // mapLatest is experimental in 1.11.0\nval display: Flow<Shown> = weights\n    .mapLatest { grams -> scaleScreen.draw(grams) }   // a new weight cancels the old drawing", "lang": "kotlin",
    "alt_code": "// Java equivalent with Reactor: switchMap cancels the inner drawing when a new weight comes\nFlux<Shown> display = weights\n        .switchMap(scaleScreen::draw);", "alt_lang": "java"},
   {"say": "The plates for the table: no plate can be lost, and the memory must have a limit. The default policy does the two. With 64 places, the cook goes 65 plates ahead, and then waits. `buffer(0)` and `buffer()` each printed all three readings at 1,000 ms.",
    "code": "cook.plates()\n    .buffer(64)                       // SUSPEND: a full buffer makes the cook wait\n    .collect { diner.eat(it) }        // no plate is lost, and 64 plates wait at most", "lang": "kotlin",
    "alt_code": "// Java equivalent: a queue with 64 places between the cook thread and the diner\nBlockingQueue<Plate> queue = new ArrayBlockingQueue<>(64);\nThread.ofVirtual().start(() -> cook.plates().forEach(p -> put(queue, p)));   // blocks when the queue is full\nwhile (true) diner.eat(queue.take());", "alt_lang": "java"},
   {"say": "Review the version of a helper, written to keep the newest 64 plates. It keeps one. In `Conflate`, this line gave the collector values 1 and 200. Replace it with the step before. Run the demo with `./gradlew :flows:demo -Pmain=workbench.flows.l04.PipelinesKt`.",
    "code": "cook.plates()\n    .buffer(onBufferOverflow = BufferOverflow.DROP_OLDEST)   // no capacity and a drop policy: ONE place\n    .collect { diner.eat(it) }", "lang": "kotlin",
    "alt_code": "// Java equivalent of the bug with Reactor: only the newest plate stays\ncook.platesFlux()\n        .onBackpressureLatest()                                // [1, 200] in DropPoliciesJava\n        .subscribe(diner);", "alt_lang": "java"}
  ]
 },
 "lab": {
  "title": "Write a buffer by hand, then buffer the readings and the plates",
  "minutes": 14,
  "files": [f"{lab}/main/{P}/Shelf.kt", f"{lab}/main/{P}/Buffering.kt", f"{lab}/main/{P}/Model.kt"],
  "run": "./gradlew :flows:test --tests 'workbench.flows.l04.*'",
  "steps": [
   "Run the tests: all 11 fail. Read the test names in `BufferingTest`. Each time is in virtual milliseconds.",
   "In `Shelf.kt`, write `shelf(capacity)` with no call to `buffer()`. Run the tests: on the test Mac, 6 failed.",
   "In `Buffering.kt`, write `everyReading`, `latestReading` and `cancelStale`. Run the tests: 2 fail, both for `towardsTable`.",
   "Correct `towardsTable`. One failure shows `[1, 200]`, and the other shows `expected: 65 but was: 200`.",
   "Run the tests two times."
  ],
  "hints": [
   "`shelf` is `flow { coroutineScope { ... } }` with a `Channel<T>(capacity)`. A `launch` collects the upstream and calls `send`. A `for` loop on the channel calls `emit`, outside the `launch`.",
   "A `for` loop on a channel ends when the channel is closed. Close the channel in a `finally` block, after the `collect` of the upstream.",
   "Each of the three functions for readings is one operator, and one `map` at most. `mapLatest` needs `@OptIn(ExperimentalCoroutinesApi::class)`. For `towardsTable`, keep the default policy and write the number of places."
  ],
  "done_when": "All 11 tests in `BufferingTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write buffer(n) from memory",
  "minutes": 5,
  "prompt": "Close this page and the lab. Write `fun <T> Flow<T>.myBuffer(n: Int): Flow<T>` with `flow { }`, `coroutineScope`, a `Channel` and `launch`. Then answer with no run. Behind `myBuffer(3)`, how many `emit` calls return while the collector holds its first value? And behind `myBuffer(3).myBuffer(3)`, which has no fusion?",
  "answer": {"lang": "kotlin", "src": "fun <T> Flow<T>.myBuffer(n: Int): Flow<T> = flow {\n    coroutineScope {\n        val places = Channel<T>(n)\n        launch {                               // coroutine 2 runs the upstream\n            try {\n                collect { places.send(it) }    // send waits only if each place is full\n            } finally {\n                places.close()                 // lets the loop below end\n            }\n        }\n        for (value in places) emit(value)      // the coroutine of the collector gives each value on\n    }\n}\n// myBuffer(3): 4 emit calls return. myBuffer(3).myBuffer(3): 8, which is 3 + 1 + 3 + 1.\n// AheadProbe printed 4 and 8 for handMadeBuffer(3) and for two of them in sequence.",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "static <T> void myBuffer(List<T> upstream, int n, Consumer<T> downstream) throws InterruptedException {\n    BlockingQueue<T> places = n == 0 ? new SynchronousQueue<>() : new ArrayBlockingQueue<>(n);\n    Thread producer = Thread.ofVirtual().start(() -> upstream.forEach(v -> put(places, v)));   // thread 2 runs the upstream\n    for (int i = 0; i < upstream.size(); i++) downstream.accept(places.take());              // the caller thread gives each value on\n    producer.join();\n}\n// With 3 places, 4 put calls return while the consumer holds the first value."}}
 },
 "recap": [
  "`buffer(n)` runs the upstream in a second coroutine, with a channel of n places. The producer went n + 1 values ahead: 1, 11 and 65 for `buffer(0)`, `buffer(10)` and `buffer()`.",
  "A full buffer waits with `SUSPEND`. With `DROP_OLDEST` and `DROP_LATEST` it does not wait, and it loses values: the screen showed 11 of 200 readings.",
  "`conflate()` has one place. `buffer(onBufferOverflow = DROP_OLDEST)` with no capacity also has one place: 2 of 200 values.",
  "Buffers in sequence fuse into one channel. Two sizes add, and a policy that is not `SUSPEND` replaces the settings before it.",
  "`collectLatest` cancels the old block and waits for its cleanup, inside the `emit` of the producer: value 3 came at 350 ms.",
  "After a cancel, a collector that does not suspend got the 63 values in the buffer. `cancellable()` after the buffer made it 0."
 ],
 "quiz": [
  {"q": "A chain is `buffer(10).buffer(20)` with the default policy. The collector holds its first value. How many `emit` calls of the producer return?",
   "options": ["21: the second buffer sets the size", "32: two coroutines, and each holds one value", "31", "11: the producer sees only the first buffer"],
   "answer": 2,
   "why": "`Fusion` printed `capacity=30` and 31 for this chain. Two buffers in sequence fuse into one channel, and two sizes add. One channel has one more coroutine, so the count is 30 + 1. The answer 32 is the count with a `map` between the two buffers: two channels."},
  {"q": "A helper puts `buffer(onBufferOverflow = BufferOverflow.DROP_OLDEST)` between the cook and the table, to keep the newest 64 plates. The diner holds plate 1 while 200 plates are made. How many plates come to the table?",
   "options": ["All 200", "Plate 1 and the newest 64", "64", "2: plate 1 and plate 200"],
   "answer": 3,
   "why": "`Conflate` printed `[1, 200]` for this line. With no capacity and a policy that is not `SUSPEND`, the channel has one place, as `conflate()` has. `buffer(64, DROP_OLDEST)` gave 65 values. For plates, no policy that loses values is correct: use `buffer(64)`."},
  {"q": "Readings come each 100 ms into `collectLatest`. A drawing takes 300 ms, and a cancelled drawing runs a cleanup of 50 ms in `withContext(NonCancellable)`. When does the producer emit reading 3?",
   "options": ["300 ms", "350 ms", "400 ms", "Never: `collectLatest` stops the producer"],
   "answer": 1,
   "why": "`LatestJoin` printed `t=350 emit 3`. The operator cancels the old block and then calls `join()`, inside the `emit` of the producer. Reading 2 at 200 ms waits 50 ms for the cleanup of block 1, so the next `delay(100)` starts at 250 ms. The answer 300 is the time with a cleanup of 0 ms."},
  {"q": "A collector only computes. It reads `flow { for (i in 1..100) emit(i) }.buffer()` and cancels its own coroutine at value 3. It gets 66 values. Which change makes it 3?",
   "options": ["`.cancellable()` after `buffer()`", "`.cancellable()` before `buffer()`", "`(1..100).asFlow()` in place of `flow { }`", "`buffer(10)` in place of `buffer()`"],
   "answer": 0,
   "why": "`CancelBehindBuffer` printed 3 values in all for `buffer().cancellable()`, and 66 for `buffer()`. The loop that empties the channel checks for a cancel one time, before the loop. `cancellable()` after the buffer checks before each value. With `buffer(10)`, the collector still got 12 values."},
  {"q": "The lesson on context and threads measured `flowOn(io)`: the producer went 65 `emit` calls ahead of a collector on `main`. How far ahead does it go with `buffer(5).flowOn(Dispatchers.IO)`?",
   "options": ["71: 5 + 1 for the buffer, and 64 + 1 for `flowOn`", "65: `flowOn` sets the size", "6: the two operators are one channel with 5 places", "5: a buffer with `flowOn` has no value in the collector"],
   "answer": 2,
   "why": "`Fusion` printed `ChannelFlowOperatorImpl[context=Dispatchers.IO, capacity=5]` and 6 for this chain. `flowOn` and `buffer` fuse into one channel. The 64 places of `flowOn` are a default, and a default gives way to a size that you write. The count is 5 + 1.",
   "from": "flow-03"}
 ],
 "flashcards": [
  {"front": "With the default policy, how many `emit` calls return behind `buffer(n)` while the collector holds its first value?", "back": "n + 1: n values wait in the channel, and one is in the collector."},
  {"front": "What does `buffer(0)` build, and how far ahead is the producer?", "back": "A second coroutine and a rendezvous: `send` waits for `receive`. One `emit` returns."},
  {"front": "How many places does `buffer(onBufferOverflow = BufferOverflow.DROP_OLDEST)` have?", "back": "One. With no capacity and a drop policy, the channel has one place, as `conflate()` has. Write `buffer(64, DROP_OLDEST)` for 64."},
  {"front": "What is `buffer(10).conflate()`? And `conflate().buffer(10)`?", "back": "The first is `conflate()`: a drop policy replaces the buffers before it. The second is one channel with 10 places that loses the oldest value."},
  {"front": "What does `buffer(10).buffer(20)` build?", "back": "One channel with 30 places. The producer goes 31 values ahead."},
  {"front": "In `collectLatest`, what occurs with the old block when a new value comes?", "back": "It is cancelled with `ChildCancelledException`, and the operator waits for it with `join()`. The `emit` of the producer also waits."},
  {"front": "A Flow `buffer(10)` is full. A Reactor `onBackpressureBuffer(10)` is full. What does each do?", "back": "Flow suspends the producer. Reactor fails: `The receiver is overrun by more signals than expected`."}
 ],
 "terms": [
  {"term": "buffer", "plain": "An operator that runs all code above it in a second coroutine, with a channel between that coroutine and the collector. In the kitchen, the belt."},
  {"term": "Capacity", "plain": "The number of values that can wait in the channel. With `SUSPEND`, the producer goes capacity + 1 values ahead."},
  {"term": "Overflow policy", "plain": "What a full buffer does with a new value: `SUSPEND` makes the sender wait, `DROP_OLDEST` loses the oldest value, and `DROP_LATEST` loses the new value."},
  {"term": "Conflation", "plain": "To keep only the newest value that waits. `conflate()` is a buffer with one place that loses the oldest value."},
  {"term": "Rendezvous", "plain": "A channel with no place. A `send` waits until a `receive` takes the value."},
  {"term": "Fusion", "plain": "Channel operators in sequence become one channel with one set of settings."},
  {"term": "ChildCancelledException", "plain": "The exception that `collectLatest` and `mapLatest` use to cancel the block of the value before."}
 ],
 "explain_back": {
  "prompt": "A friend asks why the plates for the table use `buffer(64)` and the oven screen uses `conflate()`. The friend thinks that `buffer(onBufferOverflow = DROP_OLDEST)` is good for the two. Answer with the numbers of this lesson.",
  "answer": "A buffer runs the upstream in a second coroutine, with a channel between it and the collector. With `buffer(64)` and the default policy `SUSPEND`, the cook goes 65 plates ahead of a diner who holds a plate: 64 in the channel and one with the diner. Then `send` waits. The memory has a limit and no plate is lost. That is correct for plates. The oven screen is different: an old temperature has no use when a newer one is there. `conflate()` has one place, and a new reading replaces the reading that waits. A drawing that started still completes. `buffer(onBufferOverflow = DROP_OLDEST)` reads as the newest 64 values, but with no capacity the channel has one place. In the demo, the collector got 2 of 200 values with it. For plates that is wrong, and for the screen `conflate()` says the same more clearly."
 },
 "deeper": {
  "minutes": 8,
  "body": "The class of `buffer`, `conflate` and `flowOn` is `ChannelFlowOperatorImpl`. Its function `fuse` is in [`ChannelFlow.kt`](" + SRC + "common/src/flow/internal/ChannelFlow.kt). The new context is `context + this.context`, so for each key the setting nearest to the source stays. That is why the first of two `flowOn` calls sets the dispatcher.\n\nIf the new policy is not `SUSPEND`, the capacity and the policy of the new call replace the old ones. If not, the capacities combine: `BUFFERED` gives way to a size, and two sizes add. A sum that is too large for an `Int` becomes `UNLIMITED`.\n\n`buffer` checks its arguments with `require`, in [`Context.kt`](" + SRC + "common/src/flow/operators/Context.kt). It refuses a negative size that is not `BUFFERED` or `CONFLATED`. It also refuses `CONFLATED` with a policy: \"CONFLATED capacity cannot be used with non-default onBufferOverflow\". No demo of this lesson runs these two cases.\n\n`mapLatest` is also a channel flow. Its class has `Channel.BUFFERED` as the default capacity, and its documentation says that the operator is \"buffered by default\". A `buffer` call directly after it changes the size of that channel. `collectLatest` puts `buffer(0)` after it.\n\nThe documentation of `conflate` has a sentence on `StateFlow`. A `StateFlow` already behaves as if `conflate` is applied, so a `conflate()` call on it has no effect. The lesson on `StateFlow` and `SharedFlow` opens that.\n\nThe rule for `BUFFERED` with a drop policy is in the factory function of [`Channel.kt`](" + SRC + "common/src/channels/Channel.kt). The branch for `BUFFERED` builds a channel with the default capacity only for `SUSPEND`. For a different policy, it builds a `ConflatedBufferedChannel` with a capacity of 1."
 },
 "sources": [
  {"title": "buffer (kotlinx.coroutines API)", "url": DOC + "buffer.html"},
  {"title": "conflate (kotlinx.coroutines API)", "url": DOC + "conflate.html"},
  {"title": "collectLatest (kotlinx.coroutines API)", "url": DOC + "collect-latest.html"},
  {"title": "ChannelFlow.kt at the tag 1.11.0 (kotlinx.coroutines source)", "url": SRC + "common/src/flow/internal/ChannelFlow.kt"},
  {"title": "Flux.java in reactor-core 3.8 (onBackpressureBuffer, onBackpressureLatest)", "url": "https://github.com/reactor/reactor-core/blob/3.8.x/reactor-core/src/main/java/reactor/core/publisher/Flux.java"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/flow04_stage.py)
from flow04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/flow-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
