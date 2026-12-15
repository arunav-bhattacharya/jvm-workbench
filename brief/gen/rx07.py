"""Lesson rx-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/rx07.py

Each number and each output in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5, Reactor 3.8.8). The runs are listed in brief/retrofit/rx-07.md.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, tw

lab = "labs/reactive/src"
P = "java/workbench/reactive/l07"
K = "kotlin/workbench/reactive/l07"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :reactive:demo -Pmain=workbench.reactive.l07.{name}"
def kt(name):
    """The Kotlin twin of a Java demo: Foo.kt with a top-level main, class FooKt."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{K}/{name}.kt"),
            "run": demo(f"{name}Kt"), "file": f"{lab}/demo/{K}/{name}.kt"}
def jv(name):
    return {"lang": "java", "title": f"{name}.java", "src": read(f"{lab}/demo/{P}/{name}.java"),
            "run": demo(name), "file": f"{lab}/demo/{P}/{name}.java", "alt": kt(name)}
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def cut(name, ext, first, last):
    """The lines of a demo file from the line that starts with `first` to the line `last`, with no indent."""
    src = read(f"{lab}/demo/{P if ext == 'java' else K}/{name}.{ext}")
    a = src.index(first)
    a = src.rfind("\n", 0, a) + 1
    b = src.index(last, a) + len(last)
    return textwrap.dedent(src[a:b])

# One helper that the kit (fig2.py) does not have: rows of cards, one row for each chain.
def tgrid(wide, rows, label, cw, left=200, heads=None):
    """rows: (name, [(text, sub, hue)]). cw: (card width of the wide drawing, of the phone drawing).
    left: where the cards of the wide drawing start. A text can be a pair: (wide text, phone text)."""
    pick = lambda t: (t[0] if wide else t[1]) if isinstance(t, tuple) else t
    n = len(rows)
    if wide:
        w, gap, top = cw[0], 12, (24 if heads else 8)
        s = Svg(700, top + n * 54, label)
        for j, h in enumerate(heads or []):
            s.text(left + j * (w + gap) + w / 2, 15, h, "cap mute")
        for i, (name, cards) in enumerate(rows):
            y = top + i * 54
            s.text(10, y + 26.5, name, "lbl", "start")
            for j, (text, sub, hue) in enumerate(cards):
                s.card(left + j * (w + gap), y, w, 44, pick(text), hue, sub=pick(sub))
        return s.svg()
    w, gap = cw[1], 6
    s = Svg(340, 6 + n * 72, label)
    for i, (name, cards) in enumerate(rows):
        y = 6 + i * 72
        s.text(10, y + 14, name, "lbl", "start")
        for j, (text, sub, hue) in enumerate(cards):
            s.card(10 + j * (w + gap), y + 22, w, 42, pick(text), hue, sub=pick(sub))
    return s.svg()

# ------------------------------------------------------------------ part 1
J_BASE = """Flux.range(1, 4)
        .doOnRequest(n -> System.out.println("   request(" + n + ")"))
        .subscribe(new BaseSubscriber<Integer>() {
            @Override
            protected void hookOnSubscribe(Subscription s) {
                request(2);                                   // the first request
            }

            @Override
            protected void hookOnNext(Integer item) {
                System.out.println("   got " + item);
                request(1);                                   // one more after each item
            }
        });"""
K_BASE = """Flux.range(1, 4)
    .doOnRequest { n -> println("   request($n)") }
    .subscribe(object : BaseSubscriber<Int>() {
        override fun hookOnSubscribe(s: Subscription) {
            request(2)                                        // the first request
        }

        override fun hookOnNext(item: Int) {
            println("   got $item")
            request(1)                                        // one more after each item
        }
    })"""
for _ext, _line in (("java", "protected void hookOnNext(Integer item) {"), ("java", ".doOnRequest(n -> System.out.println(\"   request(\" + n + \")\"))"),
                    ("kt", "override fun hookOnNext(item: Int) {"), ("kt", ".doOnRequest { n -> println(\"   request($n)\") }")):
    assert _line in read(f"{lab}/demo/{P if _ext == 'java' else K}/DemandDemo.{_ext}"), _line

S0 = """Read the requests of a chain before you change it. `request(n)` is a number that goes up the chain, from the subscriber to the source, and each operator on the way can change it.

With `request(n)`, a subscriber tells its publisher how many items it can take, and the publisher sends at most that number. In most code, you do not write the requests. `subscribe(consumer)`, `block()` and `blockLast()` ask for `Long.MAX_VALUE` items, and Reactive Streams reads that number as "no limit".

`doOnRequest` is an operator that runs your code for each request that passes it. `DemandDemo` puts it on the line after the source, in six chains with one operator each. On the test Mac, it printed:

```text
2. blockLast() alone     the source saw [9223372036854775807]
3. take(3)               the source saw [3]
4. limitRate(10)         the source saw [10, 8, 8, 8, 8, 8]
5. publishOn(single())   the source saw [256, 192, 192, 192]
6. flatMap(call, 4)      the source saw [4, 1, 1, 1, 1]
7. concatMap(call)       the source saw [1, 1, 1, 1]
```

Read three patterns from these lines:

- `take(3)` needs 3 items, so it asks for 3.
- `limitRate` and `publishOn` hold a queue. They ask for one batch, and they ask again when 75% of the batch is gone: 10 and then 8, 256 and then 192.
- `flatMap(call, 4)` asks for 4 items, and then for 1 more each time a call ends. `concatMap` asks for 1 item at a time.

To write the requests in your own code, extend `BaseSubscriber`:

""" + pair(J_BASE, K_BASE) + """

Run 1 of the demo is this chain. It printed `request(2)`, `got 1`, `request(1)`, `got 2` and `request(1)`. Items 3 and 4 gave the same two lines.

A source that obeys the requests makes fewer items when no one asks. `Flux.range` is such a source. Then backpressure works from the subscriber to the source, and you write no code for it.

Next action: run the box below, and write the requests of each of the six chains before you read the output."""

L0 = ("The chain of three parts, with arrows that go up to the source. blockLast() asks for all items with no limit. limitRate(10) changes "
      "the request. The source sees a request for 10 items and then five requests for 8 items.")
def upward(wide):
    """The source, limitRate(10) and blockLast(), in the order of the code. The requests go up, to the source."""
    cards = (("The source sees", "10, 8, 8, 8, 8, 8", "peach"), ("limitRate(10)", "changes the request", "acc"), ("blockLast()", "asks for all items", "sky"))
    if wide:
        s = Svg(700, 84, L0)
        for i, (t, sub, hue) in enumerate(cards):
            s.card(10 + i * 260, 14, 160, 56, t, hue, sub=sub)
        s.line(265, 42, 175, 42, "ln", True).line(525, 42, 435, 42, "ln", True)
        s.text(220, 32, "10, then 8", "cap").text(480, 32, "no limit", "cap")
        return s.svg()
    s = Svg(340, 252, L0)
    for i, (t, sub, hue) in enumerate(cards):
        s.card(10, 4 + i * 96, 320, 52, t, hue, sub=sub)
    s.line(170, 96, 170, 61, "ln", True).line(170, 192, 170, 157, "ln", True)
    s.text(186, 83, "10, then 8", "lbl", "start").text(186, 179, "no limit", "lbl", "start")
    return s.svg()
FIG0 = figure("The subscriber asked for no limit, and limitRate(10) changed the request to 10 and then 8",
              "Chain 4 of `DemandDemo`, in the order of the code. Each arrow is a request, and it goes up to the source.",
              upward(True), upward(False),
              "`DemandDemo` on the test Mac, with Reactor 3.8.8. The request with no limit is the number 9223372036854775807, `Long.MAX_VALUE`. Three runs in Java and one run in Kotlin printed the same lines.")

# ------------------------------------------------------------------ part 2
J_REPORT = """Flux<OrderRow> report = orderBook.rows(day)
        .limitRate(100)                    // the database gets a request for 100 rows, and then for 75
        .concatMap(archive::store);"""
K_REPORT = """val report: Flux<OrderRow> = orderBook.rows(day)
    .limitRate(100)                        // the database gets a request for 100 rows, and then for 75
    .concatMap(archive::store)"""

S1 = """Put `limitRate(n)` between a subscriber that asks for all items and a source that must get small requests. The subscriber still gets each item.

The night report of the bakery reads the order rows of one day from a database. The reader of the rows obeys the request: it fetches as many rows as the request says. A `blockLast()` or a `count()` at the end sends a request with no limit, so the reader fetches the full table at one time.

`LimitRateDemo` counts 1,000 rows in four ways. On the test Mac, it printed:

```text
1. no limitRate        1000 rows arrived,  1 requests, the largest: 9223372036854775807
                       the first requests: [9223372036854775807]
2. limitRate(100)      1000 rows arrived, 14 requests, the largest: 100
                       the first requests: [100, 75, 75, 75, 75]
3. limitRate(100, 0)   1000 rows arrived, 11 requests, the largest: 100
                       the first requests: [100, 100, 100, 100, 100]
4. take(100)            100 rows arrived,  1 requests, the largest: 100
                       the first requests: [100]
```

`limitRate(100)` asks for 100 rows. After 75 of them, it asks for 75 more. All 1,000 rows arrived, in 14 requests. `take(100)` also asks for 100 rows, but it ends the stream after them.

In the report, the operator goes on the line after the source:

""" + pair(J_REPORT, K_REPORT) + """

In a scratch run, the source of a chain with `limitRate(100)` and `concatMap` got the requests 100, 75, 75, 75, 75 and 75.

What does the second argument do? With `limitRate(100, 0)`, the operator asks for the next 100 rows only after all 100 rows of a batch arrived. That form fits a service that answers in pages of a fixed size.

The operator has two limits:

- It counts items and not time. It is not a limit of calls for each second.
- It cannot help with a source that does not obey requests. A source of that kind needs a loss policy.

Next action: run the box below, and write the number of requests of each of the four runs before you read the output."""

L1 = ("Four ways to count 1,000 rows. With no limitRate: 1 request with no limit, and 1,000 rows arrived. With limitRate(100): 14 requests, "
      "100 and then 75, and 1,000 rows arrived. With limitRate(100, 0): 11 requests of 100, and 1,000 rows arrived. "
      "With take(100): 1 request of 100, and 100 rows arrived.")
ROWS1 = [("No limitRate", [("1 request", "no limit", "stone"), ("1,000 rows", None, "mint")]),
         ("limitRate(100)", [("14 requests", "100, and then 75", "acc"), ("1,000 rows", None, "mint")]),
         ("limitRate(100, 0)", [("11 requests", "100 each", "sky"), ("1,000 rows", None, "mint")]),
         ("take(100)", [("1 request", "100", "sky"), ("100 rows", None, "stone")])]
FIG1 = figure("limitRate(100) asked for 1,000 rows in 14 requests, and no request was larger than 100",
              "One row for each run of `LimitRateDemo`. The first card is what the source saw, and the second card is what arrived.",
              tgrid(True, ROWS1, L1, (240, 157), heads=("requests to the source", "rows that arrived")), tgrid(False, ROWS1, L1, (240, 157)),
              "`LimitRateDemo` on the test Mac, for a source of 1,000 rows. Three runs in Java and one run in Kotlin printed the same lines.")

# ------------------------------------------------------------------ part 3 (the video is on this part)
S2 = """Choose what to lose when a source cannot slow down. An `onBackpressure` operator does not slow the source. It decides what happens to the items that no one asked for.

The oven of the bakery has a thermometer that sends a reading each millisecond. `Flux.interval(Duration.ofMillis(1))` is the stand-in: it sends a number each millisecond and does not wait for a request. A screen asks for one reading at a time and needs 10 ms to draw it. With no operator between the two, `OverflowDemo` printed on the test Mac:

```text
1. no operator               thermometer at reading   0, screen got [0]
                              then the error: Could not emit tick 1 due to lack of requests (interval doesn't support small downstream requests that replenish slower than the ticks)
```

Reading 1 arrived before a request, and the stream failed. Each `onBackpressure` operator asks the source for all items, so the source does not fail. Then it applies one policy to each item that the screen did not ask for:

- `onBackpressureBuffer(10)` keeps 10 readings. When one more arrives, it cancels the source and sends an error after the readings that it kept.
- `onBackpressureDrop(onDropped)` throws the reading away and calls `onDropped`.
- `onBackpressureLatest()` keeps only the newest reading.
- `onBackpressureError()` sends an error at the first such reading.

```text
2. onBackpressureBuffer(10)  thermometer at reading  11, screen got [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
                              then the error: The receiver is overrun by more signals than expected (bounded queue...)
3. onBackpressureDrop        thermometer at reading 277, screen got [0, 11, 26, 42, 58, 69, 80, 96, 107, 122, 137, 153, 166, 182, 198, 213, 224, 237, 248, 264]
                              (258 readings dropped)
4. onBackpressureLatest      thermometer at reading 263, screen got [0, 15, 26, 38, 53, 63, 75, 89, 101, 111, 126, 140, 152, 167, 182, 193, 207, 222, 235, 250]
5. onBackpressureError       thermometer at reading   1, screen got [0]
                              then the error: The receiver is overrun by more signals than expected (bounded queue...)
```

In runs 3 and 4, the thermometer sent more than 260 readings while the screen drew 20. No operator slowed it.

Which policy fits your data? Ask what one lost item costs:

- A temperature: a new reading replaces an old one, so keep the latest.
- A sample, such as one count of visitors: drop it, and count the drops.
- An order: it must not go away in silence. Use a buffer with a size, because its error is visible.

Next action: run the box below, and write for each of the five runs if it ends with an error before you read the output."""

L2 = ("What a slow screen got from a thermometer that sends a reading each millisecond, for five chains. With no operator: reading 0, and then "
      "an error. With a buffer of 10: readings 0 to 10 in order, and then an error. With drop: 20 readings that are 11 to 16 apart, no error, "
      "and 243 to 264 readings dropped. With latest: 20 readings, the newest each time, and no error. With onBackpressureError: reading 0, and then an error.")
ROWS2 = [("No operator", [("reading 0", None, "stone"), ("error", "lack of requests", "stone")]),
         ("Buffer of 10", [("readings 0 to 10", "in order", "sky"), ("error", "after the buffer", "stone")]),
         ("Drop", [("20 readings", "11 to 16 apart", "sky"), ("no error", "243 to 264 dropped", "stone")]),
         ("Latest", [("20 readings", ("the newest each time", "newest each time"), "acc"), ("no error", None, "stone")]),
         ("Error", [("reading 0", None, "stone"), ("error", "at reading 1", "stone")])]
FIG2 = figure("For the screen, onBackpressureLatest fits: 20 readings, the newest each time, and no error",
              "One row for each run of `OverflowDemo`. \"Buffer of 10\" is `onBackpressureBuffer(10)`, and the last three rows are `onBackpressureDrop`, `onBackpressureLatest` and `onBackpressureError`.",
              tgrid(True, ROWS2, L2, (240, 157), heads=("the screen got", "the end of the run")), tgrid(False, ROWS2, L2, (240, 157)),
              "`OverflowDemo` on the test Mac: a reading each millisecond, and a screen that needs 10 ms for each reading. The ranges are from three runs in Java and one run in Kotlin. Your numbers will be different.")

# ------------------------------------------------------------------ part 4
J_BRIDGE = """Flux<Reading> readings = Flux.<Reading>create(
        sink -> thermometer.onReading(sink::next),
        FluxSink.OverflowStrategy.LATEST);                 // the policy is on the line of the bridge"""
K_BRIDGE = """val readings: Flux<Reading> = Flux.create<Reading>(
    { sink -> thermometer.onReading { reading -> sink.next(reading) } },
    FluxSink.OverflowStrategy.LATEST)                      // the policy is on the line of the bridge"""

S3 = """Give each buffer a size. `onBackpressureBuffer()` with no size removes the error, but the source is as fast as before, and the items that wait fill the memory.

`BacklogDemo` puts `onBackpressureBuffer()` between the thermometer and the screen, and it counts the readings each 100 ms. On the test Mac, one run printed:

```text
1. onBackpressureBuffer() between the thermometer and the screen
  after 100 ms: 109 readings sent,  8 shown, 101 wait in memory
  after 200 ms: 228 readings sent, 17 shown, 211 wait in memory
  after 300 ms: 335 readings sent, 26 shown, 309 wait in memory
  after 400 ms: 445 readings sent, 34 shown, 411 wait in memory
  after 500 ms: 553 readings sent, 42 shown, 511 wait in memory
```

The screen got each reading in order, and no error came. That looks correct, and it is the problem. About 100 more readings waited after each 100 ms. After 500 ms, the screen showed reading 42, and the oven was at reading 553. The queue grows as long as the program runs, and the memory of a program has a limit.

`Flux.create` has the same default. This operator changes a callback API into a `Flux`. A callback API calls your code for each event, and it does not look at requests. Run 2 of the demo pushes 1,000,000 orders to a subscriber that asked for 10:

```text
2. Flux.create: a callback pushes 1,000,000 orders, and the subscriber asked for 10
  no strategy  10 orders arrived, 999990 wait in memory, no error
  LATEST       10 orders arrived,      1 wait in memory, no error
  DROP         10 orders arrived,      0 wait in memory, no error
  ERROR        10 orders arrived,      0 wait in memory, error: The receiver is overrun by more signals than expected (bounded queue...)
```

With no strategy, `Flux.create` uses `BUFFER`, and that buffer has no size. So name the strategy when you write the bridge:

""" + pair(J_BRIDGE, K_BRIDGE) + """

No line of the two runs slowed the source. Only a source that obeys `request(n)` slows down. When you can choose the source, choose one that does.

Next action: run the box below, and write the number of readings that wait after 500 ms before you read the output."""

ROWS3 = [("after 100 ms", 101, "101", "stone"), ("after 200 ms", 211, "211", "stone"), ("after 300 ms", 309, "309", "stone"),
         ("after 400 ms", 411, "411", "stone"), ("after 500 ms", 511, "511", "stone")]
L3 = ("The number of readings that wait in a buffer with no size. After 100 ms: 101. After 200 ms: 211. After 300 ms: 309. "
      "After 400 ms: 411. After 500 ms: 511.")
FIG3 = figure("In a buffer with no size, about 100 more readings waited after each 100 ms",
              "The readings that the thermometer sent and the screen did not show, each 100 ms. The buffer is `onBackpressureBuffer()`.",
              bars(ROWS3, 550, L3, 4), bars(ROWS3, 550, L3, 4, wide=False),
              "`BacklogDemo` on the test Mac, one run. In three runs in Java and two runs in Kotlin, 502 to 511 readings waited after 500 ms. Your numbers will be different.")

# ------------------------------------------------------------------ part 5
J_VANS = """deliveries.flatMap(courier::book);          // run 1: as many as 256 open requests
deliveries.flatMap(courier::book, 20);      // run 2: at most 20 open requests"""
K_VANS = """deliveries.flatMap(courier::book)           // run 1: as many as 256 open requests
deliveries.flatMap(courier::book, 20)       // run 2: at most 20 open requests"""

S4 = """Set the second argument of `flatMap` to the limit of the service that you call. Each inner publisher of a `flatMap` is an open request to a different computer, and the default limit is 256.

The bakery books a courier van for each of 200 cake deliveries. The booking service of the courier permits 20 open requests for each customer, and it answers after 50 ms. `CourierLimitDemo` books the 200 vans in two ways. It skips each refused booking with `onErrorResume`.

""" + pair(J_VANS, K_VANS) + """

On the test Mac, one run printed:

```text
1. flatMap(call)        20 booked, 180 refused, in  93 ms
2. flatMap(call, 20)   200 booked,   0 refused, in 561 ms
```

Run 1 opened all 200 requests at one time, and the courier refused 180 of them. Run 2 booked all 200 vans in ten rounds of about 50 ms. The limit did not slow a booking that the courier accepts. It stopped 180 requests that had no chance.

The limit also slows the source. `flatMap(call, 20)` asks the source for 20 deliveries, and then for 1 more each time a call ends. So the program reads the deliveries only as fast as the courier answers.

How do you choose the number? Take the smallest limit on the path, such as the open requests of the courier or the connections of a database. Little's law gives the rate: 20 open calls of 50 ms are at most 400 calls in each second.

A larger number is not a little faster. With a limit of 25, a copy of the demo booked 20 vans and lost 180. Each refused call ended at once, so `flatMap` started the next call, and the courier refused that call too.

The limit counts open calls. It does not count the calls that start in each second.

Next action: run the box below, and write the number of booked vans of each run before you read the output."""

ROWS4 = [("flatMap(call)", 20, "20 booked", "stone"), ("flatMap(call, 20)", 200, "200 booked", "mint")]
L4 = ("The number of vans booked for 200 deliveries, with a courier that permits 20 open requests. With flatMap and no limit: 20 booked, "
      "and 180 refused. With flatMap and a limit of 20: 200 booked.")
FIG4 = figure("With no limit in flatMap, the courier refused 180 of 200 bookings",
              "The number of booked vans for each form of `flatMap`. The dashed mark is the number of deliveries.",
              bars(ROWS4, 200, L4, 0, ref=(200, "200 deliveries")), bars(ROWS4, 200, L4, 0, wide=False, ref=(200, "200 deliveries")),
              "`CourierLimitDemo` on the test Mac. The courier permits 20 open requests and answers after 50 ms. Six runs in Java and one run in Kotlin printed the same counts; run 2 took 552 to 574 ms.")

# ------------------------------------------------------------------ compare, worked, drill
HEAD = "// A buffer with a size for the orders that wait, and a limit for the open calls\n"
CJ = HEAD + cut("AddressCheckDemo", "java", "static Flux<Long> checkedOrders(", "\n    }")
CK = HEAD + cut("AddressCheckDemo", "kt", "private fun checkedOrders(", "// at most this number of open calls")

W0J = """Flux<WebOrder> orders = Flux.create(sink -> website.onOrder(sink::next));   // a callback API

orders.flatMap(addresses::check)                    // about 30 ms for each call
      .subscribe(checked::save);"""
W0K = """val orders: Flux<WebOrder> = Flux.create { sink -> website.onOrder { order -> sink.next(order) } }   // a callback API

orders.flatMap(addresses::check)                    // about 30 ms for each call
    .subscribe(checked::save)"""
W2J = """Flux.<WebOrder>create(sink -> website.onOrder(sink::next))
        .onBackpressureBuffer(1_000,                                  // 1. at most 1,000 orders wait
                o -> log.error("the buffer is full at order {}", o.id()))
        .flatMap(addresses::check, 20)                                // 2. the limit of the address service
        .subscribe(checked::save,
                e -> website.resendFrom(lastSavedOrder()));           // 3. after an overflow, ask for the orders again"""
W2K = """Flux.create<WebOrder> { sink -> website.onOrder { order -> sink.next(order) } }
    .onBackpressureBuffer(1_000) { o ->                               // 1. at most 1,000 orders wait
        log.error("the buffer is full at order {}", o.id) }
    .flatMap(addresses::check, 20)                                    // 2. the limit of the address service
    .subscribe(checked::save) { website.resendFrom(lastSavedOrder()) }   // 3. after an overflow, ask for the orders again"""
W3 = """1. at most 20 open calls
  the buffer is full at order 2408
  2388 orders checked in 4250 ms, error: The receiver is overrun by more signals than expected (bounded queue...)
2. at most 40 open calls
  4969 orders checked in 5002 ms, no error"""
DJ = """Flux<Check> checked = webOrders                      // a live connection: it cannot slow down
        .onBackpressureBuffer(5_000,
                o -> log.error("overflow at {}", o.id()))   // keep a burst, and fail with a log line after it
        .flatMap(addresses::check, 50);                   // at most 50 open calls"""
DK = """val checked: Flux<Check> = webOrders                   // a live connection: it cannot slow down
    .onBackpressureBuffer(5_000) { o ->
        log.error("overflow at {}", o.id) }                // keep a burst, and fail with a log line after it
    .flatMap(addresses::check, 50)                        // at most 50 open calls"""

REF = "https://github.com/reactor/reactor-core/blob/3.8.x/"
FLUX = REF + "reactor-core/src/main/java/reactor/core/publisher/Flux.java"
SINK = REF + "reactor-core/src/main/java/reactor/core/publisher/FluxSink.java"
BASE = REF + "reactor-core/src/main/java/reactor/core/publisher/BaseSubscriber.java"
GUIDE = REF + "docs/modules/ROOT/pages/reactiveProgramming.adoc"

L = {
 "id": "rx-07",
 "format": 2,
 "title": "Backpressure in practice",
 "minutes": 65,
 "goal": "By the end, you can read the requests that an operator sends to its source and limit them with `limitRate`. You can choose a loss policy for a source that cannot slow down, and set the limit of `flatMap` for a service that you call.",
 "before": [
  {"id": "rx-01", "idea": "A publisher sends only the number of items that `request(n)` permits. That rule is backpressure."},
  {"id": "rx-03", "idea": "`flatMap` subscribes to many inner publishers at one time, and its second argument limits that number."},
  {"id": "exec-03", "idea": "Little's law: the calls in flight are the calls in each second times the time of one call."}
 ],
 "warmup": {
  "q": "A thermometer sends a reading each millisecond, and it cannot slow down. The screen needs 10 ms for each reading. The stream fails with an overflow error. You add `.onBackpressureBuffer()` before the screen, and the error goes away. What does the operator do?",
  "options": ["It slows the thermometer to the speed of the screen",
              "It keeps each reading that the screen did not take, in a queue with no limit",
              "It drops each reading that the screen did not ask for, and it keeps no queue",
              "It draws the readings on more threads"],
  "answer": 1,
  "why": "On the test Mac, `BacklogDemo` printed 109 readings sent and 8 shown after 100 ms, and 553 sent and 42 shown after 500 ms. About 100 more readings waited in memory after each 100 ms. No operator slows a source that does not obey requests."
 },
 "sections": [
  {"h": "A request is a number that goes up the chain, and an operator can change it", "body": S0, "figure": FIG0,
   "refs": [{"title": "BaseSubscriber source, reactor-core 3.8.x", "url": BASE, "kind": "docs"}],
   "try": {"title": "Read the requests of six chains", "minutes": 4,
    "steps": ["Read `DemandDemo`, and write the requests that you expect at the source of each of the six chains.",
              "Run the command of the box from the `labs` folder.",
              "In chain 4, change `limitRate(10)` to `limitRate(10, 0)`, and run the demo again."],
    "code": jv("DemandDemo"),
    "expect": "Run 1 prints `request(2)`, and then `got` and `request(1)` in turn. The six chains print `[9223372036854775807]`, `[3]`, `[10, 8, 8, 8, 8, 8]`, `[256, 192, 192, 192]`, `[4, 1, 1, 1, 1]` and `[1, 1, 1, 1]`. With `limitRate(10, 0)`, a copy of the demo on the test Mac printed `[10, 10, 10, 10, 10]`."}},
  {"h": "One large request becomes small requests with limitRate", "body": S1, "figure": FIG1,
   "refs": [{"title": "Flux Javadoc source, reactor-core 3.8.x (limitRate, take)", "url": FLUX, "kind": "docs"}],
   "try": {"title": "Count 1,000 rows in four ways", "minutes": 4,
    "steps": ["Read `LimitRateDemo`, and write the number of rows and the number of requests that you expect in each run.",
              "Run the command of the box from the `labs` folder.",
              "In run 2, change `limitRate(100)` to `limitRate(20)`. Write the first three requests that you expect, and run the demo again."],
    "code": jv("LimitRateDemo"),
    "expect": "Runs 1 to 3 print 1,000 rows, with 1, 14 and 11 requests. Run 4 prints 100 rows and 1 request. The largest request is 9223372036854775807 in run 1 and 100 in the other runs. With `limitRate(20)`, the first requests are 20, 15 and 15. A scratch run on the test Mac printed `[20, 15, 15, 15, 15, 15, 15]` for a source of 100 rows."}},
  {"h": "A source that cannot slow down needs a loss policy", "body": S2, "figure": FIG2,
   "refs": [{"title": "Flux Javadoc source, reactor-core 3.8.x (onBackpressureBuffer, onBackpressureDrop, onBackpressureLatest, onBackpressureError)", "url": FLUX, "kind": "docs"}],
   "try": {"title": "Put five policies on one thermometer", "minutes": 5,
    "steps": ["Read `OverflowDemo`. For each of its five runs, write the readings of the screen and if the run ends with an error.",
              "Run the command of the box from the `labs` folder.",
              "In run 2, change the size of the buffer from 10 to 100, and run the demo again."],
    "code": jv("OverflowDemo"),
    "expect": "Runs 1 and 5 print `[0]` and an error. Run 2 prints the readings 0 to 10 and the error `The receiver is overrun`. Runs 3 and 4 print 20 readings that are 10 to 16 apart, and no error. With a buffer of 100, a copy of the demo on the test Mac printed the readings 0 to 19 and no error. The thermometer stopped at reading 109, because the full buffer cancelled the source. The error waits after the readings in the buffer, and the screen left after 20 readings."}},
  {"h": "A buffer with no size does not slow the source: the items wait in memory", "body": S3, "figure": FIG3,
   "refs": [{"title": "FluxSink source, reactor-core 3.8.x (OverflowStrategy)", "url": SINK, "kind": "docs"}],
   "try": {"title": "Count the readings that wait", "minutes": 4,
    "steps": ["Read `BacklogDemo`. Write the number of readings that wait after 500 ms, and the four lines of run 2.",
              "Run the command of the box from the `labs` folder.",
              "In `push`, change `request(10)` to `request(100)`, and run the demo again."],
    "code": jv("BacklogDemo"),
    "expect": "On the test Mac, 95 to 101 readings waited after 100 ms, and 502 to 511 waited after 500 ms. Run 2 prints 10 orders for each strategy: 999990 wait with no strategy, 1 with `LATEST`, 0 with `DROP`, and `ERROR` gives the error `The receiver is overrun`. With `request(100)`, a copy of the demo on the test Mac printed 100 orders for each strategy, and 999900 waited with no strategy."}},
  {"h": "The limit of flatMap protects the service that you call", "body": S4, "figure": FIG4,
   "refs": [{"title": "Flux Javadoc source, reactor-core 3.8.x (flatMap with a concurrency argument)", "url": FLUX, "kind": "docs"}],
   "try": {"title": "Book 200 vans in two ways", "minutes": 4,
    "steps": ["Read `CourierLimitDemo`. For each of its two runs, write the booked vans, the refused bookings and the time.",
              "Run the command of the box from the `labs` folder.",
              "In run 2, change the limit from 20 to 25, and run the demo again."],
    "code": jv("CourierLimitDemo"),
    "expect": "Run 1 prints 20 booked and 180 refused, in 89 to 93 ms on the test Mac. Run 2 prints 200 booked and 0 refused, in 552 to 574 ms. With a limit of 25, a copy of the demo printed 20 booked and 180 refused, in 56 to 61 ms. The five calls above the limit of the courier ended at once, and each one made room for the next refused call."}}
 ],
 "analogy": "At the end of a bakery line, the packer has a table for 10 loaves. A belt that waits for her requests never fills the table. A belt that does not stop fills it, and then she must choose. She can keep a small pile and stop the belt when the pile is full. She can throw each new loaf in a bin, or keep only the newest loaf.\n\nThe picture breaks at the table. A full table is easy to see, and a buffer with no size is a table that no one sees.",
 "in_your_world": "You meet this at each source that pushes: a timer, a live connection, a message listener, a callback API. Search your code for `onBackpressureBuffer()` with no argument and for `Flux.create(` with one argument. Search also for `flatMap(` with one argument around a call to a different computer. For each one, write the limit of the other side next to the number in the code.",
 "mistake": "The usual mistake is `onBackpressureBuffer()` with no size, added because it removes an overflow error. The error goes away, and the items wait in memory. On the test Mac, 502 to 511 readings waited after 500 ms. Give the buffer a size, or choose `onBackpressureLatest` or `onBackpressureDrop` for data that the program can lose.",
 "compare": {
  "title": "A buffer with a size and a limit of open calls, in Java and Kotlin",
  "java": {"title": "AddressCheckDemo.java", "src": CJ},
  "kotlin": {"title": "AddressCheckDemo.kt", "src": CK},
  "note": "The Reactor calls are the same in the two languages. In Kotlin, the callback of `onBackpressureBuffer` goes after the parenthesis. The mapper of `flatMap` stays in the parentheses, because the limit is the last argument. On the test Mac, `AddressCheckDemo` got 1,000 orders in each second, and one check took 30 ms. With 20 open calls, the buffer was full at order 2,404 to 2,420, and the run ended with an error after about 4,250 ms. With 40 open calls, the demo checked 4,968 or 4,969 orders in 5 seconds, with no error."
 },
 "worked": {
  "title": "Stop a stream of address checks that fills the memory",
  "steps": [
   {"say": "The website of the bakery pushes each new order to a callback. The program checks the address of each order with an address service, and one check takes about 30 ms. In the morning rush, the memory of the program grows for an hour. The address service also reports many calls at one time from this program. Find the two causes before you read the next step.",
    "code": W0J, "lang": "java", "alt_code": W0K, "alt_lang": "kotlin"},
   {"say": "The causes are two defaults. `Flux.create` with no strategy uses `BUFFER`, which has no size. In `BacklogDemo`, 999,990 of 1,000,000 orders waited in memory. And `flatMap` with one argument opens as many as 256 calls. In `CourierLimitDemo`, a service with a limit of 20 refused 180 of 200 calls.", "code": "", "lang": ""},
   {"say": "Write each decision in the code. An order must not go away in silence, so the buffer gets a size and a callback for the order that does not fit. The website can send orders again from a given order number, so an error is safe. The limit of `flatMap` is the limit of the address service: 20 open calls.",
    "code": W2J, "lang": "java", "alt_code": W2K, "alt_lang": "kotlin"},
   {"say": "Then check the size with numbers. Twenty open calls of 30 ms are at most 666 checks in each second (Little's law). `AddressCheckDemo` sends 1,000 orders in each second to this chain. On the test Mac, the buffer was full at order 2,408, and the run ended with an error.\n\nA buffer takes a burst. It does not take a rate that stays above the rate of the checks. With 40 open calls, the same demo ran for 5 seconds with no error. If the service permits only 20 calls, the program needs a second copy of the service, or it must drop work.",
    "code": W3, "lang": "text"}
  ]
 },
 "lab": {
  "title": "Four belts, four backpressure decisions",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/BeltPolicies.java"],
  "run": "./gradlew :reactive:test --tests 'workbench.reactive.l07.*'",
  "steps": [
   "Read the Javadoc of the four methods in `BeltPolicies`, and run the tests. On the test Mac, all five tests failed with `UnsupportedOperationException` before the fix.",
   "Write `nightlyReport`: keep each row, and ask the database for at most 100 rows in one request.",
   "Write `latestTemperature` and `webOrders`. For each one, decide first which items the chain can lose.",
   "Write `bookCouriers` with at most 20 open calls.",
   "Run the tests until all five pass."
  ],
  "hints": [
   "`[first request] expected: 100L but was: 9223372036854775807L` means that no operator changed the request. `expected: count = 1000; actual: counted = 100` means that `take(100)` ended the stream.",
   "`expected value: 204; actual value: 201` means that the chain kept each reading. `VerifySubscriber timed out` in a `webOrders` test means that the buffer has no size, or that the chain lost orders.",
   "`Expecting AtomicInteger(100) to have value: 20` means that `flatMap` has no limit. `AtomicInteger(1)` in that line means that the calls run one at a time."
  ],
  "done_when": "All five tests in `BeltPoliciesTest` pass."
 },
 "drill": {
  "title": "Check orders from a source that cannot wait",
  "minutes": 5,
  "prompt": "Close this page. `webOrders` is a `Flux<WebOrder>` from a live connection that cannot slow down. The call `addresses.check(o)` returns a `Mono<Check>`, and the address service permits 50 open calls. The chain must keep a burst of 5,000 orders. It must not lose an order in silence: log the order that does not fit. Write the chain, and then compare it with the answer.",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "A request goes up the chain, and operators change it: `blockLast()` asks for all items, `take(3)` for 3, `publishOn` for 256 and then 192.",
  "`limitRate(n)` changes one large request into requests of `n` and then 75% of `n`. Each item still arrives.",
  "An `onBackpressure` operator does not slow the source. It keeps a buffer with a size, drops, keeps the latest, or fails.",
  "A buffer with no size, also the default of `Flux.create`, lets the items wait in memory with no limit.",
  "The second argument of `flatMap` is the number of open calls. Set it to the smallest limit on the path."
 ],
 "quiz": [
  {"q": "The night report is `orderBook.rows(day).limitRate(100).concatMap(archive::store)`. Which requests does the database get?",
   "options": ["One request for `Long.MAX_VALUE` rows", "100, and then 75 at a time", "100, and then no more: `limitRate` ends the stream after 100 rows", "1 at a time, because of `concatMap`"],
   "answer": 1,
   "why": "`limitRate(100)` asks for 100 rows and then for 75 each time 75 rows are gone. In a scratch run on the test Mac, the source of this chain got `[100, 75, 75, 75, 75, 75]`. `concatMap` asks for 1 item at a time, but its request goes to `limitRate` and not to the database."},
  {"q": "A screen in the shop shows the temperature of the oven. The thermometer sends 200 readings in each second, and the screen draws 10 times in each second. Which operator fits?",
   "options": ["`onBackpressureBuffer()`", "`onBackpressureBuffer(1_000)`", "`onBackpressureDrop()`, with a counter for the readings that it drops", "`onBackpressureLatest()`"],
   "answer": 3,
   "why": "A new temperature replaces an old one, so the screen needs only the newest reading. A buffer shows old readings in order, and it grows or fails. `onBackpressureDrop` has no reading ready when the screen asks: in `OverflowDemo`, the screen then got the next reading that arrived."},
  {"q": "A subscriber asked for no items while the readings 201, 202, 203 and 204 arrived. Then it asks for 1 item. What does it get after `onBackpressureDrop()`?",
   "options": ["201, the oldest reading", "204, the newest reading", "No item before the next reading arrives", "An overflow error, because four readings were lost"],
   "answer": 2,
   "why": "`onBackpressureDrop` keeps no reading. In the task of this lesson, this operator made the test wait for reading 204, and the test ended with `VerifySubscriber timed out`. With `onBackpressureBuffer()`, the test got 201. With `onBackpressureLatest()`, it got 204."},
  {"q": "`Flux.range(1, 200).flatMap(courier::book)` books 200 vans. The courier permits 20 open requests and refuses the others with an error. The chain has no error operator. What is the result?",
   "options": ["All 200 vans are booked, in ten rounds of 50 ms each", "The stream ends with the error of the first refused call", "20 vans are booked, and 180 bookings are skipped", "`flatMap` opens one call at a time, so no call is refused"],
   "answer": 1,
   "why": "`flatMap` with one argument opens as many as 256 calls, so call 21 is refused, and an error ends the stream. In a scratch run on the test Mac, this chain made 21 calls and gave `IllegalStateException: too many open requests` with 0 booked vans. `flatMap(courier::book, 20)` booked all 200."},
  {"q": "`flatMap(courier::book, 20)` books 200 vans, and each call takes 50 ms. About how long does the chain take?",
   "options": ["About 50 ms: all calls run at one time", "About 500 ms: ten rounds of 20 calls", "About 10 seconds: one call after the other", "About 4 seconds: 20 calls in each second"],
   "answer": 1,
   "why": "Little's law: 20 calls in flight of 50 ms each are at most 400 calls in each second, so 200 calls need about 500 ms. On the test Mac, `CourierLimitDemo` booked the 200 vans in 552 to 574 ms.",
   "from": "exec-03"}
 ],
 "flashcards": [
  {"front": "How many items do `subscribe(consumer)` and `blockLast()` ask for?", "back": "`Long.MAX_VALUE`, which means no limit."},
  {"front": "Which requests does the source see below `limitRate(10)`?", "back": "10, and then 8 each time: the operator asks again when 75% of a batch is gone. Each item still arrives."},
  {"front": "Which requests does the source see below `publishOn`?", "back": "256, and then 192 each time."},
  {"front": "Does an `onBackpressure` operator slow the source?", "back": "No. It asks the source for all items and decides what to keep: a buffer, the latest, or nothing."},
  {"front": "What is wrong with `onBackpressureBuffer()` with no size?", "back": "It has no limit. The items that the subscriber did not take wait in memory, and the number grows."},
  {"front": "What is the default strategy of `Flux.create`?", "back": "`BUFFER`, with no size. Give `FluxSink.OverflowStrategy.LATEST`, `DROP` or `ERROR` as the second argument, or add a buffer with a size."},
  {"front": "`flatMap(call)` on a service that permits 20 open requests: what do you change?", "back": "`flatMap(call, 20)`. The default limit is 256 open calls."}
 ],
 "terms": [
  {"term": "Request", "plain": "The number of items that a subscriber or an operator asks its source for: `request(n)`."},
  {"term": "Prefetch", "plain": "A batch that an operator with a queue asks for before it needs the items, such as 256 for `publishOn`."},
  {"term": "limitRate", "plain": "The operator that changes one large request into small requests. It loses no item."},
  {"term": "Loss policy", "plain": "The rule for an item that no one asked for: keep it in a buffer, drop it, keep only the latest, or fail."},
  {"term": "Overflow", "plain": "An item that arrives when no request is open and no room is left. Reactor sends an `OverflowException`."},
  {"term": "Callback API", "plain": "An API that calls your code for each event. It does not look at requests."},
  {"term": "Concurrency of flatMap", "plain": "The second argument of `flatMap`: the largest number of inner publishers that are open at one time."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"I added `onBackpressureBuffer()`, so now we have backpressure.\" Explain what the operator does, and what you use in its place.",
  "answer": "Backpressure means that the source makes fewer items when the subscriber asks for fewer. `onBackpressureBuffer()` does not do that. It asks the source for all items and keeps what the subscriber did not take, in a queue with no limit, so the memory grows. A source that cannot slow down needs a loss policy. For a reading, I keep only the latest. For a sample, I drop and count. For an order, I use a buffer with a size that fails with a visible error, and a way to get the orders again. For the calls that my chain makes, I set the second argument of `flatMap` to the limit of that service."
 },
 "deeper": {
  "minutes": 5,
  "body": "Three more results from scratch runs on the test Mac, with Reactor 3.8.8.\n\nA source that pulls. `Flux.generate` calls your code one time for each requested item. With `take(3)` below it, the code ran 3 times. Use it for a source that you read on request, such as the pages of a web service.\n\nA buffer that drops the oldest item. `onBackpressureBuffer(10, onDropped, BufferOverflowStrategy.DROP_OLDEST)` keeps 10 readings and throws the oldest one away when a new one arrives. In nine runs with the thermometer and the screen, the screen got 20 readings and no error, and 218 to 243 readings went to `onDropped`.\n\nAn error with no error operator. `flatMap(courier::book)` with no limit and no `onErrorResume` made 21 calls. Call 21 was refused, and the stream ended with `too many open requests`. The 20 open calls were cancelled, so no van was booked.\n\n`limitRequest(n)` is deprecated. The [Javadoc of Flux](" + FLUX + ") says to use `take(n)`, and `DemandDemo` shows that `take(3)` asks the source for 3 items."
 },
 "sources": [
  {"title": "Flux Javadoc source: limitRate, the onBackpressure operators, flatMap, create, generate (reactor-core 3.8.x)", "url": FLUX},
  {"title": "FluxSink source: OverflowStrategy (reactor-core 3.8.x)", "url": SINK},
  {"title": "BaseSubscriber source (reactor-core 3.8.x)", "url": BASE},
  {"title": "Reactor reference: introduction to reactive programming, with backpressure (source, 3.8.x)", "url": GUIDE}
 ]
}
out = ROOT / "content/lessons/rx-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
