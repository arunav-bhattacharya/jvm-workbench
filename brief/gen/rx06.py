"""Lesson rx-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/rx06.py

Each number and each output in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores,
macOS 27.0.1, OpenJDK 25.0.5, Reactor 3.8.8). The runs are listed in brief/retrofit/rx-06.md.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, tw

lab = "labs/reactive/src"
P = "java/workbench/reactive/l06"
K = "kotlin/workbench/reactive/l06"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :reactive:demo -Pmain=workbench.reactive.l06.{name}"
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
def dd(name, ext, snippet):
    """The snippet must be in the demo file, so the lesson and the lab agree. The result has no indent."""
    src = read(f"{lab}/demo/{P if ext == 'java' else K}/{name}.{ext}")
    assert snippet in src, f"not in {name}.{ext}: {snippet[:50]!r}"
    return textwrap.dedent(snippet)
def cut(name, ext, first, last):
    """The lines of a demo file from the line that starts with `first` to the line `last`, with no indent."""
    src = read(f"{lab}/demo/{P if ext == 'java' else K}/{name}.{ext}")
    a = src.index(first)
    a = src.rfind("\n", 0, a) + 1
    b = src.index(last, a) + len(last)
    return textwrap.dedent(src[a:b])

# One helper that the kit (fig2.py) does not have: rows of cards, one row for each chain.
def tgrid(wide, rows, label, cw, heads=None):
    """rows: (name, [(text, sub, hue)]). cw: (card width of the wide drawing, of the phone drawing).
    A text can be a pair: (text of the wide drawing, text of the phone drawing)."""
    pick = lambda t: (t[0] if wide else t[1]) if isinstance(t, tuple) else t
    n = len(rows)
    if wide:
        w, gap, top = cw[0], 12, (24 if heads else 8)
        s = Svg(700, top + n * 54, label)
        for j, h in enumerate(heads or []):
            s.text(200 + j * (w + gap) + w / 2, 15, h, "cap mute")
        for i, (name, cards) in enumerate(rows):
            y = top + i * 54
            s.text(10, y + 26.5, name, "lbl", "start")
            for j, (text, sub, hue) in enumerate(cards):
                s.card(200 + j * (w + gap), y, w, 44, pick(text), hue, sub=pick(sub))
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
J_TIMER = dd("ThreadTourDemo", "java", """        Mono.delay(Duration.ofMillis(10))
                .doOnNext(t -> where("timer fires"))
                .map(t -> "ok")
                .doOnNext(v -> where("map after the timer"))
                .block();""")
K_TIMER = dd("ThreadTourDemo", "kt", """    Mono.delay(Duration.ofMillis(10))
        .doOnNext { where("timer fires") }
        .map { "ok" }
        .doOnNext { where("map after the timer") }
        .block()""")

S0 = """Expect each step of a chain on the thread that sent the signal to it. A chain has no threads of its own. With no scheduler, each step runs on the thread that called `subscribe()`.

A thread is a path of work in a program, and it runs one piece of code at a time. `ThreadTourDemo` prints the name of the thread in each step. Its first chain is `Flux.range(1, 2)`, a `map` and a subscriber, with no scheduler. On the test Mac, the demo printed:

```text
1. no scheduler anywhere
  source emits 1             on main
  subscriber gets 10         on main
  source emits 2             on main
  subscriber gets 20         on main
```

Each step ran on `main`, one item at a time. The `subscribe` call returned after the last item.

When does a different thread appear? It appears when a step sends its signal later. A timer is such a step. `Mono.delay`, `Flux.interval`, `timeout` and the waits of `Retry.backoff` are timers, and Reactor runs them on its own threads. The second chain of the demo starts with a timer:

""" + pair(J_TIMER, K_TIMER) + """

```text
2. after a timer (Mono.delay)
  timer fires                on parallel-1
  map after the timer        on parallel-1
3. flatMap over three timers
  downstream gets 1          on parallel-2
  downstream gets 2          on parallel-3
  downstream gets 3          on parallel-4
```

The timer sent its item on `parallel-1`, and the `map` below it ran on that thread too. No line of the chain names a thread. In run 3, a `flatMap` waits for three timers. The three items arrived on three threads, but one at a time.

So the thread of a step is not a property of the step. It is the thread of the last signal. To choose the thread, you give the chain a scheduler.

Next action: run the box below, and write the thread of each of the nine lines before you read the output."""

L0 = ("Three chains of ThreadTourDemo, one row for each. With no scheduler, the source, the map and the subscriber ran on main. "
      "After a timer, the timer and the map below it ran on parallel-1. With three timers in a flatMap, the three items arrived on "
      "parallel-2, parallel-3 and parallel-4.")
ROWS0 = [("No scheduler", [("source", "main", "stone"), ("map", "main", "stone"), ("subscriber", "main", "stone")]),
         ("After a timer", [("timer", "parallel-1", "sky"), ("map", "parallel-1", "acc")]),
         ("Three timers", [("item 1", "parallel-2", "sky"), ("item 2", "parallel-3", "sky"), ("item 3", "parallel-4", "sky")])]
FIG0 = figure("The map below a timer ran on the thread of the timer: parallel-1",
              "One row for each chain of `ThreadTourDemo`. A card is one step, with the name of the thread that ran it.",
              tgrid(True, ROWS0, L0, (150, 104)), tgrid(False, ROWS0, L0, (150, 104)),
              "`ThreadTourDemo` on the test Mac, with Reactor 3.8.8. Three runs in Java and one run in Kotlin printed the same lines.")

# ------------------------------------------------------------------ part 2 (the video is on this part)
J_PS = dd("PublishSubscribeDemo", "java", """        Flux.range(1, 1)
                .doOnNext(i -> where("source"))
                .publishOn(Schedulers.single())
                .doOnNext(i -> where("after publishOn"))
                .subscribeOn(Schedulers.boundedElastic())
                .blockLast();""")
K_PS = dd("PublishSubscribeDemo", "kt", """    Flux.range(1, 1)
        .doOnNext { where("source") }
        .publishOn(Schedulers.single())
        .doOnNext { where("after publishOn") }
        .subscribeOn(Schedulers.boundedElastic())
        .blockLast()""")

S1 = """Use `publishOn` to move the steps below it. Use `subscribeOn` to move the source. A scheduler is an object that gives threads to a chain, and each of the two operators takes one.

The two operators work on different paths:

- `publishOn(scheduler)` is on the path of the items. It puts each item in a queue, and a thread of the scheduler carries it to the steps below. The steps above it do not change.
- `subscribeOn(scheduler)` is on the path of the subscription. A subscription goes up the chain, from the subscriber to the source. The operator moves that trip to a thread of the scheduler, so the source starts its work there.

The second chain of `PublishSubscribeDemo` has the two operators:

""" + pair(J_PS, K_PS) + """

The first chain is the same with no `subscribeOn` line. On the test Mac, the demo printed:

```text
1. publishOn(single) in the middle
  source                 on main
  after publishOn        on single-1
2. subscribeOn(boundedElastic) written last
  source                 on boundedElastic-1
  after publishOn        on single-1
```

In run 1, only the step below `publishOn` moved. In run 2, the source ran on `boundedElastic-1`, although `subscribeOn` is the last line of the chain. Its place in the chain does not matter, because the subscription passes it before the source starts. Below `publishOn`, the item was on `single-1` again.

The demo has two more runs, and each one shows a limit:

- Two `subscribeOn` calls: the call nearest to the source decides. Run 3 has `subscribeOn(single())` and then `subscribeOn(boundedElastic())`, and the source ran on `single-1`.
- A source with its own thread: `subscribeOn` moves only the `subscribe` call. In run 4, a `Mono.delay` with `subscribeOn(boundedElastic())` sent its item on `parallel-1`.

So write `subscribeOn` one time, on the line after the source. A reader looks for it there.

Next action: run the box below, and write the thread of each of the seven lines before you read the output."""

def chain(wide):
    label = ("A chain in the order of its lines: Flux.range, publishOn with the scheduler single, doOnNext, and subscribeOn with the "
             "scheduler boundedElastic. The source Flux.range ran on boundedElastic-1, and the doOnNext below publishOn ran on single-1. "
             "publishOn moves the steps below it, and subscribeOn moves the source.")
    steps = [("Flux.range", None), ("publishOn", "single"), ("doOnNext", None), ("subscribeOn", "boundedElastic")]
    if wide:
        s = Svg(700, 136, label)
        xs = (10, 186, 362, 538)
        s.text(350, 15, "the subscription goes up, from the last line to the source", "cap mute")
        s.line(688, 26, 14, 26, "ln-r", head=True)
        for i, (x, (name, sub)) in enumerate(zip(xs, steps)):
            s.card(x, 38, 152, 44, name, "stone" if sub else "", sub=sub)
            if i < 3:
                s.line(x + 152, 60, xs[i + 1] - 2, 60, "ln", head=True)
        s.card(10, 96, 156, 30, "boundedElastic-1", "acc").card(362, 96, 152, 30, "single-1", "sky")
        s.text(264, 115.5, "moves the steps below", "cap").text(614, 115.5, "moves the source", "cap")
        return s.svg()
    s = Svg(340, 236, label)
    for i, (name, sub) in enumerate(steps):
        y = 8 + i * 58
        s.card(10, y, 150, 44, name, "stone" if sub else "", sub=sub)
        if i < 3:
            s.line(85, y + 44, 85, y + 56, "ln", head=True)
    s.card(172, 15, 158, 30, "boundedElastic-1", "acc").card(172, 131, 158, 30, "single-1", "sky")
    s.text(172, 92, "moves the steps below", "cap sm", "start").text(172, 208, "moves the source", "cap sm", "start")
    return s.svg()
FIG1 = figure("The source ran on boundedElastic-1, although subscribeOn is the last line",
              "The chain of run 2, in the order of its lines. A coloured card below or next to a step is the thread that ran it.",
              chain(True), chain(False),
              "`PublishSubscribeDemo` on the test Mac. The subscription goes up the chain, so it passes `subscribeOn` before the source starts. Three runs in Java and one run in Kotlin printed the same lines.")

# ------------------------------------------------------------------ part 3
S2 = """Give a calculation to `parallel`, and give a blocking call to `boundedElastic`. A blocking call is a call that holds its thread until the answer arrives. `Thread.sleep` and a query through a blocking database driver are examples.

Reactor has three shared schedulers for your work:

- `Schedulers.parallel()` has one thread for each core. Use it for calculations. Reactor also runs its timers there.
- `Schedulers.boundedElastic()` makes threads when it needs them, up to a limit. Use it for blocking calls.
- `Schedulers.single()` has one thread. Use it for small work that must stay in order.

`SchedulersDemo` prints the sizes. The test Mac has 12 cores, and the demo printed:

```text
1. the sizes on this computer (12 cores)
  parallel         12 threads
  boundedElastic   at most 120 threads, then a queue of 100000 tasks
```

Why are the sizes different? A calculation needs a core, so more threads than cores give no gain. A blocked thread needs no core, so many blocked threads can wait at the same time.

Run 2 gives 24 blocking calls of 100 ms to each scheduler:

```text
2. 24 blocking calls of 100 ms
  parallel         24 calls in 252 ms on 12 threads
  boundedElastic   24 calls in 109 ms on 24 threads
```

On `parallel`, 12 calls waited for a free thread. The larger harm is in run 3. `Mono.delay` uses a thread of `parallel`. The demo starts a timer of 10 ms two times. The first time, `parallel` is free. The second time, each of its 12 threads is in a blocking call of 200 ms.

```text
3. a timer of 10 ms
  parallel is free:      the timer came after  13 ms
  parallel is blocked:   the timer came after 183 ms
```

The timer waited for a thread. In that time, each timeout and each wait of a backoff in the program is late too, because they use the same threads. So never block a thread of `parallel`.

Next action: run the box below, and write the two times of run 3 before you read the output."""

L2 = ("Two panels with the 12 threads of parallel and a timer of 10 ms. When parallel is free, the timer gets a free thread, and it comes after "
      "13 ms. When each of the 12 threads is in a blocking call of 200 ms, the timer waits for a thread, and it comes after 183 ms.")
def timer_needs(blocked):
    """The 12 threads of parallel, and the timer that needs one of them."""
    def draw(s, x, y):
        s.text(x + 160, y + 12, "12 threads in a blocking call" if blocked else "12 free threads", "cap")
        for i in range(12):
            s.rect(x + i * 27, y + 22, 23, 30, "card peach" if blocked else "card", rx=4)
        s.line(x + 160, y + 84, x + 160, y + 58, "ln", True)
        s.card(x + 30, y + 88, 260, 50, "Timer of 10 ms: " + ("183 ms" if blocked else "13 ms"), "acc" if blocked else "sky",
               sub="waits for a thread" if blocked else "gets a free thread")
    return draw
FREE2, BLOCKED2 = ("parallel is free", timer_needs(False)), ("parallel is blocked", timer_needs(True))
FIG2 = figure("A timer needs a thread of parallel, so 12 blocking calls made a timer of 10 ms come after 183 ms",
              "Each square is one thread of `parallel`. A square with a colour is in a blocking call of 200 ms.",
              compare(L2, 144, FREE2, BLOCKED2), compare(L2, 144, FREE2, BLOCKED2, wide=False),
              "`SchedulersDemo` on the test Mac. In three runs in Java and one run in Kotlin, the free timer came after 12 to 16 ms. The blocked timer came after 172 to 186 ms. Your times will be different.")

# ------------------------------------------------------------------ part 4
J_WRAP = """Mono<Integer> loavesLeft(String shop) {
    return Mono.fromCallable(() -> stock.loavesLeft(shop))     // lazy: the call runs at each subscription
            .subscribeOn(Schedulers.boundedElastic());        // on a thread that can wait
}"""
K_WRAP = """fun loavesLeft(shop: String): Mono<Int> =
    Mono.fromCallable { stock.loavesLeft(shop) }              // lazy: the call runs at each subscription
        .subscribeOn(Schedulers.boundedElastic())             // on a thread that can wait"""
J_TWO = """// run 2: one subscribeOn on the outer Flux
Flux.fromIterable(shops)
        .flatMap(s -> Mono.fromCallable(() -> loavesLeft(s)))
        .subscribeOn(Schedulers.boundedElastic());

// run 3: one subscribeOn on each inner Mono
Flux.fromIterable(shops)
        .flatMap(s -> Mono.fromCallable(() -> loavesLeft(s))
                .subscribeOn(Schedulers.boundedElastic()));"""
K_TWO = """// run 2: one subscribeOn on the outer Flux
Flux.fromIterable(shops)
    .flatMap { s -> Mono.fromCallable { loavesLeft(s) } }
    .subscribeOn(Schedulers.boundedElastic())

// run 3: one subscribeOn on each inner Mono
Flux.fromIterable(shops)
    .flatMap { s -> Mono.fromCallable { loavesLeft(s) }.subscribeOn(Schedulers.boundedElastic()) }"""
for _name, _ext, _line in (("BlockingCallDemo", "java", ".flatMap(s -> Mono.fromCallable(() -> loavesLeft(s))\n                        .subscribeOn(Schedulers.boundedElastic())));"),
                           ("BlockingCallDemo", "kt", ".flatMap { s -> Mono.fromCallable { loavesLeft(s) }.subscribeOn(Schedulers.boundedElastic()) })")):
    assert _line in read(f"{lab}/demo/{P if _ext == 'java' else K}/{_name}.{_ext}"), _line

S3 = """Wrap each blocking call in `Mono.fromCallable`, and put `subscribeOn(Schedulers.boundedElastic())` on that `Mono`. One `subscribeOn` on the outer `Flux` gives all the calls to one thread.

The bakery keeps its stock in an old database, and the driver of that database blocks. The call `stock.loavesLeft("shop-7")` holds its thread for about 100 ms. This is the wrapper for one call:

""" + pair(J_WRAP, K_WRAP) + """

`fromCallable` makes the call lazy, and `subscribeOn` gives each subscription to a thread that can wait.

Now the program asks for 8 shops in a `flatMap`. `BlockingCallDemo` has three forms. Run 1 has no scheduler, and these are runs 2 and 3:

""" + pair(J_TWO, K_TWO) + """

On the test Mac, one run printed:

```text
1. fromCallable, no scheduler      8 calls in 882 ms on 1 thread(s), e.g. main (virtual=false)
2. subscribeOn on the outer Flux   8 calls in 845 ms on 1 thread(s), e.g. boundedElastic-1 (virtual=false)
3. subscribeOn on each call        8 calls in 117 ms on 8 thread(s), e.g. boundedElastic-1 (virtual=false)
```

Why is run 2 as slow as run 1? `flatMap` subscribes to each inner `Mono` on the thread where it runs. A `fromCallable` does its call in that subscription. So one thread of `boundedElastic` made the 8 calls, one after the other. `flatMap` holds many subscriptions at one time, but it has no threads to give.

In run 3, each inner `Mono` has its own `subscribeOn`. Each call got its own thread, and the 8 calls took the time of one call.

Then set a limit, because the database has one. The second argument of `flatMap` is the largest number of inner subscriptions at one time. For a database that permits 20 connections, write `flatMap(..., 20)`. In a scratch run with 40 shops, that form had 20 calls at one time.

Next action: run the box below, and write the time and the number of threads of each run before you read the output."""

ROWS3 = [("No scheduler", 882, "882 ms, 1 thread", "stone"), ("subscribeOn on the outer Flux", 845, "845 ms, 1 thread", "stone"),
         ("subscribeOn on each call", 117, "117 ms, 8 threads", "mint")]
L3 = ("The time of 8 blocking calls of 100 ms in a flatMap. With no scheduler: 882 ms on 1 thread. With one subscribeOn on the outer "
      "Flux: 845 ms on 1 thread. With subscribeOn on each inner Mono: 117 ms on 8 threads.")
FIG3 = figure("One subscribeOn on the outer Flux: 8 calls on 1 thread, in 845 ms",
              "The time of 8 blocking calls of 100 ms, in milliseconds, with the number of threads that made the calls.",
              bars(ROWS3, 900, L3, 1), bars(ROWS3, 900, L3, 1, wide=False),
              "`BlockingCallDemo` on the test Mac, one run. In three runs in Java and one run in Kotlin: 882 to 896 ms, 842 to 864 ms and 108 to 117 ms. Your times will be different.")

# ------------------------------------------------------------------ part 5
J_BLOCK = """loaves.map(n -> worth(n, pricePerLoaf().block()));                // line 1: waits in a step of the chain
loaves.flatMap(n -> pricePerLoaf().map(p -> worth(n, p)));        // line 2: continues when the price arrives"""
K_BLOCK = """loaves.map { n -> worth(n, pricePerLoaf().block()!!) }             // line 1: waits in a step of the chain
loaves.flatMap { n -> pricePerLoaf().map { p -> worth(n, p) } }    // line 2: continues when the price arrives"""
for _ext, _line in (("java", "loaves.map(n -> worth(n, pricePerLoaf().block())).block()"), ("java", "loaves.flatMap(n -> pricePerLoaf().map(p -> worth(n, p))).block()"),
                    ("kt", "loaves.map { n -> worth(n, pricePerLoaf().block()!!) }.block()"), ("kt", "loaves.flatMap { n -> pricePerLoaf().map { p -> worth(n, p) } }.block()")):
    assert _line in read(f"{lab}/demo/{P if _ext == 'java' else K}/BlockInParallelDemo.{_ext}"), _line

S4 = """Do not call `block()` in a step of a chain. Use `flatMap` to continue with the second result. On a thread of `parallel` or `single`, Reactor refuses the call with an exception.

The bakery wants the value of the loaves in a shop. The count of loaves arrives from a timer, so the steps below it run on a thread of `parallel`. The price of one loaf is a `Mono` from the price list. `BlockInParallelDemo` joins the two in four ways, and these are the first two:

""" + pair(J_BLOCK, K_BLOCK) + """

On the test Mac, the demo printed:

```text
1. block() inside map:  block()/blockFirst()/blockLast() are blocking, which is not supported in thread parallel-1
2. flatMap instead:     250.00
3. Mono.just(..).block() inside map: 250.00 (a shortcut, not a permission)
4. block() after publishOn(boundedElastic): 250.00
```

Line 1 is the message of an `IllegalStateException`. Reactor marks the threads of `parallel` and `single` as non-blocking, and `block()` checks that mark. In a scratch run, `blockLast()` and `toIterable()` failed on `parallel` too, and `block()` failed on `single-1`.

Line 2 does not wait. `flatMap` subscribes to the price and continues when the price arrives: 100 loaves at 2.50.

The check has two holes:

- Line 3: `block()` on a `Mono.just` returns the stored value and does no check. A test that gives the price as `Mono.just` does not find the fault.
- Reactor checks only its own blocking methods. In a scratch run, `Thread.sleep` in a `map` on a thread of `parallel` gave no exception. `toFuture().get()` gave none too.

Line 4 shows where `block()` is permitted: on a thread of `boundedElastic`. It still holds one thread of a limited set. Keep `block()` for `main`, for a test, and for the edge where reactive code meets code that waits.

Next action: run the box below, and write which of the four lines fail before you read the output."""

L4 = ("Four ways to get the price in a step of a chain. block() in a map on a thread of parallel gave an IllegalStateException. "
      "flatMap on a thread of parallel gave 250.00. block() on a Mono.just on a thread of parallel gave 250.00 with no check. "
      "block() below publishOn, on a thread of boundedElastic, gave 250.00.")
ROWS4 = [("block() in map", [("parallel", None, "sky"), (("IllegalStateException", "exception"), None, "acc")]),
         ("flatMap", [("parallel", None, "sky"), ("250.00", None, "mint")]),
         ("block() on Mono.just", [("parallel", None, "sky"), ("250.00", "no check", "stone")]),
         ("Below publishOn", [("boundedElastic", None, "peach"), ("250.00", None, "mint")])]
FIG4 = figure("On a thread of parallel, block() threw an exception; flatMap gave 250.00",
              "One row for each line of `BlockInParallelDemo`. The first card is the scheduler of the thread that ran the step, and the second card is the result.",
              tgrid(True, ROWS4, L4, (240, 150), heads=("thread of the step", "result")), tgrid(False, ROWS4, L4, (240, 150)),
              "`BlockInParallelDemo` on the test Mac. The row \"Below publishOn\" is `block()` in a `map` below `publishOn(Schedulers.boundedElastic())`. Three runs in Java and one run in Kotlin printed the same lines.")

# ------------------------------------------------------------------ part 6
S5 = """Set one property, and `boundedElastic` runs each task on a new virtual thread. Then set the limit of the scheduler too, because the limit does not change.

A virtual thread is a light thread of the JDK: a blocked virtual thread holds no thread of the operating system. The lesson "How virtual threads work: carriers and continuations" explains them. The property needs JDK 21 or later, and Reactor reads it one time, when its `Schedulers` class loads:

```text
java -Dreactor.schedulers.defaultBoundedElasticOnVirtualThreads=true -jar bakery.jar
```

`CapDemo` makes 1,000 blocking calls of 100 ms, and each call has its own `subscribeOn(Schedulers.boundedElastic())`. On the test Mac, it printed:

```text
boundedElastic: a limit of 120, virtual threads: false
1000 calls in 1029 ms, at most 120 at one time, on 120 threads
one of the threads: boundedElastic-2, virtual=false
```

With `-Pargs=virtual`, the demo sets the property before Reactor loads:

```text
boundedElastic: a limit of 120, virtual threads: true
1000 calls in 1032 ms, at most 120 at one time, on 1000 threads
one of the threads: loomBoundedElastic-477, virtual=true
```

Each call got a new virtual thread, so the demo counted 1,000 threads. But only 120 calls ran at one time, and the time did not change. The limit is 10 for each core, for platform threads and for virtual threads. The Javadoc of `Schedulers` tells you to make it larger for virtual threads. The property is `reactor.schedulers.defaultBoundedElasticSize`, and the demo sets it to 1,000 here:

```text
boundedElastic: a limit of 1000, virtual threads: true
1000 calls in 186 ms, at most 1000 at one time, on 1000 threads
one of the threads: loomBoundedElastic-992, virtual=true
```

Which limit is correct? The other side decides. A database with 20 connections cannot answer 1,000 calls at one time. Keep the second argument of `flatMap` at the number that the database permits.

The shape of the chain does not change with virtual threads. `BlockingCallDemo` with `-Pargs=virtual` still made 8 calls on 1 thread in 844 to 864 ms for the outer `subscribeOn`.

Next action: run the box below three times, with the arguments of its steps, and write the time of each run first."""

ROWS5 = [("Platform threads, limit 120", 1029, "1,029 ms", "stone"), ("Virtual threads, limit 120", 1032, "1,032 ms", "sky"),
         ("Virtual threads, limit 1,000", 186, "186 ms", "mint")]
L5 = ("The time of 1,000 blocking calls of 100 ms on boundedElastic. Platform threads with a limit of 120: 1,029 ms. Virtual threads "
      "with a limit of 120: 1,032 ms. Virtual threads with a limit of 1,000: 186 ms.")
FIG5 = figure("Virtual threads with the same limit of 120 did not make 1,000 calls faster",
              "The time of 1,000 blocking calls of 100 ms on `boundedElastic`, in milliseconds, for each kind of thread and each limit.",
              bars(ROWS5, 1100, L5, 1), bars(ROWS5, 1100, L5, 1, wide=False),
              "`CapDemo` on the test Mac, one run of each. In three runs in Java and one run in Kotlin: 1,027 to 1,030 ms, 1,020 to 1,037 ms and 183 to 190 ms. Platform threads with a limit of 1,000 took 216 and 224 ms in two runs.")

# ------------------------------------------------------------------ compare, worked, drill
HEAD = "// A blocking read on boundedElastic, and then a calculation on parallel\n"
CJ = HEAD + cut("ReportDemo", "java", "static Mono<String> stockReport(", "\n    }")
CK = HEAD + cut("ReportDemo", "kt", "private fun stockReport(", ".map { loaves -> render(loaves) }")

W0J = """Mono<OrderView> view(Mono<OrderRequest> request) {
    return request
            .map(req -> orders.find(req.orderId()))     // a blocking database call of 30 ms
            .map(OrderView::from);
}"""
W0K = """fun view(request: Mono<OrderRequest>): Mono<OrderView> =
    request
        .map { req -> orders.find(req.orderId) }       // a blocking database call of 30 ms
        .map(OrderView::from)"""
W2J = """Mono<OrderView> view(Mono<OrderRequest> request) {
    return request
            .flatMap(req -> Mono.fromCallable(() -> orders.find(req.orderId()))   // 1. wrap the blocking call
                    .subscribeOn(Schedulers.boundedElastic()))                    // 2. run it on a thread that can wait
            .map(OrderView::from);                                                // 3. continues on that thread
}"""
W2K = """fun view(request: Mono<OrderRequest>): Mono<OrderView> =
    request
        .flatMap { req ->
            Mono.fromCallable { orders.find(req.orderId) }         // 1. wrap the blocking call
                .subscribeOn(Schedulers.boundedElastic())          // 2. run it on a thread that can wait
        }
        .map(OrderView::from)                                      // 3. continues on that thread"""
W3J = """Mono<OrderRequest> request = Mono.delay(Duration.ofMillis(5))      // the request arrives from a timer,
        .thenReturn(new OrderRequest("42"));                         // so on a thread of parallel
page.view(request).block();

// orders.find records Thread.currentThread().getName():
// the old code: parallel-1      the new code: boundedElastic-1"""
W3K = """val request = Mono.delay(Duration.ofMillis(5))                     // the request arrives from a timer,
    .thenReturn(OrderRequest("42"))                                  // so on a thread of parallel
page.view(request).block()

// orders.find records Thread.currentThread().name:
// the old code: parallel-1      the new code: boundedElastic-1"""
DJ = """Mono<Recipe> recipe(String id) {
    return Mono.fromCallable(() -> archive.fetchRecipe(id))    // lazy: the call runs at each subscription
            .subscribeOn(Schedulers.boundedElastic());         // on a thread that can wait
}

Flux<Recipe> recipes(List<String> ids) {
    return Flux.fromIterable(ids)
            .flatMap(this::recipe, 8);                         // each inner Mono has its own subscribeOn
}"""
DK = """fun recipe(id: String): Mono<Recipe> =
    Mono.fromCallable { archive.fetchRecipe(id) }              // lazy: the call runs at each subscription
        .subscribeOn(Schedulers.boundedElastic())              // on a thread that can wait

fun recipes(ids: List<String>): Flux<Recipe> =
    Flux.fromIterable(ids)
        .flatMap({ recipe(it) }, 8)                            // each inner Mono has its own subscribeOn"""

Q1J = """Flux.range(1, 3)
        .map(i -> i * 2)                    // A
        .publishOn(Schedulers.parallel())
        .map(i -> i + 1)                    // B
        .subscribeOn(Schedulers.single())
        .blockLast();"""
Q1K = """Flux.range(1, 3)
    .map { i -> i * 2 }                     // A
    .publishOn(Schedulers.parallel())
    .map { i -> i + 1 }                     // B
    .subscribeOn(Schedulers.single())
    .blockLast()"""

REF = "https://github.com/reactor/reactor-core/blob/3.8.x/"
SCHED = REF + "reactor-core/src/main/java/reactor/core/scheduler/Schedulers.java"
GUIDE = REF + "docs/modules/ROOT/pages/coreFeatures/schedulers.adoc"
FAQ = REF + "docs/modules/ROOT/pages/faq.adoc"
FLUX = REF + "reactor-core/src/main/java/reactor/core/publisher/Flux.java"
MONO = REF + "reactor-core/src/main/java/reactor/core/publisher/Mono.java"

L = {
 "id": "rx-06",
 "format": 2,
 "title": "Schedulers: publishOn, subscribeOn and blocking calls",
 "minutes": 70,
 "goal": "By the end, you can name the thread of each step of a Reactor chain and move work with `publishOn` and `subscribeOn`. You can wrap a blocking call for `boundedElastic` and replace a `block()` in a chain with `flatMap`.",
 "before": [
  {"id": "conc-01", "idea": "A thread runs one piece of code at a time, and a blocked thread does no other work."},
  {"id": "rx-02", "idea": "`Mono.fromCallable` is lazy: the call runs at each subscription, and a subscription goes up the chain to the source."},
  {"id": "rx-03", "idea": "`flatMap` subscribes to many inner publishers at one time, and its second argument limits that number."}
 ],
 "warmup": {
  "q": "The program asks an old stock database for the loaves in 8 shops. Each call holds its thread for 100 ms. The code is `Flux.fromIterable(shops).flatMap(s -> Mono.fromCallable(() -> stock.loavesLeft(s))).subscribeOn(Schedulers.boundedElastic())`. How long do the 8 calls take?",
  "options": ["About 100 ms: `flatMap` runs the 8 calls at one time, each on its own thread of `boundedElastic`",
              "About 800 ms: one thread makes the 8 calls, one after the other",
              "About 200 ms: `boundedElastic` starts with 4 threads",
              "It fails: `fromCallable` does not permit a blocking call"],
  "answer": 1,
  "why": "On the test Mac, `BlockingCallDemo` printed 842 to 864 ms on 1 thread for this form. `subscribeOn` on the outer `Flux` moves the subscription to one thread, and `flatMap` subscribes to each inner `Mono` on that thread. With `subscribeOn` on each inner `Mono`, the demo printed 108 to 117 ms on 8 threads."
 },
 "sections": [
  {"h": "With no scheduler, each step runs on the thread that sent the signal", "body": S0, "figure": FIG0,
   "refs": [{"title": "Reactor reference: threading and schedulers (source, 3.8.x)", "url": GUIDE, "kind": "docs"}],
   "try": {"title": "Name the thread of each step", "minutes": 4,
    "steps": ["Read `ThreadTourDemo`, and write the thread that you expect for each of its nine lines.",
              "Run the command of the box from the `labs` folder.",
              "In run 3, add `.publishOn(Schedulers.single())` on the line before the `doOnNext`. Import `reactor.core.scheduler.Schedulers`, and run the demo again."],
    "code": jv("ThreadTourDemo"),
    "expect": "Run 1 prints `main` four times. Run 2 prints `parallel-1` two times. Run 3 prints `parallel-2`, `parallel-3` and `parallel-4`. With the `publishOn` line, a scratch run on the test Mac printed `single-1` for the three items of run 3. One thread of the scheduler `single` carried each item to the `doOnNext`."}},
  {"h": "publishOn moves the steps below it, and subscribeOn moves the source", "body": S1, "figure": FIG1,
   "refs": [{"title": "Flux Javadoc source, reactor-core 3.8.x (publishOn, subscribeOn)", "url": FLUX, "kind": "docs"}],
   "try": {"title": "Move the source and the steps", "minutes": 4,
    "steps": ["Read `PublishSubscribeDemo`, and write the thread that you expect for each of its seven lines.",
              "Run the command of the box from the `labs` folder.",
              "In run 3, change the order of the two `subscribeOn` lines, so that `boundedElastic()` is nearest to the source. Run the demo again."],
    "code": jv("PublishSubscribeDemo"),
    "expect": "Run 1 prints `main` and `single-1`. Run 2 prints `boundedElastic-1` and `single-1`. Run 3 prints `single-1` two times, and run 4 prints `parallel-1`. With the two lines in the other order, a scratch run on the test Mac printed `boundedElastic-1` for the two lines of run 3."}},
  {"h": "Pick the scheduler by the work: parallel for a calculation, boundedElastic for a wait", "body": S2, "figure": FIG2,
   "refs": [{"title": "Schedulers source and Javadoc, reactor-core 3.8.x (the sizes and the limits)", "url": SCHED, "kind": "docs"}],
   "try": {"title": "Block the threads of parallel", "minutes": 4,
    "steps": ["Read `SchedulersDemo`. Write the sizes for your number of cores, and the two times of run 3.",
              "Run the command of the box from the `labs` folder.",
              "In run 3, change `Schedulers.parallel()` in the `flatMap` to `Schedulers.boundedElastic()`. Run the demo again."],
    "code": jv("SchedulersDemo"),
    "expect": "On the test Mac with 12 cores, run 1 prints 12 threads and a limit of 120. Run 2 prints 250 to 252 ms on 12 threads for `parallel`, and 109 to 111 ms on 24 threads for `boundedElastic`. Run 3 prints 12 to 16 ms for the free timer and 172 to 186 ms for the blocked timer. With the blocking calls on `boundedElastic`, a copy of the demo printed 13 to 15 ms for the second timer. Your numbers change with the number of cores."}},
  {"h": "A blocking call needs subscribeOn on its own Mono", "body": S3, "figure": FIG3,
   "refs": [{"title": "Reactor FAQ: how to wrap a synchronous, blocking call (source, 3.8.x)", "url": FAQ, "kind": "docs"}],
   "try": {"title": "Make 8 blocking calls in three ways", "minutes": 4,
    "steps": ["Read `BlockingCallDemo`, and write the time and the number of threads that you expect for each run.",
              "Run the command of the box from the `labs` folder.",
              "In run 3, add a limit of 2 as the second argument of `flatMap`: `.subscribeOn(Schedulers.boundedElastic()), 2)`. Run the demo again."],
    "code": jv("BlockingCallDemo"),
    "expect": "Run 1 takes 882 to 896 ms on the thread `main`. Run 2 takes 842 to 864 ms on 1 thread of `boundedElastic`. Run 3 takes 108 to 117 ms on 8 threads. With a limit of 2, a copy of the demo on the test Mac printed 430 to 439 ms on 3 threads for run 3. Two calls ran at one time, so the 8 calls took the time of four calls."}},
  {"h": "block() in a chain: Reactor refuses it on a thread of parallel", "body": S4, "figure": FIG4,
   "refs": [{"title": "Mono Javadoc source, reactor-core 3.8.x (block)", "url": MONO, "kind": "docs"}],
   "try": {"title": "Find the line that fails", "minutes": 4,
    "steps": ["Read `BlockInParallelDemo`, and write which of its four lines fail.",
              "Run the command of the box from the `labs` folder.",
              "Change `loaves` to `Mono.just(100)`, and run the demo again."],
    "code": jv("BlockInParallelDemo"),
    "expect": "Line 1 prints the message `block()/blockFirst()/blockLast() are blocking, which is not supported in thread parallel-1`. Lines 2, 3 and 4 print `250.00`. With `Mono.just(100)`, a copy of the demo on the test Mac printed `250.00` for line 1 too. The `map` then runs on `main`, and `main` has no mark. The code is the same, and only the thread is different."}},
  {"h": "Virtual threads for boundedElastic: one property, and the same limit", "body": S5, "figure": FIG5,
   "refs": [{"title": "Schedulers source and Javadoc, reactor-core 3.8.x (boundedElastic on virtual threads)", "url": SCHED, "kind": "docs"}],
   "try": {"title": "Run 1,000 blocking calls with three settings", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder, and read the three lines.",
              "Add `-Pargs=virtual` to the command, and run it again.",
              "Change the argument to `-Pargs='virtual 1000'`, and run the command again."],
    "code": jv("CapDemo"),
    "expect": "On the test Mac, the first run prints a limit of 120, 1,027 to 1,030 ms and 120 threads. With `virtual`, it prints 1,020 to 1,037 ms, at most 120 calls at one time, and 1,000 threads with names such as `loomBoundedElastic-477`. With `virtual 1000`, it prints 183 to 190 ms and at most 1,000 calls at one time. Your limit is 10 times your number of cores, so your times will be different."}}
 ],
 "analogy": "A bakery has a small team at the belts, and no one in that team stands still. It also has a back room, where a worker can wait on the telephone. `publishOn` is a place on the belt where a different team takes the loaves. `subscribeOn` is a line on the order form that says which team starts the oven. A blocking call is a telephone call to the stock room, so it goes to the back room.\n\nThe picture breaks at an order form with two such lines. A real bakery asks the customer, and Reactor uses the line nearest to the oven.",
 "in_your_world": "You meet this in each service that mixes reactive code with a blocking library: a JDBC driver, a file read, an old client. Search your code for `.block()` in a `map` or a `flatMap`, and for a `subscribeOn` below a `flatMap` of `fromCallable` calls. A reactive web server serves all its requests with a small number of threads, so one blocking call in a `map` stops many requests. This lesson did not run a web server. In the worked example, one thread is the stand-in for the server.",
 "mistake": "The usual mistake is one `subscribeOn(Schedulers.boundedElastic())` at the end of a chain with a `flatMap` of blocking calls. It looks correct, and it throws no exception. On the test Mac, the 8 calls of `BlockingCallDemo` took 842 to 864 ms on 1 thread in this form. Put the `subscribeOn` on each inner `Mono`, and give `flatMap` a limit.",
 "compare": {
  "title": "One chain with the two operators, in Java and Kotlin",
  "java": {"title": "ReportDemo.java", "src": CJ},
  "kotlin": {"title": "ReportDemo.kt", "src": CK},
  "note": "The Reactor calls are the same in the two languages. The source is a blocking read, so `subscribeOn` puts it on `boundedElastic`. The `map` below `publishOn` is a calculation, so it runs on `parallel`. On the test Mac, `ReportDemo` printed `read the stock lines   on boundedElastic-1`, then `build the report       on parallel-1`, then `3 lines, 49 loaves`. Three runs in Java and one run in Kotlin printed the same lines."
 },
 "worked": {
  "title": "Move a blocking lookup away from the thread of the server",
  "steps": [
   {"say": "A page of the bakery shows the status of a cake order. The web server gives each request to this method as a `Mono`. `orders.find` is a blocking database call of 30 ms. When the shop is busy, each page of the website is slow. Find the cause before you read the next step.",
    "code": W0J, "lang": "java", "alt_code": W0K, "alt_lang": "kotlin"},
   {"say": "A `map` runs on the thread that sent the item, so the database call runs on the thread of the server. A scratch run on the test Mac used one thread as the server and sent 10 requests to it. The answers came one after the other, and the last answer came after 366 to 377 ms. No exception appears, because a database call is not a `block()`. With a request from `Mono.just`, `orders.find` ran on `main`, so a test of that form shows no fault.", "code": "", "lang": ""},
   {"say": "Make the lookup an inner `Mono` with its own `subscribeOn`. In the same scratch run, the last of the 10 answers then came after 37 to 40 ms. The `map` below continues on the thread of `boundedElastic` that made the call. For a small conversion, that is correct.",
    "code": W2J, "lang": "java", "alt_code": W2K, "alt_lang": "kotlin"},
   {"say": "Check the thread in a test. The request must arrive on a non-blocking thread, as it does in production, so the test sends it from a timer. In the scratch run, `orders.find` ran on `parallel-1` with the old code and on `boundedElastic-1` with the new code.",
    "code": W3J, "lang": "java", "alt_code": W3K, "alt_lang": "kotlin"}
  ]
 },
 "lab": {
  "title": "A reactive front for the old stock book",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/ShopStock.java", f"{lab}/main/{P}/StockBook.java", f"{lab}/main/{P}/PriceList.java"],
  "run": "./gradlew :reactive:test --tests 'workbench.reactive.l06.*'",
  "steps": [
   "Read `ShopStock`, and run the tests. On the test Mac, all five tests failed before the fix: four with `UnsupportedOperationException` and one with the `block()` message.",
   "Write `loavesLeft(shop)`: wrap `stock.loavesLeft(shop)` in `Mono.fromCallable`, and add `subscribeOn(Schedulers.boundedElastic())`.",
   "Write `loavesLeftIn(shops)` with `loavesLeft` for each shop. Keep the order of the input, and permit 4 calls at one time.",
   "Write `stockValue` again with `flatMap` and no `block()`.",
   "Run the tests until all five pass, and then run them one more time."
  ],
  "hints": [
   "`[most stock-book calls running at once] Expecting AtomicInteger(1) to have value: 4` means that one thread makes the calls. Each inner `Mono` needs its own `subscribeOn`.",
   "`AtomicInteger(20)` in that line means that the limit is missing. `expected : onNext(10); actual: 40` means that `flatMap` lost the order. `flatMapSequential(this::loavesLeft, 4)` has the limit and keeps the order.",
   "A thread such as `junit-timeout-thread-3` in the failure of the `boundedElastic` test is the thread of the test. The `subscribeOn` is missing in `loavesLeft`."
  ],
  "done_when": "All five tests in `ShopStockTest` pass in two runs, one after the other."
 },
 "drill": {
  "title": "Wrap a blocking client from memory",
  "minutes": 5,
  "prompt": "Close this page. `archive.fetchRecipe(id)` is a blocking call to the old recipe archive of the bakery. Write `Mono<Recipe> recipe(String id)`, which never blocks the thread of the subscriber. Write `Flux<Recipe> recipes(List<String> ids)`, which makes at most 8 calls at one time, in any order. Then compare your code with the answer. In a scratch run, this form made 20 calls of 50 ms in 165 to 172 ms, at most 8 at one time.",
  "answer": {"lang": "java", "src": DJ, "alt": {"lang": "kotlin", "src": DK}}
 },
 "recap": [
  "With no scheduler, a chain runs on the thread that subscribed. Below a timer, it runs on the thread of the timer.",
  "`publishOn` moves the steps below it. `subscribeOn` moves the source from any line of the chain, and the call nearest to the source decides.",
  "`parallel` has one thread for each core, for calculations and timers. `boundedElastic` has a limit of 10 threads for each core, for blocking calls.",
  "Wrap a blocking call as `Mono.fromCallable(...).subscribeOn(Schedulers.boundedElastic())`, on each inner `Mono`, and give `flatMap` a limit.",
  "`block()` throws an `IllegalStateException` on a thread of `parallel` or `single`. In a chain, use `flatMap`.",
  "One property runs the tasks of `boundedElastic` on virtual threads. The limit of the scheduler stays, so set it too."
 ],
 "quiz": [
  {"q": "On which threads do the steps A and B run?\n\n" + pair(Q1J, Q1K),
   "options": ["A on `single-1`, B on a thread of `parallel`", "A on `main`, and then B on a thread of `parallel`", "A and B on `single-1`", "A on `parallel`, B on `single-1`"],
   "answer": 0,
   "why": "In a scratch run on the test Mac, A printed `single-1` and B printed `parallel-3`. `subscribeOn` moves the source and the `map` below it, although it is the last line. `publishOn` then moves the steps below it to a thread of `parallel`."},
  {"q": "The count of loaves comes from a timer. The code calls `prices.pricePerLoaf().block()` in a `map` below it. A test gives the count as `Mono.just(100)`. What do the test and the real run do?",
   "options": [
    "The two throw an `IllegalStateException`, because `block()` is never permitted in a `map`",
    "The test passes, and the real run throws an `IllegalStateException`",
    "The two pass, because `block()` waits for the price",
    "The test throws, and the real run passes"
   ],
   "answer": 1,
   "why": "In the test, the `map` runs on the thread of the test, which has no mark. In the real run, the `map` runs on a thread of `parallel`, and Reactor refuses `block()` there. On the test Mac, `BlockInParallelDemo` printed the message for the timer and `250.00` for `Mono.just(100)`."},
  {"q": "You need the loaves in 200 shops from the blocking stock database, and the database permits 20 connections. Which chain fits?",
   "options": [
    "`Flux.fromIterable(shops).flatMap(s -> Mono.fromCallable(() -> stock.loavesLeft(s))).subscribeOn(boundedElastic())`",
    "`Flux.fromIterable(shops).flatMap(s -> Mono.fromCallable(() -> stock.loavesLeft(s)).subscribeOn(boundedElastic()), 20)`",
    "`Flux.fromIterable(shops).publishOn(boundedElastic()).map(stock::loavesLeft)`",
    "`Flux.fromIterable(shops).flatMap(s -> Mono.just(stock.loavesLeft(s)), 20).subscribeOn(boundedElastic()).publishOn(parallel())`"
   ],
   "answer": 1,
   "why": "Each inner `Mono` has its own `subscribeOn`, and the limit is 20. A scratch run on the test Mac used 40 shops and calls of 20 ms. This form had 20 calls at one time and took 52 to 59 ms. Each of the other three forms had 1 call at one time and took more than 1,000 ms."},
  {"q": "A service on a computer with 12 cores sets `reactor.schedulers.defaultBoundedElasticOnVirtualThreads=true` and no other property. It starts 1,000 blocking calls, each with its own `subscribeOn(Schedulers.boundedElastic())`. How many calls run at one time?",
   "options": ["1,000: a virtual thread has no limit", "12: one for each core", "120: the limit of the scheduler does not change", "1: a virtual thread runs on one carrier thread"],
   "answer": 2,
   "why": "On the test Mac with 12 cores, `CapDemo` printed `at most 120 at one time` with virtual threads, and the 1,000 calls took 1,020 to 1,037 ms. With `reactor.schedulers.defaultBoundedElasticSize` at 1,000, it printed `at most 1000 at one time` and 183 to 190 ms."},
  {"q": "`loavesLeft(shop)` makes its call on a thread of `boundedElastic`, and shop 4 answers before shop 1. What does the subscriber of `Flux.fromIterable(shops).flatMap(this::loavesLeft, 4)` get first?",
   "options": ["The answer of shop 1, because `flatMap` keeps the order of the input", "The answer of shop 4", "An error, because the answers are not in order", "No item before all four answers are there"],
   "answer": 1,
   "why": "`flatMap` sends each result when it arrives. In the task of this lesson, this form failed the order test with `expected : onNext(10); actual: 40`. `flatMapSequential(this::loavesLeft, 4)` makes the same calls at one time and sends the results in the order of the input.",
   "from": "rx-03"}
 ],
 "flashcards": [
  {"front": "With no scheduler in a chain, which thread runs its steps?", "back": "The thread that called `subscribe()`. Below a timer, the thread of the timer, such as `parallel-1`."},
  {"front": "What does `publishOn(s)` move?", "back": "The steps below it, to one thread of `s`. The steps above it do not change."},
  {"front": "What does `subscribeOn(s)` move?", "back": "The subscription on its way up, so the source runs on `s`. Its line in the chain does not matter."},
  {"front": "Two `subscribeOn` calls in one chain: which one decides the thread of the source?", "back": "The call nearest to the source. `fromCallable(...).subscribeOn(parallel()).subscribeOn(boundedElastic())` ran on `parallel-3` in a scratch run."},
  {"front": "`flatMap(x -> Mono.fromCallable(...))` and then `.subscribeOn(boundedElastic())`: how many calls run at one time?", "back": "One. All calls run on one thread, one after the other. Put `subscribeOn` on each inner `Mono`."},
  {"front": "`Mono.delay(d).map(x -> other.block())`: what does it do?", "back": "It throws an `IllegalStateException`: `block()` is not supported on the thread `parallel-1`. Use `flatMap`."},
  {"front": "What is the limit of `boundedElastic`, and does it change with virtual threads?", "back": "10 threads for each core, and then a queue of 100,000 tasks. It does not change: set `reactor.schedulers.defaultBoundedElasticSize`."}
 ],
 "terms": [
  {"term": "Scheduler", "plain": "An object that gives threads to a chain."},
  {"term": "publishOn", "plain": "The operator that moves the steps below it to a thread of a scheduler."},
  {"term": "subscribeOn", "plain": "The operator that moves the subscription, and with it the source, to a thread of a scheduler."},
  {"term": "parallel", "plain": "The shared scheduler with one thread for each core, for calculations and timers. Never block its threads."},
  {"term": "boundedElastic", "plain": "The shared scheduler for blocking calls: at most 10 threads for each core, and then a queue."},
  {"term": "Blocking call", "plain": "A call that holds its thread until the answer arrives, such as a query through a blocking database driver."},
  {"term": "Non-blocking thread", "plain": "A thread that Reactor marks, such as a thread of `parallel`. `block()` throws an exception on it."},
  {"term": "Virtual thread", "plain": "A light thread of the JDK. When it blocks, it holds no thread of the operating system."}
 ],
 "explain_back": {
  "prompt": "A teammate asks: \"What is the difference between `publishOn` and `subscribeOn`, and which one do I use for a call to our old stock database?\" Explain it without the page.",
  "answer": "The two operators move work to a thread of a scheduler, but on different paths. `publishOn` is on the path of the items: the steps below it run on the new thread, and the steps above it do not change. `subscribeOn` is on the path of the subscription, so the source runs on the new thread from any line of the chain. With two of them, the call nearest to the source decides. For the database, I wrap the call in `Mono.fromCallable` and add `subscribeOn(Schedulers.boundedElastic())` to that `Mono`. In a `flatMap`, each inner `Mono` needs its own `subscribeOn`, and the limit of `flatMap` is the number of connections."
 },
 "deeper": {
  "minutes": 5,
  "body": "Four more results from scratch runs on the test Mac, with Reactor 3.8.8.\n\nA scheduler of your own for one slow service. `Schedulers.newBoundedElastic(4, 100, \"stock\")` has 4 threads and a queue of 100 tasks. Twenty calls of 50 ms ran at most 4 at one time, on threads with names such as `stock-23`, in 289 to 292 ms. A slow database then uses only its own threads. Call `dispose()` on the scheduler when the program stops.\n\nA full queue is an error. A scheduler with 1 thread and a queue of 2 tasks got 10 calls at one time. The chain failed with `Task capacity of bounded elastic scheduler reached while scheduling 1 tasks (3/2)`.\n\n`publishOn` also changes the requests. A source of 1,000 items above a `publishOn` got the requests 256, 192, 192, 192, 192 and 192. The lesson \"Backpressure in practice\" uses this number.\n\nA calculation on many cores. `Flux.range(1, 8).parallel(4).runOn(Schedulers.parallel())` ran its `map` on four threads, `parallel-4` to `parallel-7`. After `sequential()`, the order of the results was different in each run. With no `runOn`, the `map` ran on `main`, and the order stayed.\n\nThe check of `block()` does not find a blocking call such as `Thread.sleep`. The Reactor team has a tool for that, [BlockHound](https://github.com/reactor/BlockHound). This lesson did not run it."
 },
 "sources": [
  {"title": "Reactor reference: threading and schedulers (source, 3.8.x)", "url": GUIDE},
  {"title": "Schedulers source and Javadoc: the sizes, the limits and the virtual threads (reactor-core 3.8.x)", "url": SCHED},
  {"title": "Reactor FAQ: how to wrap a synchronous, blocking call (source, 3.8.x)", "url": FAQ},
  {"title": "Flux Javadoc source: publishOn, subscribeOn, flatMap (reactor-core 3.8.x)", "url": FLUX},
  {"title": "Mono Javadoc source: block, fromCallable (reactor-core 3.8.x)", "url": MONO}
 ]
}
out = ROOT / "content/lessons/rx-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
