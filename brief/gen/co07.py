"""Lesson co-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/co07.py

Each number and each output in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max,
12 cores, macOS 27.0.1, OpenJDK 25.0.5, Kotlin 2.4.21, kotlinx.coroutines 1.11.0, Reactor 3.8.8). The runs
are listed in brief/retrofit/co-07.md. The isometric scene of part 5 is in brief/gen/iso/co-07.js.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, iso

lab = "labs/coroutines/src"
P = "kotlin/workbench/coroutines/l07"
J = "java/workbench/coroutines/l07"
read = lambda p: (ROOT / p).read_text()
run = lambda cls: f"./gradlew :coroutines:demo -Pmain=workbench.coroutines.l07.{cls}"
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
K_AISLE = """fun aisleItems(shop: GroceryShop, aisle: String): Flow<Item> = flow {
    var cursor: String? = null
    do {
        val page = shop.page(aisle, cursor)   // a suspend call to the shop
        for (item in page.items) emit(item)
        cursor = page.nextCursor
    } while (cursor != null)
}"""
J_AISLE = """// Java equivalent: a cold Reactor Flux that asks for the next page when the page before it is there
Flux<Item> aisleItems(GroceryShop shop, String aisle) {
    return shop.page(aisle, null)                                        // Mono<ItemPage>
        .expand(p -> p.nextCursor() == null ? Mono.empty() : shop.page(aisle, p.nextCursor()))
        .flatMapIterable(ItemPage::items);
}"""

S0 = """Build a flow, and no code of it runs. The body of `flow { }` runs when a collector reads the flow, and it runs again from the top for each collector.

A `Flow<T>` is a stream of values that come one at a time. Inside `flow { }`, the code calls `emit` for each value. A grocer has an online shop that lists an aisle one page at a time. Each page has a cursor: a bookmark that says where the next page starts.

""" + pair(K_AISLE, J_AISLE) + """

A call of `aisleItems(...)` returns a description of the work, and no request goes to the shop. The work starts with a terminal operator: a suspend function such as `collect` or `toList` that reads the flow to its end. The code that reads is the collector. A flow with this behaviour is cold.

`ColdFlow` has a small aisle: three pages with two items each. It builds the flow, collects it two times, and then collects `take(3)`. The output was the same in three runs on the test Mac (Apple M2 Max, 12 cores, JDK 25, kotlinx.coroutines 1.11.0):

```text
building the flow
built; nothing fetched yet
first collect:
  fetching page 0 of the fruit aisle
  fetching page 1 of the fruit aisle
  fetching page 2 of the fruit aisle
  got [apples, bananas, cherries, dates, figs, grapes]
second collect:
  fetching page 0 of the fruit aisle
  fetching page 1 of the fruit aisle
  fetching page 2 of the fruit aisle
  got [apples, bananas, cherries, dates, figs, grapes]
take(3):
  fetching page 0 of the fruit aisle
  fetching page 1 of the fruit aisle
  got [apples, bananas, cherries]
```

The build fetched no page. Each of the two collectors fetched all three pages. `take(3)` fetched two pages, because the third item was on page 1. Then it stopped the flow, and no code asked for the page with the figs.

A cold flow shares nothing. Three collectors fetch each page three times, and no warning tells you. The lesson on `StateFlow` and `SharedFlow` shows how collectors share one run.

Two more builders make a flow from values that you have: `flowOf(a, b, c)` and `list.asFlow()`. A Reactor `Flux` is cold in the same way: the Java twin printed the same `fetching` lines.

Next action: do the box below, and write each `fetching` line that you expect."""

rows0 = [("Build the flow", 0, "0 pages", "stone"), ("First collect", 3, "3 pages", "sky"),
         ("Second collect", 3, "3 pages", "sky"), ("Collect take(3)", 2, "2 pages", "mint")]
aria0 = ("Bars: the pages that the shop sent. The build of the flow: 0 pages. The first collect: 3 pages. The second collect: 3 pages again. "
         "The collect of take(3): 2 pages.")
FIG0 = figure("The second collector fetched all three pages again, and the build fetched none",
              "The pages that the shop sent in each step of `ColdFlow`. The aisle has three pages with two items each.",
              bars(rows0, 3, aria0, accent=2), bars(rows0, 3, aria0, accent=2, wide=False),
              "From the `fetching` lines of `ColdFlow` on the test Mac, the same in three runs. `take(3)` stopped the flow after the third item, which was on page 1.")

# ------------------------------------------------------------------ part 2
K_EMIT = """val fruit = flow {
    for (item in listOf("apples", "bananas", "cherries")) {
        emit(item)                         // returns when the collector is done with the item
    }
}
fruit.collect { item -> delay(100) }       // the collector weighs each item for 100 ms"""
J_EMIT = """// Java equivalent: a synchronous Reactor Flux; the generator runs again when the subscriber is done
Flux<String> fruit = Flux.generate(() -> 0, (i, sink) -> {
    if (i == items.size()) sink.complete(); else sink.next(items.get(i));
    return i + 1;
});
fruit.subscribe(item -> sleep(100));       // the subscriber weighs each item for 100 ms"""

S1 = """A flow has no queue between its producer and its collector. `emit` is a suspend call, and it returns when the collector is done with the value.

So the producer cannot run ahead. A slow collector makes the producer slow, and you write no code for that. This effect is backpressure. A Reactor `Flux` gets it with `request(n)`.

`EmitWaits` measures the effect. The producer emits three items, and the collector weighs each item for 100 ms:

""" + pair(K_EMIT, J_EMIT) + """

One run on the test Mac printed:

```text
  11 ms  emit apples
 137 ms    collected apples
 138 ms  emit returned after 126 ms
 138 ms  emit bananas
 248 ms    collected bananas
 248 ms  emit returned after 110 ms
 248 ms  emit cherries
 351 ms    collected cherries
 352 ms  emit returned after 104 ms
 352 ms  the producer reached its end
the producer made 3 of 3 items
```

Each `emit` took 104 to 126 ms in this run, and 100 to 128 ms in four runs. The producer did no work in that time: it waited for the collector. The times change with the load of the computer.

What does the producer do when the collector stops early? With the argument `take`, the demo collects `take(2)`:

```text
  11 ms  emit apples
 139 ms    collected apples
 141 ms  emit returned after 128 ms
 141 ms  emit bananas
 247 ms    collected bananas
the producer made 2 of 3 items
```

The second `emit` did not return. `take(2)` had its two items, so it ended the flow at the second `emit`, and the body stopped there. The producer made no third item, and the line `the producer reached its end` did not print. For the same reason, `take(3)` in `ColdFlow` fetched two pages and not three.

The limit is the time. The producer and the collector take turns, so their times add up.

Next action: do the box below, and write the time that you expect for each `emit`."""

def turns(wide):
    """Two rounds of emit. The card of the producer is as tall as the time in emit, next to the work of the collector."""
    label = ("The producer calls emit for the apples at 11 milliseconds, and waits in emit for 126 milliseconds while the collector weighs the apples "
             "for 100 milliseconds. emit returns at 138 milliseconds. Then the producer calls emit for the bananas, waits 110 milliseconds, and emit returns at 248 milliseconds.")
    if wide:
        s, cw, ax, bx, c1, c2, c3 = Svg(700, 318, label), 230, 60, 410, "emit(apples)", "emit(bananas)", "emit returns"
    else:
        s, cw, ax, bx, c1, c2, c3 = Svg(340, 318, label), 116, 8, 216, "apples", "bananas", "returns"
    am, bm = ax + cw / 2, bx + cw / 2
    s.card(ax, 8, cw, 38, "Producer", "sky").card(bx, 8, cw, 38, "Collector", "mint")
    s.line(bm, 46, bm, 78, "axis").line(bm, 166, bm, 194, "axis")
    for y, t in ((66, "11 ms"), (184, "138 ms"), (302, "248 ms")):
        s.text(am, y, t, "cap num")
    for y, item, word, ms, hue in ((78, c1, "apples", "126 ms", "acc"), (196, c2, "bananas", "110 ms", "stone")):
        s.card(ax, y, cw, 88, ("waits in emit" if wide else "in emit"), hue, sub=ms)
        s.card(bx, y, cw, 88, ("weighs the " if wide else "") + word, "mint", sub="100 ms")
        s.line(ax + cw + 4, y + 26, bx - 5, y + 26, "ln", True).text(ax + cw + (bx - ax - cw) / 2, y + 18, item, "cap")
        s.line(bx - 4, y + 74, ax + cw + 5, y + 74, "ln-r", True).text(ax + cw + (bx - ax - cw) / 2, y + 66, c3, "cap")
    return s.svg()
FIG1 = figure("`emit` returns only after the collector is done with the value",
              "The producer and the collector of `EmitWaits`, from the top to the bottom. The times on the left are from the start of the run.",
              turns(True), turns(False),
              "One run of `EmitWaits` on the test Mac. Its third `emit`, for the cherries, took 104 ms. Four runs: 100 to 128 ms. The first `emit` of a run was the slowest one each time.")

# ------------------------------------------------------------------ part 3
K_OPS = """val bargains: Flow<String> = aisleItems(shop, "fruit")    // no code runs here
    .filter { it.priceCents < 200 }
    .map { "${it.name}: %.2f".format(it.priceCents / 100.0) }
val firstTen = bargains.take(10).toList()                 // toList runs the flow"""
J_OPS = """// Java equivalent: Reactor operators also only build; block() or subscribe() runs them
Flux<String> bargains = aisleItems(shop, "fruit")
    .filter(i -> i.priceCents() < 200)
    .map(i -> String.format("%s: %.2f", i.name(), i.priceCents() / 100.0));
List<String> firstTen = bargains.take(10).collectList().block();"""
K_OWN = """fun Flow<Item>.under(cents: Long): Flow<Item> = filter { it.priceCents < cents }

val cheapFruit = aisleItems(shop, "fruit").under(200)"""
J_OWN = """// Java equivalent: a function from Flux to Flux, used with transform
static Function<Flux<Item>, Flux<Item>> under(long cents) {
    return items -> items.filter(i -> i.priceCents() < cents);
}

Flux<Item> cheapFruit = aisleItems(shop, "fruit").transform(under(200));"""

S2 = """An operator such as `map` or `filter` adds a step to a flow, and runs no code of it. A terminal operator runs the flow, and each value goes through all the steps before the next value starts.

The operators have two types:

- An intermediate operator takes a flow and returns a new flow: `map`, `filter`, `onEach`, `take`, `transform`. It is a usual function, and it returns at once.
- A terminal operator is a suspend function: `collect`, `toList`, `first`, `fold`, `count`. It starts the flow, reads it, and returns when the flow ends.

""" + pair(K_OPS, J_OPS) + """

`OperatorOrder` sends three weights from a kitchen scale through a `filter` and a `map`, and prints at each step. A negative weight comes from a scale that nobody set to zero. The output was the same in three runs on the test Mac:

```text
pipeline built: no line above has printed yet
emit    250
  filter passed 250
    map   -> 0.25 kg
      collect 0.25 kg
emit    -40
emit    1200
  filter passed 1200
    map   -> 1.20 kg
      collect 1.20 kg
```

The collector had the first weight before the source emitted the second weight. The weight of -40 stopped at the filter.

Why this order? Each step calls `emit` of the step below it, and that call returns when the steps below are done. The documentation says that all the steps run in one coroutine. No step has a queue, and no step starts a thread.

A step of your own is an extension function:

""" + pair(K_OWN, J_OWN) + """

`transform { value -> ... }` is the general form of a step. Its block can call `emit` zero times, one time or many times for each value that comes in.

Next action: do the box below, and write the ten lines in the order that you expect."""

def order(wide):
    label = ("A table of the output of OperatorOrder. The weight 250 printed at emit as line 2, at filter as line 3, at map as line 4 and at "
             "collect as line 5. The weight -40 printed at emit as line 6 and stopped at the filter. The weight 1,200 printed as lines 7 to 10.")
    heads = ("250 g", "-40 g", "1,200 g")
    cells = (("emit", ("line 2", "line 6", "line 7")), ("filter", ("line 3", None, "line 8")),
             ("map", ("line 4", None, "line 9")), ("collect", ("line 5", None, "line 10")))
    if wide:
        s = Svg(700, 222, label)
        x0, w, gap, stop = 150, 170, 10, "stops here"
    else:
        s = Svg(340, 222, label)
        x0, w, gap, stop = 78, 82, 6, "stops"
    for c, h in enumerate(heads):
        s.card(x0 + c * (w + gap), 8, w, 34, h, "peach")
    for r, (name, row) in enumerate(cells):
        y = 56 + r * 41
        s.text(10, y + 21, name, "lbl", "start")
        for c, cell in enumerate(row):
            x = x0 + c * (w + gap)
            if cell:
                s.card(x, y, w, 32, cell, "acc" if (r, c) == (3, 0) else "sky")
            elif r == 1:
                s.card(x, y, w, 32, stop, "ghost")
    return s.svg()

FIG2 = figure("The first weight reached the collector as line 5, before the source emitted the second weight as line 6",
              "The place of each printed line in the output of `OperatorOrder`. A column is one weight, and a row is one step.",
              order(True), order(False),
              "From the output of `OperatorOrder` on the test Mac, the same in three runs. Line 1 is `pipeline built`. The Java twin printed the same order.")

# ------------------------------------------------------------------ part 4
K_ON = """// Wrong: emit in a different context throws IllegalStateException
flow { withContext(Dispatchers.IO) { emit(parseLine(reader.readLine()!!)) } }

// Correct: flowOn changes the context of the steps above it
flow {
    while (true) emit(parseLine(reader.readLine() ?: break))
}.flowOn(Dispatchers.IO)"""
J_ON = """// Java equivalent: Reactor has no such check; subscribeOn moves the source to a different scheduler
Flux.<DeliveryLine>generate(sink -> {
        String line = reader.readLine();
        if (line == null) sink.complete(); else sink.next(parseLine(line));
    })
    .subscribeOn(Schedulers.boundedElastic());"""

S3 = """Put `.flowOn(Dispatchers.IO)` below a step that blocks. The steps above it move to that dispatcher. The steps below it stay in the context of the collector, and the collector does too.

A flow runs in the context of the coroutine that collects it. The documentation names this rule context preservation. So the collector always knows which thread runs its block.

The grocer sends a delivery note with each delivery: a text file with one line for each item, such as `flour,2000,g`. An old reader reads the file, and its `readLine` blocks. A blocking call belongs on `Dispatchers.IO`. The usual first try is `withContext` around `emit`:

""" + pair(K_ON, J_ON) + """

`FlowOnDemo` with the argument `wrong` runs the first version. On the test Mac it printed:

```text
IllegalStateException: Flow invariant is violated:
Flow was collected in [BlockingCoroutine{Active}@51b7a2c, BlockingEventLoop@580df2b6],
but emission happened in [DispatchedCoroutine{Active}@2f795f77, Dispatchers.IO].
```

The builder checks the context of each `emit`. `emit` runs the code of the steps below it. An `emit` on an IO thread runs the block of the collector on that thread, and the check stops this. The numbers after `@` change between runs.

With no argument, the demo uses `flowOn`. The output was the same in three runs:

```text
read   on DefaultDispatcher-worker-1
parse  on DefaultDispatcher-worker-1
format on main
save   on main  flour: 2000
read   on DefaultDispatcher-worker-1
parse  on DefaultDispatcher-worker-1
format on main
save   on main  eggs: 12
```

`read` and `parse` are above `flowOn`. They ran on a thread of the pool that IO and Default share. `format` and `save` stayed on `main`.

With the argument `low`, `flowOn` is below `format`. Then `format` also ran on the worker thread, and `save` stayed on `main`. No position of `flowOn` moves the collector.

Reactor is different here. The Java twin uses `subscribeOn` for the source and `publishOn` for the later steps, and its last step ran on the thread `single-1`. A Reactor subscriber runs on the thread that the operators above it choose.

Next action: do the box below, and write the thread that you expect for each of the four steps."""

def onfig(wide):
    label = ("Four steps and flowOn in the middle. The steps read and parse are above flowOn with Dispatchers.IO, and they ran on the thread "
             "DefaultDispatcher-worker-1. The steps format and save are below flowOn, and they ran on the thread main.")
    if wide:
        s = Svg(700, 146, label)
        xs = (10, 147.5, 447.5, 585)
        for x, name in zip(xs, ("read", "parse", "format", "save")):
            s.card(x, 10, 105, 40, name, "sky")
            s.line(x + 52.5, 50, x + 52.5, 96, "ln-b")
        s.card(285, 10, 130, 40, "flowOn", "acc", sub="Dispatchers.IO")
        for x in (115, 252.5, 415, 552.5):
            s.line(x + 4, 30, x + 26.5, 30, "ln", head=True)
        s.card(10, 96, 242.5, 40, "DefaultDispatcher-worker-1", "stone")
        s.card(447.5, 96, 242.5, 40, "main", "stone")
        return s.svg()
    s = Svg(340, 178, label)
    s.card(10, 6, 320, 48, "read, parse", "sky", sub="ran on DefaultDispatcher-worker-1")
    s.card(10, 64, 320, 48, "flowOn(Dispatchers.IO)", "acc")
    s.card(10, 122, 320, 48, "format, save", "sky", sub="ran on main")
    return s.svg()

FIG3 = figure("The two steps above `flowOn` ran on a worker thread, and the two steps below it stayed on `main`",
              "The four steps of `FlowOnDemo` in the order of the chain, and the thread that each step printed. A dotted line joins a step and its thread.",
              onfig(True), onfig(False),
              "From the output of `FlowOnDemo` on the test Mac, the same in three runs. With the argument `low`, `format` also ran on the worker thread.")

# ------------------------------------------------------------------ part 5
S4 = """`flowOn` does more than a change of the thread. It starts a second coroutine for the steps above it, and it puts a buffer between the two coroutines.

Why a buffer? The steps above `flowOn` run in a coroutine on `Dispatchers.IO`, and the collector runs in its own coroutine. The upper coroutine gives each value to the collector through a channel: a queue between two coroutines. The lesson on channels explains this queue. The documentation gives its default size: 64 values.

So an `emit` in the upper coroutine returns when the value is in the buffer. The producer runs ahead of a slow collector until the buffer is full.

`FlowOnBuffer` counts this. A reader reads 200 lines of a delivery note with no wait, and the collector saves each line in 10 ms. In one coroutine, the reader and the collector take turns:

```text
saved line   1: the reader read   1 lines
saved line 100: the reader read 100 lines
saved line 200: the reader read 200 lines
200 lines saved after 2645 ms
```

With the argument `flowOn`, the reader runs on `Dispatchers.IO`:

```text
saved line   1: the reader read  66 lines
saved line 100: the reader read 165 lines
saved line 200: the reader read 200 lines
200 lines saved after 2747 ms
```

The counts were the same in three runs on the test Mac. Why 66? One line was with the collector, and 64 lines were in the buffer. The reader had line 66 in its hand, and it waited in `emit`.

The time did not change: 2,645 to 2,710 ms in one coroutine, and 2,635 to 2,747 ms with `flowOn`. The collector is the slow side, and a buffer does not make it faster. The times change with the load of the computer.

The buffer has a cost. The reader read 65 lines that the collector did not have. If the collector stops early, the work for those lines is lost.

Reactor has the same queue. The Java twin uses `publishOn` with a queue of 64, and its reader read 64 lines before the first save.

Next action: do the box below, and write the count that you expect at line 1 in each mode."""

ISO4 = iso("co-07", "buffer")   # the scene is in brief/gen/iso/co-07.js
FIG4 = figure("With `flowOn`, the reader read 66 lines before the collector saved line 1",
              "The delivery note of `FlowOnBuffer` as a kitchen: a reader at the bench, a shelf with 64 places, and the collector at the pantry.",
              ISO4["svg"], ISO4["phone"],
              "From `FlowOnBuffer` with the argument `flowOn` on the test Mac: 66 lines in each of three runs. One line was with the collector, 64 were in the buffer, and one waited in `emit`.",
              legend=ISO4["legend"])

# ------------------------------------------------------------------ part 6
K_CATCH = """deliveryLines(reader, Dispatchers.IO)                               // can throw IOException
    .map<DeliveryLine, StockEvent> { StockEvent.Stocked(it.item) }
    .catch { e -> emit(StockEvent.Aborted(e.message ?: "error")) }  // exceptions from the steps above it
    .collect { pantry.save(it) }                                    // an exception here goes to the caller"""
J_CATCH = """// Java equivalent: onErrorResume handles only the errors from the steps above it
deliveryLines(reader)
    .<StockEvent>map(l -> new Stocked(l.item()))
    .onErrorResume(e -> Flux.just(new Aborted(e.getMessage())))
    .doOnNext(pantry::save)
    .blockLast();"""

S5 = """Put `catch` below the steps that can fail. It gets each exception from the steps above it. It gets no exception from the steps below it, and none from the collector.

The block of `catch { e -> ... }` can log the exception, emit a last value, or throw the exception again. A flow makes a promise with the name exception transparency. An exception from the code below a step goes to the caller, and no step hides it.

""" + pair(K_CATCH, J_CATCH) + """

`CatchDemo` tears the delivery note after two lines. The output was the same in three runs on the test Mac:

```text
collect flour
collect eggs
onCompletion: cause = java.io.IOException: delivery note torn
catch: java.io.IOException: delivery note torn
collect ABORTED
collect returned normally
```

The exception came from the builder, above `catch`. So `catch` printed it and emitted `ABORTED`, and `collect` returned with no exception. With the argument `collector`, the note is complete, and the save of the eggs fails inside `collect`:

```text
collect flour
collect eggs
onCompletion: cause = java.lang.IllegalStateException: pantry shelf full
the caller got: java.lang.IllegalStateException: pantry shelf full
```

`catch` printed no line. The exception started below it, so it went to the code that called `collect`.

Why not `try` and `catch` around `emit` in the builder? `emit` runs the code of the collector, so that `catch` also gets the exception of the collector. With the argument `try`, the builder does this, and then it emits `ABORTED`:

```text
collect flour
collect eggs
the builder caught: java.lang.IllegalStateException: pantry shelf full
the caller got: IllegalStateException: Flow exception transparency is violated:
Previous 'emit' call has thrown exception java.lang.IllegalStateException: pantry shelf full, but then emission attempt of value 'ABORTED' has been detected.
```

The flow found the `emit` after the exception, and it threw. The `catch` operator knows its position, so use the operator.

If `catch` must cover the save, move the save into `onEach` above `catch`. Then call `collect()` with no block.

Next action: do the box below, and write the lines that you expect for the torn note."""

def catchfig(wide):
    label = ("A chain of four steps: the flow builder, map, catch and collect. An exception from the builder goes down the chain to catch, and "
             "catch gets it. An exception from collect does not go to catch: it goes to the caller of collect.")
    if wide:
        s = Svg(700, 172, label)
        for x, name, hue in ((10, "flow { }", "sky"), (190, "map", "sky"), (370, "catch", "acc"), (550, "collect { }", "sky")):
            s.card(x, 10, 140, 40, name, hue)
        for x in (150, 330, 510):
            s.line(x + 4, 30, x + 34, 30, "ln", head=True)
        s.line(80, 50, 80, 82, "ln-r").line(80, 82, 440, 82, "ln-r").line(440, 82, 440, 56, "ln-r", head=True)
        s.text(260, 102, "the note is torn: catch gets the exception", "cap")
        s.line(620, 50, 620, 118, "ln-r", head=True)
        s.card(490, 124, 200, 40, "the caller of collect", "stone")
        s.text(480, 148, "the save fails: the caller gets it", "cap", "end")
        return s.svg()
    s = Svg(340, 278, label)
    s.card(10, 6, 320, 48, "flow { }", "sky", sub="throws: catch gets the exception")
    s.card(10, 78, 320, 48, "map", "sky")
    s.card(10, 150, 320, 48, "catch", "acc", sub="gets exceptions from the steps above")
    s.card(10, 222, 320, 48, "collect { }", "sky", sub="throws: the caller gets the exception")
    for y in (54, 126, 198):
        s.line(170, y + 2, 170, y + 18, "ln", head=True)
    return s.svg()

FIG5 = figure("`catch` got the exception of the builder above it, and the caller got the exception of the collector",
              "The chain of `CatchDemo`. A solid arrow is the path of a value, and a dashed arrow is the path of an exception.",
              catchfig(True), catchfig(False),
              "From the two modes of `CatchDemo` on the test Mac. The torn note: `catch` printed the `IOException`. The full shelf: the caller got the `IllegalStateException`.")

# ------------------------------------------------------------------ part 7
K_DONE = """lines
    .onCompletion { cause -> log("delivery ended: $cause") }       // each end: it handles no exception
    .catch { e -> emit(StockEvent.Aborted(e.message ?: "error")) }
    .collect { pantry.save(it) }"""
J_DONE = """// Java equivalent: doFinally runs for each end (onComplete, onError or cancel)
lines
    .doFinally(signal -> log("delivery ended: " + signal))
    .onErrorResume(e -> Flux.just(new Aborted(e.getMessage())))
    .doOnNext(pantry::save)
    .blockLast();"""

S6 = """Use `onCompletion { cause -> ... }` for code that must run when the flow ends, for each type of end. It is the `finally` of a flow.

`onCompletion` handles no exception. It gets the cause and runs its block one time, and then the exception goes on down the chain.

""" + pair(K_DONE, J_DONE) + """

`Endings` runs one flow to five different ends. The output was the same in three runs on the test Mac:

```text
1. a normal end
   onCompletion: cause = null
2. the note is torn
   onCompletion: cause = java.io.IOException: delivery note torn
   the caller got: java.io.IOException: delivery note torn
3. the collector fails
   onCompletion: cause = java.lang.IllegalStateException: pantry shelf full
   the caller got: java.lang.IllegalStateException: pantry shelf full
4. the collector stops early, with take(1)
   onCompletion: cause = kotlinx.coroutines.flow.internal.AbortFlowException: Flow was aborted, no more elements needed
   this cause is a CancellationException
5. the note is torn, and onCompletion is below catch
   onCompletion: cause = null
```

Read the causes:

- `null` after a normal end.
- The exception, when a step above failed or when the collector failed. The caller still got the exception.
- A cancellation exception, when the collector stopped early. `take` stops a flow in this way.
- `null` below a `catch` that handled the exception. For that position, the flow ended normally.

So the position decides what `onCompletion` gets. Put it above `catch` when it must get the exception.

A cold flow has one more answer to an exception: `retry(n)` collects the steps above it again. Block 6 of `Endings` fails one time, after `flour`:

```text
6. retry(1): the first try fails after flour
   try 1 starts at the top
   collect flour
   try 2 starts at the top
   collect flour
   collect eggs
```

The second try started at the top, so the collector got `flour` two times. Use `retry` only when the collector can take a value a second time.

Next action: do the box below, and write the cause that you expect for each of the five ends."""

def endfig(wide):
    label = ("Four ends of a flow and the cause that onCompletion got. A normal end: null. The note is torn: an IOException. The collector fails: "
             "an IllegalStateException. take(1) stops the flow early: an AbortFlowException, which is a CancellationException.")
    rows = (("a normal end", "null", None, "acc"), ("the note is torn", "IOException", None, "lilac"),
            ("the collector fails", "IllegalStateException", None, "lilac"),
            ("take(1) stops early", "AbortFlowException", "a CancellationException", "lilac"))
    if wide:
        s = Svg(700, 206, label)
        for i, (end, cause, sub, hue) in enumerate(rows):
            y = 8 + i * 50
            s.card(10, y, 290, 40, end, "stone")
            s.line(304, y + 20, 394, y + 20, "ln", head=True)
            s.card(400, y, 290, 40, cause, hue, sub=sub)
        return s.svg()
    s = Svg(340, 230, label)
    for i, (end, cause, sub, hue) in enumerate(rows):
        s.card(10, 6 + i * 56, 320, 48, end, "stone" if hue != "acc" else "acc", sub="cause: " + cause)
    return s.svg()

FIG6 = figure("With no `catch` above it, `onCompletion` got `null` after the normal end only, and an exception after each other end",
              "Four ends of the flow of `Endings`, and the cause that `onCompletion` printed for each end.",
              endfig(True), endfig(False),
              "From the output of `Endings` on the test Mac, the same in three runs. Below a `catch` that handled the exception, the cause was also `null`.")

# ------------------------------------------------------------------ the record
L = {
 "id": "co-07",
 "format": 2,
 "title": "Flow basics: cold streams and operators",
 "minutes": 70,
 "goal": "By the end, you can write a cold flow with `flow { }`, and say when its body runs and how many times. You can move a blocking step to a different dispatcher with `flowOn`, and handle exceptions with `catch` and `onCompletion`.",
 "before": [
  {"id": "co-01", "idea": "A suspend function can pause, and it holds no thread in that time."},
  {"id": "co-04", "idea": "`Dispatchers.IO` is the dispatcher for blocking calls, and it shares one pool of threads with `Dispatchers.Default`."},
  {"id": "co-05", "idea": "A cancel arrives at a call that pauses, as a `CancellationException`."}
 ],
 "warmup": {
  "q": "A flow fetches an aisle of a shop: three pages with two items each. A program builds the flow, collects it two times, and then collects `take(3)`. How many pages does the shop send in total?",
  "options": ["3: the flow keeps the pages of the first collect", "6: three for each full collect, and `take(3)` uses them again", "8: three, three, and two for `take(3)`", "9: three for each of the three collects"],
  "answer": 2,
  "why": "On the test Mac, `ColdFlow` printed eight `fetching` lines, the same in three runs. A flow from `flow { }` is cold: the build fetched no page, and each collector ran the body from the top. The third item was on page 1, so `take(3)` stopped the flow after two pages."
 },
 "sections": [
  {"h": "A flow runs when a collector reads it, and again for each collector", "body": S0, "figure": FIG0,
   "refs": [{"title": "Asynchronous Flow (Kotlin documentation)", "url": "https://kotlinlang.org/docs/flow.html", "kind": "read"}],
   "try": {"title": "Collect a cold flow three times", "minutes": 3,
    "steps": ["Read `ColdFlow.kt`, and write each `fetching` line that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Change `take(3)` to `take(2)`, and write the number of pages that you expect. Then run it again.",
              "Run the Java twin, a `Flux` with the same pages."],
    "code": demo("ColdFlow"),
    "expect": "The build prints no `fetching` line. Each full collect fetches the pages 0, 1 and 2. `take(3)` fetches the pages 0 and 1, because the third item, cherries, is on page 1. With `take(2)`, the demo fetched only page 0 on the test Mac. The Java twin prints the same `fetching` lines, because a `Flux` is also cold."}},
  {"h": "`emit` returns when the collector is done with the value", "body": S1, "figure": FIG1,
   "refs": [{"title": "Asynchronous Flow: flows are sequential (Kotlin documentation)", "url": "https://kotlinlang.org/docs/flow.html#flows-are-sequential", "kind": "read"}],
   "try": {"title": "Measure how long an emit takes", "minutes": 4,
    "steps": ["Read `EmitWaits.kt`, and write the time that you expect for each `emit`.",
              "Run the command of the box.",
              "Run it with `-Pargs=take`, and find the two lines that do not print.",
              "Run the Java twin in the two modes."],
    "code": demo("EmitWaits"),
    "expect": "On the test Mac, each `emit` returned after 100 to 128 ms: the 100 ms of the collector, and the first `emit` was the slowest. All three items took 348 to 353 ms. With `take`, the second `emit returned` line and the line `the producer reached its end` do not print, and the last line is `the producer made 2 of 3 items`.\n\nThe Java twin prints `next`, `consumed` and `the subscriber is done` in the same order, about 100 ms for each item. With `take`, it also made 2 of 3 items. Your times can be different."}},
  {"h": "Each value goes through all the steps before the next value starts", "body": S2, "figure": FIG2,
   "refs": [{"title": "Flow (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/-flow/", "kind": "docs"}],
   "try": {"title": "Follow one value through the steps", "minutes": 3,
    "steps": ["Read `OperatorOrder.kt`, and write the lines in the order that you expect.",
              "Run the command of the box.",
              "Add `.take(1)` before `.collect`, and write the number of `emit` lines that you expect. Then run it.",
              "Run the Java twin."],
    "code": demo("OperatorOrder"),
    "expect": "The line `pipeline built` comes first. Then the first weight prints at `emit`, `filter`, `map` and `collect`. Then `emit -40` prints with no `filter` line, and then the four lines of the third weight. With `take(1)`, the demo printed one `emit` line on the test Mac: the flow stopped when the collector had its value. The Java twin prints the same order, with `subscribe` in the place of `collect`."}},
  {"h": "`flowOn` moves the steps above it, and the collector stays", "body": S3, "figure": FIG3,
   "refs": [{"title": "flowOn (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/flow-on.html", "kind": "docs"}],
   "try": {"title": "Print the thread of each step", "minutes": 4,
    "steps": ["Read `FlowOnDemo.kt`, and write the thread that you expect for `read`, `parse`, `format` and `save`.",
              "Run the command of the box.",
              "Run it with `-Pargs=low`, and compare the thread of `format`.",
              "Run it with `-Pargs=wrong`. Then run the Java twin."],
    "code": demo("FlowOnDemo"),
    "expect": "`read` and `parse` print `DefaultDispatcher-worker-1`, and `format` and `save` print `main`. With `low`, `format` also prints the worker thread, and `save` stays on `main`. With `wrong`, the demo prints `IllegalStateException: Flow invariant is violated:` and two lines with the two contexts.\n\nThe Java twin prints `boundedElastic-1` for `read` and `parse`, and `single-1` for `format` and `save`. The number of a thread can be different on your computer."}},
  {"h": "`flowOn` puts a buffer of 64 values between two coroutines", "body": S4, "figure": FIG4,
   "refs": [{"title": "buffer (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/buffer.html", "kind": "docs"}],
   "try": {"title": "Count how far the reader runs ahead", "minutes": 4,
    "steps": ["Read `FlowOnBuffer.kt`, and write the count that you expect at line 1, with and without `flowOn`.",
              "Run the command of the box.",
              "Run it with `-Pargs=flowOn`, and compare the three counts and the time.",
              "Run the Java twin, and then run it with `-Pargs=publishOn`."],
    "code": demo("FlowOnBuffer"),
    "expect": "With no argument, the counts are 1, 100 and 200: the reader and the collector take turns. With `flowOn`, the counts were 66, 165 and 200 in each of three runs on the test Mac. The 200 lines took 2,645 to 2,710 ms with no argument, and 2,635 to 2,747 ms with `flowOn`.\n\nThe Java twin printed 1, 100 and 200 with no argument. With `publishOn`, it printed 64, 160 and 200. Its two modes took 2,637 to 2,691 ms. Your times can be different."}},
  {"h": "`catch` gets the exceptions of the steps above it", "body": S5, "figure": FIG5,
   "refs": [{"title": "catch (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/catch.html", "kind": "docs"}],
   "try": {"title": "Tear the note, then fill the shelf", "minutes": 4,
    "steps": ["Read `CatchDemo.kt`, and write each line that you expect for the torn note.",
              "Run the command of the box.",
              "Run it with `-Pargs=collector`. Does `catch` print a line?",
              "Run it with `-Pargs=try`. Then run the Java twin in the three modes."],
    "code": demo("CatchDemo"),
    "expect": "The torn note: `flour` and `eggs`, then `onCompletion` and `catch` print the `IOException`, then `collect ABORTED` and `collect returned normally`. With `collector`, `catch` prints no line, and the caller gets `pantry shelf full`. With `try`, the caller gets `IllegalStateException: Flow exception transparency is violated`.\n\nThe Java twin shows the same reach for `onErrorResume`. Its `try` mode is plain Java with a callback. The producer caught the exception of the consumer, gave it `ABORTED`, and returned normally: no check stopped it."}},
  {"h": "`onCompletion` gets the cause of each end", "body": S6, "figure": FIG6,
   "refs": [{"title": "onCompletion (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/on-completion.html", "kind": "docs"},
            {"title": "retry (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/retry.html", "kind": "docs"}],
   "try": {"title": "End one flow in five different ways", "minutes": 4,
    "steps": ["Read `Endings.kt`, and write the cause that you expect for each of the five ends.",
              "Run the command of the box, and compare the five causes.",
              "Read block 6. How many times does the collector get `flour`?",
              "Run the Java twin, and find the signal of `doFinally` for each end."],
    "code": demo("Endings"),
    "expect": "The causes are `null`, the `IOException`, the `IllegalStateException`, an `AbortFlowException` and `null`. In block 6, `try 1` and `try 2` each start at the top, and `collect flour` prints two times.\n\nThe Java twin printed the signals `onComplete`, `onError`, `cancel`, `cancel` and `onComplete`. For a consumer that fails, Reactor gives `doFinally` the signal `cancel`, and the caller gets the exception. Its block 6 also consumed `flour` two times."}}
 ],
 "analogy": "A recipe card for lemon cake cooks nothing. The card can stay in a drawer for a year. When a person cooks from it, the steps run from the top. Two persons who cook from one card make two cakes. That is a cold flow and its collectors.\n\nThe delivery note is a second picture. A helper reads the note at the bench by the front door, and puts each line on a shelf with 64 places. The cook takes the lines from the shelf, one at a time, and fills the pantry. That is `flowOn` with its buffer.\n\nThe picture breaks at the cake. A second cake is food. A second run of a flow is a second set of requests to the shop, and no warning tells you.",
 "in_your_world": "You meet a cold flow each time a library returns `Flow`. Examples are a database query, a client that reads a web service page by page, and a file reader. Each `collect` runs the work again, so two collectors cost two queries. A repository function that returns `Flow` can have `flowOn(Dispatchers.IO)` inside. Then its blocking driver stays away from the thread of the caller, and no caller must think of it. In a job that imports a file, `catch` is the place for the error report, and `onCompletion` is the place for the cleanup.",
 "mistake": "The usual mistake is a `catch` that must cover the collector: `lines.catch { log(it) }.collect { pantry.save(it) }`. The code is correct in a test with a good database. When the save fails, `catch` does not get the exception, and the import stops with an exception that no code expected. In `CatchDemo`, the caller got `pantry shelf full` and `catch` printed no line. Move the save into `onEach` above `catch`, or let the exception of the save go to the caller on purpose.",
 "compare": {
  "title": "Put a delivery in the pantry: Flux and Flow",
  "java": {"title": "DeliveryImport.java", "src": "Flux<StockEvent> putAway(LineReader reader) {\n    return Flux.<DeliveryLine>generate(sink -> {                 // 1. a cold source, pulled on demand\n            String line = reader.readLine();\n            if (line == null) sink.complete(); else sink.next(parseLine(line));\n        })\n        .subscribeOn(Schedulers.boundedElastic())                // 2. the blocking read runs on a different thread\n        .<StockEvent>map(l -> new Stocked(l.item()))\n        .doFinally(signal -> log(\"delivery ended: \" + signal))  // 3. each end\n        .onErrorResume(e -> Flux.just(new Aborted(e.getMessage())));   // 4. errors from the steps above only\n}"},
  "kotlin": {"title": "DeliveryImport.kt", "src": "fun putAway(reader: LineReader): Flow<StockEvent> =\n    flow {                                                     // 1. a cold source: a usual loop\n        while (true) emit(parseLine(reader.readLine() ?: break))\n    }\n        .flowOn(Dispatchers.IO)                                // 2. the blocking read runs on a different thread\n        .map<DeliveryLine, StockEvent> { StockEvent.Stocked(it.item) }\n        .onCompletion { cause -> log(\"delivery ended: $cause\") } // 3. each end\n        .catch { e -> emit(StockEvent.Aborted(e.message ?: \"error\")) }   // 4. exceptions from the steps above only"},
  "note": "The two versions have the same four steps, and the two are cold. The source is the largest difference. Reactor needs a generator callback with a sink, because a `Flux` source must answer `request(n)`. A flow source is a usual loop: `emit` pauses until the collector is ready. In `EmitWaits`, each `emit` took 100 to 128 ms for a collector of 100 ms.\n\nThe threads are different too. In the Java twin of `FlowOnDemo`, the last step ran on the thread `single-1` of `publishOn`. With `flowOn`, the collector stayed on `main` in each mode.\n\nThe error operators have the same reach: `catch` and `onErrorResume` handle only the steps above them. `onCompletion` and `doFinally` run for each end. For a consumer that fails, `doFinally` printed the signal `cancel`, and `onCompletion` got the exception."
 },
 "worked": {
  "title": "Write a price list to a file, one line at a time",
  "steps": [
   {"say": "A program writes the full price list of the grocer to a file. It loads each item of each page into one list, and then it writes. So the program holds all the items in memory, and the file stays empty until the last page arrives.",
    "code": "suspend fun exportPrices(aisle: String, out: Path) {\n    val all = mutableListOf<Item>()\n    var cursor: String? = null\n    do {\n        val page = shop.page(aisle, cursor)\n        all += page.items                          // each item stays in memory\n        cursor = page.nextCursor\n    } while (cursor != null)\n    withContext(Dispatchers.IO) {\n        Files.write(out, all.filter { it.priceCents > 0 }.map(::format))\n    }\n}", "lang": "kotlin",
    "alt_code": "// Java equivalent of the same design: collect all the items, then write\nvoid exportPrices(String aisle, Path out) throws IOException {\n    List<Item> all = new ArrayList<>();\n    String cursor = null;\n    do {\n        ItemPage page = shop.page(aisle, cursor);\n        all.addAll(page.items());                  // each item stays in memory\n        cursor = page.nextCursor();\n    } while (cursor != null);\n    Files.write(out, all.stream().filter(i -> i.priceCents() > 0).map(Export::format).toList());\n}", "alt_lang": "java"},
   {"say": "Make the source a cold flow. `emit` returns when the collector is done with the item, so the loop asks for the next page only when the writer is ready. `ColdFlow` showed this: `take(3)` fetched two pages of three.",
    "code": "// 1. the source: one page at a time\nfun aisleItems(aisle: String): Flow<Item> = flow {\n    var cursor: String? = null\n    do {\n        val page = shop.page(aisle, cursor)\n        page.items.forEach { emit(it) }\n        cursor = page.nextCursor\n    } while (cursor != null)\n}", "lang": "kotlin",
    "alt_code": "// 1. the source: one page at a time\nFlux<Item> aisleItems(String aisle) {\n    return shop.page(aisle, null)\n        .expand(p -> p.nextCursor() == null ? Mono.empty() : shop.page(aisle, p.nextCursor()))\n        .flatMapIterable(ItemPage::items);\n}", "alt_lang": "java"},
   {"say": "Build the chain with intermediate operators, and write in the collector. The write to the file blocks, and it is in the collector. `flowOn` cannot move it: in `FlowOnDemo`, `save` stayed on `main` in each mode. So put `withContext(Dispatchers.IO)` around the terminal call.",
    "code": "suspend fun exportPrices(aisle: String, out: Path) =\n    withContext(Dispatchers.IO) {                    // 3. the blocking writes of the collector run on IO\n        Files.newBufferedWriter(out).use { writer ->\n            aisleItems(aisle)\n                .filter { it.priceCents > 0 }        // 2. build: no code runs here\n                .map(::format)\n                .collect { line -> writer.write(line); writer.newLine() }   // runs it, one line at a time\n        }\n    }", "lang": "kotlin",
    "alt_code": "void exportPrices(String aisle, Path out) throws IOException {\n    try (BufferedWriter writer = Files.newBufferedWriter(out)) {\n        aisleItems(aisle)\n            .filter(i -> i.priceCents() > 0)             // 2. build: no code runs here\n            .map(Export::format)\n            .publishOn(Schedulers.boundedElastic())      // 3. the blocking writes run on a different thread\n            .doOnNext(line -> write(writer, line))\n            .blockLast();                                //    runs it\n    }\n}", "alt_lang": "java"},
   {"say": "A price list with half of its lines must not look complete. Delete the file when the flow ends with an exception. `onCompletion` gets the cause, and the exception still goes to the caller. In `Endings`, the caller got the exception in block 2 and in block 3.",
    "code": "            aisleItems(aisle)\n                .filter { it.priceCents > 0 }\n                .map(::format)\n                .onCompletion { cause -> if (cause != null) Files.deleteIfExists(out) }   // 4. no half file\n                .collect { line -> writer.write(line); writer.newLine() }", "lang": "kotlin",
    "alt_code": "        aisleItems(aisle)\n            .filter(i -> i.priceCents() > 0)\n            .map(Export::format)\n            .publishOn(Schedulers.boundedElastic())\n            .doOnNext(line -> write(writer, line))\n            .doOnError(e -> deleteQuietly(out))            // 4. no half file\n            .blockLast();", "alt_lang": "java"},
   {"say": "Why does the function not return a `List<String>` from `toList()`? A terminal operator in the function runs the full flow at the call, and holds each line in memory. A function that returns `Flow<String>` lets the caller write the lines, take the first ten, or stop early.", "code": "", "lang": ""}
  ]
 },
 "lab": {
  "title": "An aisle of a shop, a reader of delivery notes and a stock report",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/PantryModel.kt", f"{lab}/main/{P}/PantryFlows.kt"],
  "run": "./gradlew :coroutines:test --tests 'workbench.coroutines.l07.*'",
  "steps": [
   "Read `PantryModel.kt`: `GroceryShop` gives one page of an aisle, `LineReader` blocks, and `StockEvent` has two types. Run the tests: on the test Mac, seven of eight failed.",
   "Write `aisleItems` in `PantryFlows.kt` with `flow { }`. Start with the cursor `null`, emit each item, and stop when `nextCursor` is `null`.",
   "Repair `deliveryLines`: remove the `withContext`, and add `.flowOn(io)` below the builder.",
   "Write `stockReport` as a chain with no `try`: `map` each line to `Stocked`, then `onCompletion { onDone(it) }`, then `catch`.",
   "Run the tests two times, and write the result of each run."
  ],
  "hints": [
   "For `aisleItems`, a loop `do { ... } while (cursor != null)` inside `flow { }` is sufficient. `emit` returns when the collector is done, so `take(3)` stops the loop before the next call of `shop.page`.",
   "`catch` can emit `Aborted` only into a flow of the sealed type. Write `.map<DeliveryLine, StockEvent> { StockEvent.Stocked(it.item) }`.",
   "Put `onCompletion` above `catch`. There it gets the exception of the lines. Below `catch` it gets `null`, as block 5 of `Endings` showed."
  ],
  "done_when": "All eight tests in `FlowBasicsTest` pass in two runs in sequence."
 },
 "drill": {
  "title": "Write a blocking file as a flow from memory",
  "minutes": 4,
  "prompt": "Close this page. Write `fun shoppingList(reader: LineReader): Flow<ListItem>`. It reads lines with the blocking `reader.readLine()` on `Dispatchers.IO`, and `readLine` returns `null` at the end. It parses each line with `parseItem(line)`, and it drops each item with the quantity 0.\n\nIf a read or a parse fails, the flow emits `ListItem.INVALID_FILE` one time and ends. Compare your code with the answer.",
  "answer": {"lang": "kotlin", "src": "fun shoppingList(reader: LineReader): Flow<ListItem> =\n    flow {\n        while (true) {\n            val line = reader.readLine() ?: break\n            emit(parseItem(line))\n        }\n    }\n        .flowOn(Dispatchers.IO)                        // the blocking reads, and no step below\n        .filter { it.quantity != 0L }\n        .catch { emit(ListItem.INVALID_FILE) }        // exceptions from the steps above only",
             "alt": {"lang": "java", "title": "Java equivalent", "src": "// Java equivalent with Reactor\nFlux<ListItem> shoppingList(LineReader reader) {\n    return Flux.<ListItem>generate(sink -> {\n            String line = reader.readLine();\n            if (line == null) sink.complete(); else sink.next(parseItem(line));\n        })\n        .subscribeOn(Schedulers.boundedElastic())     // the blocking reads\n        .filter(i -> i.quantity() != 0)\n        .onErrorResume(e -> Flux.just(ListItem.INVALID_FILE));   // errors from the steps above only\n}"}}
 },
 "recap": [
  "A flow from `flow { }` is cold: the build runs no code, and the body runs from the top for each collector.",
  "`emit` returns when the collector is done with the value, so a slow collector makes the producer slow, and `take` stops the producer.",
  "An intermediate operator such as `map` returns a new flow at once. A terminal operator such as `collect` runs the flow, and each value goes through all the steps in turn.",
  "A flow runs in the context of its collector. `flowOn` moves the steps above it, with a buffer of 64 values between two coroutines.",
  "`catch` gets the exceptions of the steps above it only. Do not put `try` and `catch` around `emit`.",
  "`onCompletion` gets the cause of each end, and `null` only after a normal end. `retry` runs the cold flow again from the top."
 ],
 "quiz": [
  {"q": "What does this code print?\n\n```kotlin\nval f = flow { println(\"start\"); emit(1); emit(2) }\nprintln(\"built\")\nf.collect { println(it) }\nf.take(1).collect { println(it) }\n```\n\n```java\n// Java equivalent with Reactor\nFlux<Integer> f = Flux.defer(() -> { System.out.println(\"start\"); return Flux.just(1, 2); });\nSystem.out.println(\"built\");\nf.subscribe(System.out::println);\nf.take(1).subscribe(System.out::println);\n```",
   "options": ["`built`, `start`, `1`, `2`, `start`, `1`", "`start`, `built`, `1`, `2`, `1`", "`built`, `start`, `1`, `2`, `1`", "`start`, `1`, `2`, `built`, `start`, `1`"],
   "answer": 0,
   "why": "The build of a flow runs no code, so `built` comes first. Each collector runs the body from the top, so `start` prints two times. `take(1)` stops the flow after the first value. `ColdFlow` showed the same three facts with the pages of a shop."},
  {"q": "A job runs `lines.map { parseLine(it) }.catch { emit(FALLBACK) }.collect { pantry.save(it) }`. `pantry.save` throws on the third line. What occurs?",
   "options": ["`catch` emits `FALLBACK`, and the import goes on", "The exception goes to the caller of `collect`, and `catch` does not get it", "The flow sends the third line a second time", "`collect` returns normally, and the exception is lost"],
   "answer": 1,
   "why": "`catch` gets only the exceptions of the steps above it. `save` runs in the collector, below `catch`. In `CatchDemo` with the argument `collector`, `catch` printed no line and the caller got `pantry shelf full`. Move the save into `onEach` above `catch` if the fallback must cover it."},
  {"q": "In `runBlocking` on the thread `main`, a program collects `flow { A }.map { B }.flowOn(Dispatchers.IO).filter { C }.collect { D }`. Where do A, B, C and D run?",
   "options": ["All four on IO", "A on IO, and B, C and D on `main`", "A and B on IO, and C and D on `main`", "A, B and C on IO, and D on `main`"],
   "answer": 2,
   "why": "`flowOn` changes the context of the steps above it: the builder and the first `map`. The steps below it and the collector stay in the context of the collector. In `FlowOnDemo`, `read` and `parse` ran on a worker thread, and `format` and `save` ran on `main`."},
  {"q": "A reader emits 200 lines with no wait, and the chain has `.flowOn(Dispatchers.IO)`. The collector takes 10 ms for each line. How many lines did the reader read when the collector is done with line 1?",
   "options": ["1 line: the reader and the collector take turns", "200 lines: with `flowOn`, the reader does not wait", "0 lines: the reader starts after the first save", "66 lines: the buffer of `flowOn` is full"],
   "answer": 3,
   "why": "`flowOn` puts a buffer of 64 values between the reader and the collector. `FlowOnBuffer` counted 66 lines in each of three runs: one with the collector, 64 in the buffer, and one in an `emit` that waited. With no `flowOn`, the count was 1."},
  {"q": "This code runs, and no code subscribes to `f`. What does the log show?\n\n```java\nFlux<String> f = Flux.just(\"flour\").map(s -> { log(s); return s; });\n```\n\n```kotlin\n// Kotlin equivalent: a flow that no code collects\nval f = flowOf(\"flour\").map { log(it); it }\n```",
   "options": ["`flour`, one time, from the call of `map`", "No line", "`flour`, one time for each operator of the chain", "An error, because a `Flux` needs a subscriber"],
   "answer": 1,
   "why": "A `Flux` is cold: operators only build, and the work starts with `subscribe`. A flow has the same rule, with a terminal operator in the place of `subscribe`. In `OperatorOrder`, the line `pipeline built` printed before each line of a step.",
   "from": "rx-02"}
 ],
 "flashcards": [
  {"front": "When does the body of `flow { }` run?", "back": "Each time a terminal operator collects the flow, from the top. The build of the flow runs no code."},
  {"front": "What is the difference between an intermediate operator and a terminal operator?", "back": "An intermediate operator (`map`, `filter`, `take`) returns a new flow at once. A terminal operator (`collect`, `toList`, `first`) is a suspend function that runs the flow."},
  {"front": "When does `emit` return in a flow with no `flowOn`?", "back": "When the collector is done with the value. In `EmitWaits`, each `emit` took 100 to 128 ms for a collector of 100 ms."},
  {"front": "What does `.flowOn(Dispatchers.IO)` move?", "back": "The steps above it. The steps below it and the collector stay in the context of the collector."},
  {"front": "What is between the two sides of `flowOn`?", "back": "A buffer of 64 values, between two coroutines. In `FlowOnBuffer`, the reader read 66 lines before the collector saved line 1."},
  {"front": "Does `.catch { }` get an exception that `collect { }` throws?", "back": "No. It gets only the exceptions of the steps above it. The exception of the collector goes to the caller."},
  {"front": "Which cause does `onCompletion` get when the collector uses `take(1)`?", "back": "A cancellation exception (`AbortFlowException`). It gets `null` only after a normal end."}
 ],
 "terms": [
  {"term": "Flow", "plain": "A stream of values that a collector gets one at a time, through suspend calls."},
  {"term": "Cold flow", "plain": "A flow that runs its code only when a collector reads it, from the start, one time for each collector."},
  {"term": "Collector", "plain": "The code that reads a flow, with a terminal operator such as `collect`."},
  {"term": "Intermediate operator", "plain": "An operator that returns a new flow and runs no code of it, such as `map` or `filter`."},
  {"term": "Terminal operator", "plain": "A suspend function that runs the flow and reads its values, such as `collect` or `toList`."},
  {"term": "Backpressure", "plain": "The effect that a slow reader makes the producer slow. In a flow, `emit` waits for the collector."},
  {"term": "Context preservation", "plain": "The rule that a flow runs in the context of its collector. Only `flowOn` changes the context of the steps above it."},
  {"term": "Exception transparency", "plain": "The rule that a flow does not catch and hide an exception from the code below a step."}
 ],
 "explain_back": {
  "prompt": "The pantry program of a friend ends with `.catch { log(\"import failed\", it) }.collect { pantry.save(it) }`. The database of the pantry stopped, and the import ended with an exception that the log does not show. The friend thinks that `catch` has a bug. Tell the friend the cause, and how to change the code.",
  "answer": "`catch` gets only the exceptions of the steps above it. The save runs in the block of `collect`, which is below `catch`, so the exception of the database went to the code that called `collect`. That is the rule of a flow: it does not hide an exception from the code below a step. If the log must show this exception too, move the save above `catch`, into `onEach`, and call `collect()` with no block. If the program must stop when the database stops, keep `catch` for the errors of the file, and let the exception of the save go to the caller."
 },
 "deeper": {
  "minutes": 10,
  "body": "Is a flow a `Sequence`? A `Sequence` is also lazy, and it also runs its steps again for each reader. The difference is the wait. The [documentation](https://kotlinlang.org/docs/flow.html) shows that a sequence which waits blocks its thread. The builder and the steps of a flow are suspend code, so they pause and hold no thread, and a cancel can stop them. Use a `Sequence` for work that does not wait.\n\nThe builders are different in one detail. The documentation says that `flow { }` checks for a cancel at each `emit`, and that most other operators do no such check. So a long `asFlow()` in a loop that never pauses does not stop at a cancel. Its section on [cancellation checks](https://kotlinlang.org/docs/flow.html#flow-cancellation-checks) gives the answer: add `.cancellable()`.\n\nThe check of `emit` is strict for a reason. Each step runs in one coroutine, and no other coroutine calls the step below it at the same time. So `map` and `filter` need no lock. For a producer that emits from more than one coroutine, the library has `channelFlow { }` and `callbackFlow { }`. The lesson on channels uses them.\n\nThe documentation of the [`Flow` interface](https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/-flow/) says that the interface is not stable for inheritance. Write a flow with the builders, and do not implement `Flow` in a class of your own.\n\n`buffer()`, `conflate()` and `collectLatest` change the turns of the producer and the collector on purpose. The lesson on channels measures them. The track Kotlin Flow in depth builds a flow from two interfaces, and then explains each check of `flow { }`."
 },
 "sources": [
  {"title": "Asynchronous Flow (Kotlin documentation)", "url": "https://kotlinlang.org/docs/flow.html"},
  {"title": "Flow (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/-flow/"},
  {"title": "flowOn (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/flow-on.html"},
  {"title": "catch (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/catch.html"},
  {"title": "onCompletion (kotlinx.coroutines API)", "url": "https://kotlinlang.org/api/kotlinx.coroutines/kotlinx-coroutines-core/kotlinx.coroutines.flow/on-completion.html"}
 ]
}
out = ROOT / "content/lessons/co-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
