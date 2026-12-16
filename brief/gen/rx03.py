"""Lesson rx-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/rx03.py

Each number and each output in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5, Reactor 3.8.8). The runs are listed in brief/retrofit/rx-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, figure, tw

lab = "labs/reactive/src"
P = "java/workbench/reactive/l03"
K = "kotlin/workbench/reactive/l03"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :reactive:demo -Pmain=workbench.reactive.l03.{name}"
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

# Two helpers that the kit (fig2.py) does not have: a sequence between two parties, and a time line with lanes.
def seq(wide, left, right, rows, label):
    """rows: ("call", text) goes left to right as a solid line, ("signal", text) goes right to left
    as a dashed line, ("note", text) is the one accent card."""
    W = 700 if wide else 340
    xl, xr, hw = (150, 550, 230) if wide else (66, 274, 122)
    H = 52 + sum(54 if k == "note" else 30 for k, _ in rows) + 10
    s = Svg(W, H, label)
    s.line(xl, 46, xl, H - 4, "axis").line(xr, 46, xr, H - 4, "axis")
    s.card(xl - hw / 2, 8, hw, 38, left, "sky").card(xr - hw / 2, 8, hw, 38, right, "stone")
    y = 52
    for kind, text in rows:
        if kind == "note":
            w = tw(text) + 26
            s.card(W / 2 - w / 2, y + 14, w, 30, text, "acc")
            y += 54
            continue
        y += 30
        s.text(W / 2, y - 7, text, "cap")
        if kind == "call":
            s.line(xl, y, xr - 4, y, "ln", head=True)
        else:
            s.line(xr, y, xl + 4, y, "ln-r", head=True)
    return s.svg()

def timeline(wide, span, ticks, lanes, label):
    """Lanes on one time scale, in ms. lanes: (name, [(ms, text, hue, mode)]). mode "c" puts the card
    with its centre at the time, and mode "l" puts its left edge at the time."""
    n = len(lanes)
    if wide:
        x0, x1, row, top = 180, 680, 48, 54
        s = Svg(700, top + (n - 1) * row + 30, label)
        X = lambda ms: x0 + ms * (x1 - x0) / span
        for ms in ticks:
            s.line(X(ms), 24, X(ms), top + (n - 1) * row + 22, "axis")
            s.text(X(ms), 16, f"{ms} ms", "cap mute")
        for i, (name, marks) in enumerate(lanes):
            yc = top + i * row
            s.text(10, yc + 4.5, name, "lbl", "start")
            s.line(x0, yc, 690, yc, "axis")
            for ms, text, hue, mode in marks:
                w = max(26, tw(text) + 16)
                s.card(X(ms) - (w / 2 if mode == "c" else 0), yc - 14, w, 28, text, hue)
        return s.svg()
    x0, x1, row, top = 14, 326, 64, 30
    s = Svg(340, top + n * row, label)
    X = lambda ms: x0 + ms * (x1 - x0) / span
    for ms in ticks[::2]:
        s.text(max(X(ms), 24), 15, f"{ms} ms", "cap sm mute")
    for i, (name, marks) in enumerate(lanes):
        y = top + i * row
        s.text(x0, y + 16, name, "lbl", "start")
        s.line(x0, y + 40, x1, y + 40, "axis")
        for ms, text, hue, mode in marks:
            w = max(24, tw(text) + 14)
            s.card(X(ms) - (w / 2 if mode == "c" else 0), y + 27, w, 26, text, hue)
    return s.svg()

# ------------------------------------------------------------------ part 1
J_MF = """Flux.range(1, 10)
        .doOnRequest(n -> System.out.println("  oven asked for " + n))
        .filter(loaf -> loaf % 3 == 0)               // only every third loaf has seeds
        .map(loaf -> "sliced loaf-" + loaf)
        .take(2)                                     // we only want two
        .subscribe(s -> System.out.println("got " + s));"""
K_MF = """Flux.range(1, 10)
    .doOnRequest { n -> println("  oven asked for $n") }
    .filter { loaf -> loaf % 3 == 0 }                // only every third loaf has seeds
    .map { loaf -> "sliced loaf-$loaf" }
    .take(2)                                         // we only want two
    .subscribe { s -> println("got $s") }"""

S0 = """Use `map` for a quick calculation on each item, and use `filter` to remove items. The two operators are synchronous: your function gets one item and returns before the next item comes.

""" + pair(J_MF, K_MF) + """

`doOnRequest` prints each request that goes up through it. On the test Mac, `MapFilterDemo` printed:

```text
  oven asked for 2
got sliced loaf-3
got sliced loaf-6
```

`take(2)` sent one request for 2 loaves. The oven sent 6 loaves for that request, because a loaf that `filter` removes does not count. `filter` gets a replacement for each loaf that it removes.

In this chain, the oven and `filter` use a shortcut of Reactor. `filter` returns "not passed" in the same call, and no new request goes up. The operator `hide()` turns such shortcuts off. With `hide()` before the `filter`, a copy of the chain printed five requests: 2, 1, 1, 1 and 1.

Two rules apply to the function that you give to `map`:

1. It cannot return `null`. The second chain of the Java demo failed with `NullPointerException: The mapper [...] returned a null value.`
2. It must be quick, and it must not block. The next item waits until your function returns.

To skip an item, use `handle` in place of `map`. The Kotlin twin of the demo does that, and it printed only `made dark bread`.

Next action: run the box below, and write the number of requests before you read the output."""

L0 = ("The chain from left to right: the oven, filter and take(2). take(2) sends one request for 2 loaves up to the oven. The oven sends "
      "the loaves 1 to 6. filter removes the loaves 1, 2, 4 and 5. take(2) gets the loaves 3 and 6.")
def loaves(wide):
    """The loaves go down the chain (solid arrows), and the one request goes up around filter (dashed arrow)."""
    cards = (("Oven sends 6", "loaves 1, 2, 3, 4, 5, 6", "peach"), ("filter removes 4", "loaves 1, 2, 4, 5", "acc"),
             ("take(2) gets 2", "loaves 3, 6", "mint"))
    if wide:
        s = Svg(700, 124, L0)
        for i, (t, sub, hue) in enumerate(cards):
            s.card(10 + i * 240, 8, 200, 56, t, hue, sub=sub)
        s.line(214, 36, 245, 36, "ln", True).line(454, 36, 485, 36, "ln", True)
        s.line(590, 70, 590, 98, "ln-r").line(590, 98, 434, 98, "ln-r").line(266, 98, 110, 98, "ln-r").line(110, 98, 110, 70, "ln-r", True)
        s.text(350, 102.5, "request(2), one time", "lbl")
        return s.svg()
    s = Svg(340, 268, L0)
    for i, (t, sub, hue) in enumerate(cards):
        s.card(40, 8 + i * 100, 240, 52, t, hue, sub=sub)
    s.line(110, 64, 110, 103, "ln", True).line(110, 164, 110, 203, "ln", True)
    s.line(284, 234, 310, 234, "ln-r").line(310, 234, 310, 34, "ln-r").line(310, 34, 286, 34, "ln-r", True)
    s.text(302, 188, "request(2), one time", "cap", "end")
    return s.svg()

FIG0 = figure("One request for 2 loaves made the oven send 6, because filter removed 4",
              "The loaves go down the chain from the oven, and the request goes up to the oven. The `map` step changes no count, so it is not here.",
              loaves(True), loaves(False),
              "One run of `MapFilterDemo` on the test Mac, with a counter after the oven in a copy of the demo. The Kotlin twin printed the same three lines.")

# ------------------------------------------------------------------ part 2
J_MAP = """Flux<Mono<String>> forms = cakes.map(cake -> ice(cake));       // no cake is iced
Flux<String> iced = cakes.flatMap(cake -> ice(cake));           // each cake is iced"""
K_MAP = """val forms: Flux<Mono<String>> = cakes.map { cake -> ice(cake) }       // no cake is iced
val iced: Flux<String> = cakes.flatMap { cake -> ice(cake) }           // each cake is iced"""

S1 = """Use `flatMap` when your function returns a `Mono` or a `Flux`. With `map`, the same function gives you a stream of `Mono` objects, and no work starts.

In the bakery, `ice(cake)` is the icing machine. It returns a `Mono<String>` that completes when the cake has its icing:

""" + pair(J_MAP, K_MAP) + """

A `Mono` with no subscriber does no work. `map` puts each `Mono` on the stream as an item, and nothing subscribes to it. The type shows the fault: `Flux<Mono<String>>`.

`flatMap` does three things:

1. It calls your function for each item. The publisher that the function returns is the inner publisher.
2. It subscribes to each inner at once. It does not wait for the inner before it.
3. It sends each result downstream when the result arrives.

`MapVsFlatMapDemo` sends the cakes 3, 1 and 2 at one time, and cake `i` takes `i` x 100 ms. On the test Mac, one run printed:

```text
map:     3 items of type Mono, icing started for 0 cakes
  cake 1 is iced after 113 ms
  cake 2 is iced after 214 ms
  cake 3 is iced after 314 ms
flatMap: [cake 1, cake 2, cake 3], icing started for 3 cakes
```

The three jobs ran at the same time, so the last cake came after 314 ms and not after 600 ms. The output order is the order of completion, not the input order. The Javadoc of `flatMap` says that the operator "does not necessarily preserve original ordering".

In three runs, the first cake came after 107 to 114 ms and the last cake after 310 to 314 ms. These times change with the load on the computer.

One failure ends the stream. In a scratch run with three inners, the first inner failed after 50 ms. `flatMap` cancelled the other two and sent the error downstream.

Next action: run the box below, and write the output order before you read the output."""

ROWS1 = [("Cake 3, first in", 314, "314 ms", "mint"), ("Cake 1, second in", 113, "113 ms", "mint"), ("Cake 2, third in", 214, "214 ms", "mint")]
ROWS1P = [("Cake 3, first in", 314, "314 ms", "mint"), ("Cake 1, second in", 113, "113 ms", "mint"), ("Cake 2, third in", 214, "214 ms", "mint")]
L1 = ("Time from subscribe to each cake with flatMap, in the order of the input. Cake 3, the first in: 314 ms. "
      "Cake 1, the second in: 113 ms, the first out. Cake 2, the third in: 214 ms.")
FIG1 = figure("Cakes 3, 1 and 2 went in at one time, and cake 1 came out first, after 113 ms",
              "Each bar is the time from subscribe to one cake, in ms. The rows are in the order of the input.",
              bars(ROWS1, 314, L1, 1), bars(ROWS1P, 314, L1, 1, wide=False),
              "One run of `MapVsFlatMapDemo` on the test Mac, with Reactor 3.8.8. Three runs gave 107 to 114 ms for cake 1 and 310 to 314 ms for cake 3. The times change with the load.")

# ------------------------------------------------------------------ part 3
J_FM4 = """Flux<String> iced = cakes.flatMap(cake -> ice(cake), 4);   // 4 cakes at the machine at most"""
K_FM4 = """// the lambda stays in the parentheses when a second argument follows it
val iced: Flux<String> = cakes.flatMap({ cake -> ice(cake) }, 4)   // 4 cakes at the machine at most"""

S2 = """Give `flatMap` a second argument when the inner calls a shared service. `flatMap(f, 4)` keeps four inners in flight at most. With no second argument, the limit is 256.

""" + pair(J_FM4, K_FM4) + """

The limit works through demand. `FlatMapThreadsDemo` prints the requests that each operator sends to a source of six items. On the test Mac, it printed:

```text
  flatMap(f)    requests: 256
  flatMap(f, 2) requests: 2 1 1 1 1
  concatMap(f)  requests: 1 1 1 1 1 1
```

`flatMap` first requests as many items as its limit. Then it requests one more item for each inner that completes. With a limit of 2, the source cannot send item 3 before one of the first two inners ends.

`flatMap` makes no threads. The first two parts of the demo print the thread of each result:

```text
1. synchronous inners:
  iced cake 1 on main
  iced cake 2 on main
  iced cake 3 on main
2. asynchronous inners (Mono.delay runs on Reactor's parallel scheduler):
  iced cake 3 on parallel-3
  iced cake 2 on parallel-2
  iced cake 1 on parallel-1
```

In part 1, each inner is a `Mono.fromCallable`, and the three inners ran on `main`, one after the other. In part 2, each inner is a `Mono.delay`: a timer that ends on a thread of Reactor. So the work at the same time comes from the inner publishers, such as a timer or a network call that does not block. `flatMap` only subscribes to many inners before the first one ends.

How large is the effect of the limit? A scratch run on the test Mac sent 600 calls of 120 ms through `flatMap`. With no limit, 256 calls were in flight at one time, and the run took 385 to 391 ms. With a limit of 10, 10 calls were in flight, and the run took about 7.6 seconds.

Next action: run the box below, and write the three request lines before you read the output."""

SEQ_ROWS = [("call", "request(2)"), ("signal", "onNext(1), onNext(2)"), ("note", "2 inners in flight: the limit"),
            ("call", "request(1), after one inner completes"), ("signal", "onNext(3)")]
L2 = ("A sequence between flatMap with a limit of 2 and its source. flatMap sends request(2). The source sends items 1 and 2. "
      "Two inners are in flight, which is the limit. After one inner completes, flatMap sends request(1), and the source sends item 3.")
FIG2 = figure("With a limit of 2, flatMap asked the source for 2 items, and then for 1 item four times",
              "The first messages between `flatMap(f, 2)` and a source of six items. A solid line is a request, and a dashed line is an item.",
              seq(True, "flatMap(f, 2)", "The source: range(1, 6)", SEQ_ROWS, L2),
              seq(False, "flatMap", "The source", [(k, "request(1), after one ends" if t.startswith("request(1)") else t) for k, t in SEQ_ROWS], L2),
              "`FlatMapThreadsDemo` on the test Mac printed `2 1 1 1 1` in three runs of three. With no limit it printed `256`, and `concatMap` printed `1` six times.")

# ------------------------------------------------------------------ part 4
S3 = """Use `concatMap` when each step must start after the step before it ends. Use `flatMapSequential` when only the order of the output matters.

`OrderingDemo` sends the items 3, 1 and 2 through three operators, and item `i` takes `i` x 100 ms. On the test Mac, one run printed:

```text
flatMap           -> [1, 2, 3] in about 300 ms, items after [105, 207, 312] ms
concatMap         -> [3, 1, 2] in about 600 ms, items after [308, 414, 624] ms
flatMapSequential -> [3, 1, 2] in about 300 ms, items after [313, 313, 313] ms
```

`concatMap` subscribes to one inner at a time. It requests one item, waits until the inner of that item completes, and then requests the next item. The times add up: 300, then 100, then 200 ms.

`flatMapSequential` subscribes to all inners at once, as `flatMap` does. It holds a result until all the results before it are out. Items 1 and 2 were ready after about 100 and 200 ms, and they waited for item 3. That has two costs:

- Memory: a result that is ready early waits in a buffer.
- Head-of-line blocking: one slow item at the front holds all the items behind it.

`flatMapSequential` puts the results in order. It does not put the work in order. A tall cake needs `concatMap`, because the second layer goes on only after the first layer is firm. With `flatMapSequential` in the task of this lesson, the test counted four layers in work at one time.

| You need | Use |
|---|---|
| Calls that do not depend on each other, in any order | `flatMap(f, n)` |
| Output in the input order, and calls at the same time | `flatMapSequential(f, n)` |
| One call at a time, each after the call before it | `concatMap(f)` |

Next action: run the box below, and write the order and the time for each operator before you read the output."""

def order(wide):
    label = ("A time line with three lanes, for the items 3, 1 and 2. flatMap sent 1 after 105 ms, 2 after 207 ms and 3 after 312 ms. "
             "concatMap sent 3 after 308 ms, 1 after 414 ms and 2 after 624 ms. flatMapSequential sent 3, 1 and 2 together after 313 ms.")
    lanes = [("flatMap", [(105, "1", "mint", "c"), (207, "2", "mint", "c"), (312, "3", "mint", "c")]),
             ("concatMap", [(308, "3", "mint", "c"), (414, "1", "mint", "c"), (624, "2", "mint", "c")]),
             ("flatMapSequential", [(313, "3, 1, 2", "acc", "c")])]
    return timeline(wide, 700, [0, 100, 200, 300, 400, 500, 600], lanes, label)

FIG3 = figure("flatMapSequential kept the input order, and it sent all three items after 313 ms",
              "One lane for each operator. A card marks the time when its items came out. The input was 3, 1, 2.",
              order(True), order(False),
              "One run of `OrderingDemo` on the test Mac. Four runs gave 302 to 309 ms for the first item of `concatMap` and 608 to 624 ms for its last item. The times change with the load.")

# ------------------------------------------------------------------ part 5
J_SW = """Flux<String> shown = typed.switchMap(prefix -> suggestions(prefix));"""
K_SW = """val shown: Flux<String> = typed.switchMap { prefix -> suggestions(prefix) }"""

S4 = """Use `switchMap` when a new item makes the old work useless. For each new item, `switchMap` cancels the inner of the item before it and subscribes to a new inner.

The example is the search box on the website of the bakery. Each prefix that the customer types starts a lookup. A lookup sends one suggestion every 60 ms, three in total. The customer types `cr`, and then `cro` 100 ms later:

""" + pair(J_SW, K_SW) + """

On the test Mac, one run of `SwitchMapDemo` printed:

```text
typed cr after 105 ms
show cr-match0 after 179 ms
typed cro after 215 ms
  cancelled lookup for cr after 215 ms
show cro-match0 after 279 ms
show cro-match1 after 336 ms
show cro-match2 after 406 ms
all shown: [cr-match0, cro-match0, cro-match1, cro-match2]
```

The lookup for `cr` showed one suggestion. `switchMap` cancelled it in the millisecond when `cro` arrived, and no `cr` suggestion came after that. With `flatMap` in place of `switchMap`, a copy of the demo showed six suggestions. Two of them, `cr-match1` and `cr-match2`, came after the customer typed `cro`.

`switchMap` has two limits:

1. A cancel stops the inner in your program: the timer of the `cr` lookup sent no more items. A service on a different computer can finish its work after the cancel.
2. `switchMap` gives no backpressure to its source. In a scratch run, it sent one request for `Long.MAX_VALUE` items. It takes each item, and it removes old work with a cancel.

Next action: run the box below, and write the list of suggestions before you read the output."""

def switch(wide):
    label = ("A time line with three lanes. The customer typed cr after 105 ms and cro after 215 ms. The lookup for cr sent "
             "match 0 after 179 ms, and switchMap cancelled it after 215 ms. The lookup for cro sent match 0 after 279 ms, "
             "match 1 after 336 ms and match 2 after 406 ms.")
    lanes = [("Typed", [(105, "cr", "peach", "c"), (215, "cro", "peach", "c")]),
             ("Lookup for cr", [(179, "0", "mint", "c"), (215, "cancelled", "acc", "l")]),
             ("Lookup for cro", [(279, "0", "mint", "c"), (336, "1", "mint", "c"), (406, "2", "mint", "c")])]
    return timeline(wide, 450, [0, 100, 200, 300, 400], lanes, label)

FIG4 = figure("switchMap cancelled the lookup for cr at 215 ms, the moment when cro arrived",
              "The top lane is the input. A card with a number is one suggestion, with its match number.",
              switch(True), switch(False),
              "One run of `SwitchMapDemo` on the test Mac. In three runs, the cancel came after 215 to 222 ms, and the last suggestion after 406 to 407 ms. The times change with the load.")

# ------------------------------------------------------------------ compare, worked, drill
CJ = """// any order, 4 cakes at the icing machine at most
Flux<String> iced = cakes.flatMap(cake -> icing.ice(cake), 4);

// one at a time, each after the one before it completes
Flux<String> stacked = layers.concatMap(layer -> stacker.place(layer));

// calls at the same time, output in the input order
Flux<String> report = ingredients.flatMapSequential(item -> supplier.stockOf(item), 4);

// the newest wins: a new pick cancels the price lookup before it
Flux<String> prices = sizePicks.switchMap(size -> priceService.priceOf(size));"""
CK = """// any order, 4 cakes at the icing machine at most
val iced = cakes.flatMap({ cake -> icing.ice(cake) }, 4)

// one at a time, each after the one before it completes
val stacked = layers.concatMap { layer -> stacker.place(layer) }

// calls at the same time, output in the input order
val report = ingredients.flatMapSequential({ item -> supplier.stockOf(item) }, 4)

// the newest wins: a new pick cancels the price lookup before it
val prices = sizePicks.switchMap { size -> priceService.priceOf(size) }"""
W0J = """Flux<StockRow> nightlyCheck(Flux<String> ingredients) {
    return ingredients
            .flatMap(item -> supplier.stockOf(item))   // Mono<Stock>, about 120 ms each
            .map(StockRow::from);
}"""
W0K = """fun nightlyCheck(ingredients: Flux<String>): Flux<StockRow> =
    ingredients
        .flatMap { item -> supplier.stockOf(item) }     // Mono<Stock>, about 120 ms each
        .map { StockRow.from(it) }"""
W2J = """return ingredients
        .flatMap(item -> supplier.stockOf(item), 10)   // never more than 10 in flight
        .map(StockRow::from);"""
W2K = """ingredients
    .flatMap({ item -> supplier.stockOf(item) }, 10)    // never more than 10 in flight
    .map { StockRow.from(it) }"""
W3J = """return ingredients
        .flatMapSequential(item -> supplier.stockOf(item), 10)   // the same limit, in list order
        .map(StockRow::from);"""
W3K = """ingredients
    .flatMapSequential({ item -> supplier.stockOf(item) }, 10)    // the same limit, in list order
    .map { StockRow.from(it) }"""
DRILL = """flatMap            [B, C, A]   B after about 100 ms, C after 200 ms, A after 300 ms
concatMap          [A, B, C]   A after about 300 ms, B after 400 ms, C after 600 ms
flatMapSequential  [A, B, C]   all three after about 300 ms, when A is ready
switchMap          [C]         after about 200 ms: B cancels A, and C cancels B

On the test Mac, three runs gave these times for the last item:
flatMap 303 to 310 ms, concatMap 614 to 627 ms, flatMapSequential 305 to 310 ms, switchMap 210 to 211 ms."""

REF = "https://github.com/reactor/reactor-core/blob/3.8.x/"
FLUX = REF + "reactor-core/src/main/java/reactor/core/publisher/Flux.java"

L = {
 "id": "rx-03",
 "format": 2,
 "title": "Transforming streams: map, flatMap, concatMap",
 "minutes": 60,
 "goal": "By the end, you can choose between `map`, `flatMap`, `concatMap`, `flatMapSequential` and `switchMap`. You choose from the order, the limit and the cancel that a pipeline needs. A test that counts the calls in flight proves the choice.",
 "before": [
  {"id": "rx-02", "idea": "A `Mono` does no work until a subscriber subscribes to it."},
  {"id": "rx-01", "idea": "A publisher sends an item only after the subscriber asks for it with `request(n)`."}
 ],
 "warmup": {
  "q": "Three cakes with the numbers 3, 1 and 2 reach the icing machine at the same moment. Cake `i` takes `i` x 100 ms, and the chain uses `flatMap`. What comes out, and when is the last cake ready?",
  "options": ["`[3, 1, 2]`, and the last cake after about 600 ms", "`[1, 2, 3]`, and the last cake after about 300 ms",
              "`[3, 1, 2]`, and the last cake after about 300 ms", "`[1, 2, 3]`, and the last cake after about 600 ms, in sorted order"],
  "answer": 1,
  "why": "On the test Mac, `MapVsFlatMapDemo` printed cake 1 after 113 ms, cake 2 after 214 ms and cake 3 after 314 ms. `flatMap` subscribes to the three calls at once and sends each result when it arrives. `flatMapSequential` gives `[3, 1, 2]` after about 300 ms, and `concatMap` gives `[3, 1, 2]` after about 600 ms."
 },
 "sections": [
  {"h": "map and filter change one item at a time", "body": S0, "figure": FIG0,
   "try": {"title": "Count the requests of a filter", "minutes": 3,
    "steps": ["Read `MapFilterDemo`, and write how many requests the oven gets and which loaves print.",
              "Run the command of the box from the `labs` folder.",
              "Change `take(2)` to `take(4)`, and run the demo again."],
    "code": jv("MapFilterDemo"),
    "expect": "The first chain prints `oven asked for 2` one time, then `got sliced loaf-3` and `got sliced loaf-6`. The second chain of the Java demo prints `made dark bread` and then the `NullPointerException` of the mapper. The Kotlin twin prints only `made dark bread`. With `take(4)`, the test Mac printed `oven asked for 4` and the loaves 3, 6 and 9. Only three loaves of ten pass the filter, so the stream completed after three."}},
  {"h": "flatMap gives the results in the order of completion", "body": S1, "figure": FIG1,
   "refs": [{"title": "Flux Javadoc source, reactor-core 3.8.x (flatMap, concatMap, flatMapSequential, switchMap)", "url": FLUX, "kind": "docs"}],
   "try": {"title": "Ice three cakes with map, and then with flatMap", "minutes": 4,
    "steps": ["Read `MapVsFlatMapDemo`. Write the number of cakes that `map` starts, and the order that `flatMap` prints.",
              "Run the command of the box from the `labs` folder.",
              "Give `flatMap` a limit of 1. Java: `.flatMap(MapVsFlatMapDemo::ice, 1)`. Kotlin: `.flatMap({ cake -> ice(cake) }, 1)`.",
              "Run the demo again, and compare the order and the times."],
    "code": jv("MapVsFlatMapDemo"),
    "expect": "The `map` line says `3 items of type Mono, icing started for 0 cakes`. `flatMap` prints cake 1, cake 2 and cake 3, each about 100 ms after the one before it. With a limit of 1, the test Mac printed cake 3 after 314 ms, cake 1 after 435 ms and cake 2 after 647 ms. One call at a time keeps the input order, and the times add up."}},
  {"h": "flatMap makes no threads, and its limit is its demand", "body": S2, "figure": FIG2,
   "try": {"title": "Read the threads and the requests", "minutes": 4,
    "steps": ["Read `FlatMapThreadsDemo`. Write the thread names for parts 1 and 2, and the request numbers for part 3.",
              "Run the command of the box from the `labs` folder.",
              "In part 3, change the limit from 2 to 3, and run the demo again."],
    "code": jv("FlatMapThreadsDemo"),
    "expect": "Part 1 prints `main` three times, in the input order. Part 2 prints cake 3 first, then cake 2 and cake 1, on threads with the names `parallel-3`, `parallel-2` and `parallel-1`. Part 3 prints `256`, then `2 1 1 1 1`, then `1 1 1 1 1 1`. With a limit of 3, the test Mac printed `3 1 1 1` in three runs of three."}},
  {"h": "Two operators keep the input order: concatMap and flatMapSequential", "body": S3, "figure": FIG3,
   "try": {"title": "Measure the three operators", "minutes": 4,
    "steps": ["Read `OrderingDemo`. For each operator, write the output and the time that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Change the source in `run` to `Flux.just(1, 2, 3)`, and run the demo again.",
              "Find the operator for which the item times changed most."],
    "code": jv("OrderingDemo"),
    "expect": "The first run prints `[1, 2, 3]` in about 300 ms, `[3, 1, 2]` in about 600 ms and `[3, 1, 2]` in about 300 ms. With the source 1, 2, 3, all three operators print `[1, 2, 3]`. On the test Mac, `flatMapSequential` then sent its items after 105, 203 and 305 ms, because no item waited for a slow one. `concatMap` took about 600 ms again. A test in which the fast call comes first does not show an order fault."}},
  {"h": "A new item cancels the old work in switchMap", "body": S4, "figure": FIG4,
   "try": {"title": "Cancel an old lookup", "minutes": 3,
    "steps": ["Read `SwitchMapDemo`, and write the suggestions that you expect on the screen.",
              "Run the command of the box from the `labs` folder.",
              "Replace `switchMap` with `flatMap`, and run the demo again."],
    "code": jv("SwitchMapDemo"),
    "expect": "The first run shows `cr-match0`, then the `cancelled lookup for cr` line, then three `cro` suggestions. With `flatMap`, the test Mac printed no cancel line and this list: `[cr-match0, cr-match1, cro-match0, cr-match2, cro-match1, cro-match2]`. In one run, `cr-match1` came after 225 ms, which was 12 ms after the customer typed `cro`."}}
 ],
 "analogy": "A slicer on the belt is `map`: one loaf in, one loaf out, in the same order. The icing room is `flatMap`: each cake goes through a hatch at once, and the cakes come back in the order of completion. `concatMap` is one decorator who completes each cake before the next. `flatMapSequential` is the icing room with a clerk at the exit, who holds cakes to keep the order. The picture breaks at the decorators, because `flatMap` hires nobody. The work at the same time comes from the inner publishers.",
 "in_your_world": "You meet these operators each time a reactive call needs the result of the call before it. Examples are a handler that loads an order and then its customer, and a batch job that calls a service for each row. Search your code for `flatMap(` with one argument, and ask how many calls the service permits at one time. Search also for `Flux<Mono<` in a type, because it shows a `map` that needs a `flatMap`.",
 "mistake": "The usual mistake is `flatMap` with no limit around a call to a shared service. A test with three items does not find it, and it shows only under real load. In a scratch run on the test Mac, 600 calls through `flatMap(f)` had 256 calls in flight at one time. Give the limit as the second argument. Then test it with a counter of the calls in flight, as the task of this lesson does.",
 "compare": {
  "title": "The four operators that flatten, in Java and Kotlin",
  "java": {"title": "BakeryStations.java", "src": CJ},
  "kotlin": {"title": "BakeryStations.kt", "src": CK},
  "note": "The operators are the same Reactor API in the two languages. In Kotlin, a lambda goes after the parentheses only when it is the last argument, so `flatMap({ ... }, 4)` keeps it inside. The `Flow` type of Kotlin starts from the opposite side: a `map` with a suspending block waits for each call, as `concatMap` does. On the test Mac, `FlowOperators.kt` printed `flatMapMerge: [1, 2, 3], map: [3, 1, 2], mapLatest: [medium=price, large=price]` for the same input. `mapLatest` is the `switchMap` of `Flow`. Run it with `-Pmain=workbench.reactive.l03.FlowOperatorsKt`."
 },
 "worked": {
  "title": "Repair a night job that sends too many calls",
  "steps": [
   {"say": "Each night, a job asks the web service of a supplier for the stock of each ingredient. In this example, the supplier permits 10 calls at one time from each customer. Read the pipeline, and find the number of calls in flight.",
    "code": W0J, "lang": "java", "alt_code": W0K, "alt_lang": "kotlin"},
   {"say": "`flatMap` with one argument has a limit of 256, and its first request to the source is for 256 items. In a scratch run on the test Mac, 600 calls of 120 ms went through this pipeline. 256 calls were in flight at one time. The supplier permits 10.", "code": "", "lang": ""},
   {"say": "Set the limit to the number that the supplier permits. In the scratch run, 10 calls were then in flight at most, and the 600 calls took 7,575 to 7,641 ms. That is about 79 calls each second, and it is the speed that this supplier permits.",
    "code": W2J, "lang": "java", "alt_code": W2K, "alt_lang": "kotlin"},
   {"say": "Now the owner wants the report in the order of the ingredient list. `concatMap` gives that order with one call at a time: 50 calls took 6.3 seconds in the scratch run. `flatMapSequential` keeps the limit of 10 and gives the order: 600 calls took 7,627 to 7,674 ms, all in the input order.",
    "code": W3J, "lang": "java", "alt_code": W3K, "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "Choose the operator for three bakery stations",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/CakeFlows.java"],
  "run": "./gradlew :reactive:test --tests 'workbench.reactive.l03.*'",
  "steps": [
   "Read the Javadoc of the three methods in `CakeFlows`. Each body is one line, so decide on the operator before you write.",
   "Run the tests. On the test Mac, all four tests failed with `UnsupportedOperationException` before the fix.",
   "Write `iceAll`: any order, four cakes at the icing machine at most, and all four nozzles in use.",
   "Write `stackLayers`: one layer at a time, results in the order of the layers, and no layer after a failure.",
   "Write `latestPrices`: a new pick cancels the price that is not yet there. Run the tests until all four pass."
  ],
  "hints": [
   "`Expecting AtomicInteger(12) to have value: 4` means that `flatMap` has no limit. Give it the second argument.",
   "`Expecting AtomicInteger(4) to have value: 1` means that all four layers started at once. `flatMapSequential` puts only the results in order.",
   "`switchMap(priceService)` does not compile: javac says `no suitable method found for switchMap(Function<String,Mono<String>>)`. Give it a lambda: `switchMap(size -> priceService.apply(size))`."
  ],
  "done_when": "All four tests in `CakeFlowsTest` pass."
 },
 "drill": {
  "title": "Predict the order and the times",
  "minutes": 5,
  "prompt": "Close this page, and use paper. The cakes A, B and C reach a station at the same moment. A takes 300 ms, B takes 100 ms and C takes 200 ms. For `flatMap`, `concatMap`, `flatMapSequential` and `switchMap`, write the output order and the time of each item.",
  "answer": {"lang": "text", "src": DRILL}
 },
 "recap": [
  "`map` is synchronous: one item in and one item out. If the function returns a `Mono`, `map` gives a `Flux<Mono<T>>` and no call starts.",
  "`flatMap` subscribes to many inners at once and sends the results in the order of completion. It makes no threads.",
  "The limit of `flatMap` is its demand: `flatMap(f, 4)` requests 4 items, and then one more for each inner that completes. The default limit is 256.",
  "`concatMap` runs one inner at a time, in order. `flatMapSequential` runs the inners at the same time and holds results to keep the order.",
  "`switchMap` cancels the inner of the item before when a new item arrives. Use it when only the newest result has a use."
 ],
 "quiz": [
  {"q": "You need the delivery time for each of 10,000 orders. The delivery service permits 20 calls at one time, and the output order is not important. Which line fits?",
   "options": ["`orders.map(o -> delivery.timeFor(o))`", "`orders.concatMap(o -> delivery.timeFor(o))`",
               "`orders.flatMap(o -> delivery.timeFor(o), 20)`", "`orders.flatMapSequential(o -> delivery.timeFor(o))`"],
   "answer": 2,
   "why": "`flatMap` with a limit of 20 keeps as many calls in flight as the service permits. `map` makes no call. `concatMap` makes one call at a time. `flatMapSequential` with one argument has a limit of 256: on the test Mac, its first request was for 256 items."},
  {"q": "`orderBook.status(id)` returns a `Mono<String>`. What occurs when you subscribe to `ids.map(id -> orderBook.status(id))`?",
   "options": ["Each status comes in, one call at a time, in the order of the ids", "You get one `Mono<String>` for each id, and no call starts",
               "The code does not compile", "All the calls start at once"],
   "answer": 1,
   "why": "`map` sends each `Mono` downstream as an item, so the type is `Flux<Mono<String>>`. A `Mono` does no work until a subscriber subscribes, and nothing subscribes to these. On the test Mac, `MapVsFlatMapDemo` started the icing for 0 cakes with `map`.",
   "from": "rx-02"},
  {"q": "The layers of a tall cake go on one at a time, each after the layer below it is firm. A teammate uses `flatMapSequential`, because it keeps the order. What is wrong?",
   "options": ["Nothing is wrong, and the operator fits this job", "It drops each layer that completes out of order, so the cake has too few layers",
               "It starts all the layers at once and orders only the results", "It cannot send an error downstream"],
   "answer": 2,
   "why": "`flatMapSequential` subscribes to its inners at once, so each layer starts at the same moment. Only the output is in order. With it, the test of the task counted 4 layers in work at one time. `concatMap` waits for each inner before it subscribes to the next."},
  {"q": "An inner of `switchMap` has not completed when the source sends a new item. What does `switchMap` do with that inner?",
   "options": ["It cancels the inner, and no more results of it come out", "It lets the inner finish, and sends its results after those of the new inner",
               "It stops the inner until the new inner completes", "It waits for the inner before it starts the new one"],
   "answer": 0,
   "why": "`switchMap` cancels the inner in flight and subscribes to a new inner for the new item. On the test Mac, `SwitchMapDemo` printed the cancel of the `cr` lookup in the millisecond when `cro` arrived."},
  {"q": "A source has six items. Each inner takes 10 ms. Which requests does the source get from `flatMap(f, 2)`?",
   "options": ["`6`", "`2 2 2`", "`2 1 1 1 1`", "`1 1 1 1 1 1`"],
   "answer": 2,
   "why": "`flatMap` first requests as many items as its limit, and then one more for each inner that completes. On the test Mac, `FlatMapThreadsDemo` printed `2 1 1 1 1`. Six requests of 1 is the line of `concatMap`."}
 ],
 "flashcards": [
  {"front": "What is the default limit of `flatMap` in Reactor?", "back": "256 inners at one time. Its first request to the source is also for 256 items."},
  {"front": "What does `flatMap(f, 4)` request from its source?", "back": "4 items first, and then one more for each inner that completes. So 4 inners are in flight at most."},
  {"front": "Does `flatMap` run its inners on many threads?", "back": "No. It only subscribes to many inners at once. Threads come from the inner: a timer, I/O that does not block, or a scheduler."},
  {"front": "The source is 3, 1, 2, and item `i` takes `i` x 100 ms. What does `concatMap` give?", "back": "`[3, 1, 2]` after about 600 ms: one inner at a time, in order."},
  {"front": "What does `flatMapSequential` pay for its order?", "back": "Memory for results that are ready early, and head-of-line blocking: one slow item at the front holds all the items behind it."},
  {"front": "When does `switchMap` cancel an inner?", "back": "When the source sends a new item. Only the inner of the newest item stays."},
  {"front": "The type of a chain is `Flux<Mono<String>>`. What is the fault?", "back": "A `map` with a function that returns a `Mono`. Nothing subscribes to the `Mono` objects, so use `flatMap`."}
 ],
 "terms": [
  {"term": "Inner publisher", "plain": "The `Mono` or `Flux` that your function returns in `flatMap`, `concatMap` or `switchMap`."},
  {"term": "Flatten", "plain": "To subscribe to the inner publishers and put their items into one output stream."},
  {"term": "Limit of flatMap (concurrency)", "plain": "The largest number of inners that `flatMap` keeps subscribed at one time. It is also the first request to the source."},
  {"term": "In flight", "plain": "A call that started and did not yet complete."},
  {"term": "Head-of-line blocking", "plain": "One slow item at the front holds items behind it that are ready."},
  {"term": "Virtual time", "plain": "A test clock (`StepVerifier.withVirtualTime`) that the test moves, so a delay takes no real time."}
 ],
 "explain_back": {
  "prompt": "Explain to a new teammate the difference between `flatMap`, `concatMap` and `flatMapSequential`. Give one bakery example for each.",
  "answer": "All three call a function that returns a publisher, and they subscribe to it. `flatMap` subscribes to many inners at once, up to its limit, and sends each result when it arrives: fast, in any order. Icing cakes on a machine with four nozzles fits it, with a limit of 4. `concatMap` subscribes to one inner at a time, so the output is in order and the times add up. The layers of a tall cake need it. `flatMapSequential` subscribes to many inners at once and holds results to keep the input order. A stock report in the order of the ingredient list fits it."
 },
 "deeper": {
  "minutes": 5,
  "body": "To keep the order in each group and to work on many groups at the same time, use `groupBy` with a `concatMap` in a `flatMap`:\n\n```java\nlayers.groupBy(Layer::cakeId)\n        .flatMap(cake -> cake.concatMap(stacker::place), 512)\n```\n\n```kotlin\nlayers.groupBy { it.cakeId }\n    .flatMap({ cake -> cake.concatMap { stacker.place(it) } }, 512)\n```\n\nThe limit of that `flatMap` must be as large as the number of groups. The Javadoc of `groupBy` says that many groups \"can lead to hanging\" when the code downstream does not consume them. A scratch run on the test Mac showed it. `Flux.range(0, 1000).groupBy(i -> i % 300)` makes 300 groups. With `flatMap(g -> g.reduce(0, Integer::sum), 300)`, the run gave 300 sums in 64 ms. With a limit of 10, it gave no result in 5 seconds, and the test stopped it with a timeout.\n\nIf the number of cakes has no limit, group by `Math.floorMod(cakeId.hashCode(), 32)` (in Kotlin, `cakeId.hashCode().mod(32)`), and give `flatMap` a limit of 32. A plain `%` keeps the sign of a negative hash code, and gives up to 63 groups."
 },
 "sources": [
  {"title": "Flux Javadoc source, reactor-core 3.8.x", "url": FLUX},
  {"title": "Reactor 3 reference guide", "url": "https://projectreactor.io/docs/core/release/reference/index.html"},
  {"title": "Reactor reference: testing with StepVerifier and virtual time (source)", "url": REF + "docs/modules/ROOT/pages/testing.adoc"},
  {"title": "Kotlin docs: asynchronous Flow", "url": "https://kotlinlang.org/docs/flow.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/rx03_stage.py)
from rx03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/rx-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
