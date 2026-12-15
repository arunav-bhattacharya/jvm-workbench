"""Lesson exec-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/exec-06.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/retrofit/exec-06.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import fig2
from fig2 import Svg, figure, tw

lab = "labs/executors/src"
P = "java/workbench/executors/l06"
K = "kotlin/workbench/executors/l06"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :executors:demo -Pmain=workbench.executors.l06.{name}"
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
def body(text, **pairs):
    """Put each code pair in its place: the text has a line @NAME@ for the pair NAME."""
    for k, v in pairs.items():
        assert f"@{k}@" in text, k
        text = text.replace(f"@{k}@", v)
    assert not re.search(r"@[A-Z]+@", text), "a pair has no place"
    return text

def spans(wide, label, rows, top, ticks):
    """Bars on a time axis. rows: (name, from, to, hue, text at the right edge). top: the value at the right
    end of the axis. Each bar starts and ends at its two times."""
    valw = max(tw(r[4], "lbl num") for r in rows)
    n = len(rows)
    if wide:
        left = 10 + max(tw(r[0]) for r in rows) + 14
        span = 700 - left - valw - 24
        s = Svg(700, 16 + n * 34 + 26, label)
        for v in ticks:
            x = left + span * v / top
            s.line(x, 10, x, 16 + n * 34, "axis")
            s.text(x, 16 + n * 34 + 18, f"{v} ms", "cap sm mute")
        for i, (name, lo, hi, hue, txt) in enumerate(rows):
            y = 16 + i * 34
            s.text(10, y + 17, name, "lbl", "start")
            s.rect(left + span * lo / top, y, max(2, span * (hi - lo) / top), 24, "bar " + hue, rx=3)
            s.text(690, y + 17, txt, "lbl num", "end")
        return s.svg()
    left, span = 10, 340 - 20 - valw - 12
    s = Svg(340, n * 46 + 28, label)
    base = n * 46 + 4
    s.line(left, base, left + span, base, "axis")
    for v in ticks:
        x = left + span * v / top
        s.line(x, base, x, base + 5, "axis")
        s.text(max(x, 22), base + 19, f"{v} ms", "cap sm mute")
    for i, (name, lo, hi, hue, txt) in enumerate(rows):
        y = i * 46
        s.text(left, y + 15, name, "lbl", "start")
        s.rect(left + span * lo / top, y + 20, max(2, span * (hi - lo) / top), 18, "bar " + hue, rx=3)
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()

def table(wide, label, heads, rows, acc):
    """Two columns: a case on the left, its answer on the right, and an arrow between them.
    rows: (case, answer). acc: the row whose answer has the accent."""
    if wide:
        s = Svg(700, 26 + len(rows) * 46 - 8, label)
        lx, lw, rx, rw, hc = 10, 330, 390, 300, "cap mute"
    else:
        s = Svg(340, 26 + len(rows) * 46 - 8, label)
        lx, lw, rx, rw, hc = 2, 198, 218, 120, "cap sm mute"
    s.text(lx + lw / 2, 16, heads[0], hc)
    s.text(rx + rw / 2, 16, heads[1], hc)
    for i, (case, answer) in enumerate(rows):
        y = 26 + i * 46
        s.card(lx, y, lw, 38, case, "stone")
        s.card(rx, y, rw, 38, answer, "acc" if i == acc else "sky")
        s.line(lx + lw + (4 if wide else 2), y + 19, rx - (4 if wide else 2), y + 19, "ln", head=True)
    return s.svg()

# ------------------------------------------------------------------ part 1
S0 = body("""Use a `CompletableFuture` when a result arrives later and the caller must not wait for it. You give it the next step, and the caller goes on.

The checkout of a shop needs the price of a cart from the cart service, and the call takes 300 ms. With a `Future`, a thread calls `get()` and waits:

@WAIT@

For those 300 ms, the thread does no other work. The arithmetic of Little's law gives the cost: 400 checkouts in a second, times 0.3 seconds, is 120 threads that only wait.

A `CompletableFuture` is a `Future` that also takes a next step:

@STEP@

`supplyAsync` gives the task to the pool `io` and returns at once. `thenAccept` adds a step for the result, and it also returns at once. When the price arrives, the step runs.

`NextStepDemo` runs the two versions. On the test Mac (Apple M2 Max, 12 cores, JDK 25), one run printed:

```text
Future:            main waited 314 ms in get() for 100.00
CompletableFuture: main was free after 1 ms
CompletableFuture: the next step got 100.00 after 301 ms, on io-1
```

In three runs, `main` waited 311 to 319 ms in `get()`. With the step, `main` was free after 1 ms, and the step ran after 301 to 302 ms. The thread `io-1` made the call, and then it ran the step. No second thread waited for the price. The times change with the load of the computer.

Three calls give you a `CompletableFuture`:

- `supplyAsync(task, pool)` runs a task that returns a value.
- `runAsync(task, pool)` runs a task with no result.
- `new CompletableFuture<>()` makes an empty one. A library keeps it, and calls `complete(value)` when its answer arrives.

The payment client of the lab uses the third way: its `charge` method returns a `CompletableFuture<String>`.

Next action: run the box below, and compare the two times of `main`.""",
 WAIT=pair('''Future<BigDecimal> price = io.submit(() -> prices.priceEur(cart));
BigDecimal eur = price.get();                       // this thread waits here for 300 ms''',
           '''val price = io.submit<BigDecimal> { prices.priceEur(cart) }
val eur = price.get()                               // this thread waits here for 300 ms'''),
 STEP=pair('''CompletableFuture<BigDecimal> price =
        CompletableFuture.supplyAsync(() -> prices.priceEur(cart), io);   // starts now, on io
price.thenAccept(eur -> show(eur));                                       // the next step''',
           '''val price: CompletableFuture<BigDecimal> =
    CompletableFuture.supplyAsync({ prices.priceEur(cart) }, io)          // starts now, on io
price.thenAccept { eur -> show(eur) }                                     // the next step'''))

rows0 = [("With get() on a Future", 314, "314 ms", "sky"), ("With a next step", 1, "1 ms", "mint")]
aria0 = ("Bars: the time that the main thread was not free while a call of 300 milliseconds ran. "
         "With get() on a Future: 314 milliseconds. With a next step on a CompletableFuture: 1 millisecond.")
FIG0 = figure("With `get()`, `main` waited 314 ms for the price; with a next step, `main` was free after 1 ms",
              "The time that `main` was not free, in milliseconds. The call to the cart service takes 300 ms.",
              fig2.bars(rows0, 330, aria0, accent=0), fig2.bars(rows0, 330, aria0, accent=0, wide=False),
              "One run of `NextStepDemo` on the test Mac. Three runs gave 311 to 319 ms with `get()`, and 1 ms with a next step.")

# ------------------------------------------------------------------ part 2 (the video is here)
S1 = body("""Choose the method by the form of the step that you add. Each method returns a new `CompletableFuture` for the result of that step.

A **stage** is one future together with the step that completes it. Three forms of step cover most code:

| Your step | Method | The result |
|---|---|---|
| Plain code: a value in, a value out | `thenApply` | `CompletableFuture<U>` |
| A call that returns its own future | `thenCompose` | `CompletableFuture<U>` |
| A second future, and code for the two results | `thenCombine` | `CompletableFuture<V>` |

`StagesDemo` uses the three methods. Its `receiptFor` is a call to a receipt service, and it returns a `CompletableFuture<String>`:

@THREE@

On the test Mac, three runs printed the same lines:

```text
thenApply(n -> n * 7):        42
thenApply(receiptFor):        a CompletableFuture, isDone=false
thenCompose(receiptFor):      receipt for 42 USD
price.thenCombine(tax, sum):  108
```

Line 1 is plain code: 6 times 7.

Line 2 is the trap. `thenApply` puts the result of the step into a new future, and the step returns a future. So you get a future in a future. `join()` on the outer one gave the inner one, and that was not complete.

Line 3 is the same step with `thenCompose`. It gives one future, which is complete when the receipt is there. If you know `Optional` or streams: `thenApply` is `map`, and `thenCompose` is `flatMap`.

Line 4 has two futures, a price and a tax. `thenCombine` runs its step when the two are complete, with the two results.

One more rule: when a step throws, the steps after it do not run. In a test on the test Mac, the future of the last step failed, with the exception of the first step as its cause. "CompletableFuture: errors, timeouts and fan-out" shows how to handle that.

Next action: run the box below, and find the line where `join()` gives a future.""",
 THREE=pair('''CompletableFuture<Integer> amount = six.thenApply(n -> n * 7);                  // 6 becomes 42
CompletableFuture<CompletableFuture<String>> nested = amount.thenApply(n -> receiptFor(n, io));
CompletableFuture<String> flat = amount.thenCompose(n -> receiptFor(n, io));
CompletableFuture<Integer> total = price.thenCombine(tax, Integer::sum);''',
            '''val amount = six.thenApply { n -> n * 7 }                                       // 6 becomes 42
val nested: CompletableFuture<CompletableFuture<String>> = amount.thenApply { n -> receiptFor(n, io) }
val flat: CompletableFuture<String> = amount.thenCompose { n -> receiptFor(n, io) }
val total = price.thenCombine(tax) { p, t -> p + t }'''))

def fig_nested(wide):
    label = ("Two drawings of one step that returns a future. With thenApply, the result is a CompletableFuture that holds a second "
             "CompletableFuture, and the String is in the second one. With thenCompose, the result is one CompletableFuture that holds the String.")
    if wide:
        s = Svg(700, 144, label)
        s.text(175, 16, "thenApply(receiptFor)", "cap mute")
        s.rect(20, 26, 310, 112, "card stone")
        s.text(32, 47, "CompletableFuture", "lbl", "start")
        s.rect(34, 56, 282, 72, "card acc")
        s.text(46, 77, "CompletableFuture", "lbl on-acc", "start")
        s.card(46, 88, 110, 30, "String")
        s.text(525, 16, "thenCompose(receiptFor)", "cap mute")
        s.rect(370, 26, 310, 76, "card stone")
        s.text(382, 47, "CompletableFuture", "lbl", "start")
        s.card(384, 60, 110, 30, "String")
        return s.svg()
    s = Svg(340, 244, label)
    s.text(170, 16, "thenApply(receiptFor)", "cap sm mute")
    s.rect(10, 24, 320, 112, "card stone")
    s.text(22, 45, "CompletableFuture", "lbl", "start")
    s.rect(24, 54, 292, 72, "card acc")
    s.text(36, 75, "CompletableFuture", "lbl on-acc", "start")
    s.card(36, 86, 110, 30, "String")
    s.text(170, 158, "thenCompose(receiptFor)", "cap sm mute")
    s.rect(10, 166, 320, 74, "card stone")
    s.text(22, 187, "CompletableFuture", "lbl", "start")
    s.card(24, 198, 110, 30, "String")
    return s.svg()

FIG1 = figure("For a step that returns a future, `thenApply` gives a future in a future, and `thenCompose` gives one future",
              "One step, `receiptFor`, added in two ways. Each frame is one `CompletableFuture`.",
              fig_nested(True), fig_nested(False),
              "From `StagesDemo` on the test Mac: with `thenApply`, `join()` gave the inner `CompletableFuture`, and it was not complete.")

# ------------------------------------------------------------------ part 3
S2 = body("""Call `supplyAsync` for each independent call before you add a step. The work starts at the call of `supplyAsync`, and not at `thenCombine`.

The checkout needs two answers. The cart service gives the price in euros. The rate service gives the exchange rate: the dollars that one euro buys. Each call takes 300 ms.

`CombineDemo` has two versions. The first one starts the two calls, and then it combines them:

@SIDE@

The second one puts the rate call in a step, with `thenCompose`:

@CHAIN@

The two versions are asynchronous: in each one, `main` builds the pipeline and goes on. On the test Mac, the first version printed:

```text
  18 ms  main   pipeline built, nothing has arrived yet
 324 ms  io-1   price is 100.00 EUR
 327 ms  io-2   rate is 1.0842
 334 ms  main   charge 108.42 USD
```

With `-Pargs=chain`, the second version printed:

```text
  15 ms  main   pipeline built, nothing has arrived yet
 324 ms  io-1   price is 100.00 EUR
 638 ms  io-2   rate is 1.0842
 640 ms  main   charge 108.42 USD
```

The amount is the same, and the time is almost two times as long. In three runs, the first version took 331 to 334 ms, and the chain took 636 to 649 ms. No error and no warning shows the difference.

Why? A step runs only when the stage before it is complete. In the chain, the `supplyAsync` for the rate is in a step. So the rate call started at 324 ms, when the price arrived.

So use `thenCompose` only when the second call needs the result of the first call. The charge of a card needs the amount, so it belongs in a step. The rate does not need the price.

Next action: run the box below in the two modes, and compare the time of the line `rate is`.""",
 SIDE=pair('''// the two calls start now
CompletableFuture<BigDecimal> price = CompletableFuture.supplyAsync(CombineDemo::priceEur, io);
CompletableFuture<BigDecimal> rate = CompletableFuture.supplyAsync(CombineDemo::eurToUsd, io);
usd = price.thenCombine(rate, BigDecimal::multiply);''',
           '''// the two calls start now
val price = CompletableFuture.supplyAsync(::priceEur, io)
val rate = CompletableFuture.supplyAsync(::eurToUsd, io)
price.thenCombine(rate) { p, r -> p * r }'''),
 CHAIN=pair('''// the rate call starts only when the price has arrived
usd = CompletableFuture.supplyAsync(CombineDemo::priceEur, io)
        .thenCompose(p -> CompletableFuture.supplyAsync(CombineDemo::eurToUsd, io)
                .thenApply(p::multiply));''',
            '''// the rate call starts only when the price has arrived
CompletableFuture.supplyAsync(::priceEur, io)
    .thenCompose { p -> CompletableFuture.supplyAsync(::eurToUsd, io).thenApply { r -> p * r } }'''))

rows2 = [("Side by side: price", 18, 324, "sky", "to 324 ms"), ("Side by side: rate", 18, 327, "sky", "to 327 ms"),
         ("Chain: price", 15, 324, "sky", "to 324 ms"), ("Chain: rate", 324, 638, "acc", "to 638 ms")]
aria2 = ("Bars on a time axis from 0 to 700 milliseconds. Side by side: the price call runs from 18 to 324 milliseconds and the rate "
         "call from 18 to 327. Chain: the price call runs from 15 to 324 milliseconds, and the rate call starts only then and runs to 638.")
FIG2 = figure("In the chain, the rate call started only at 324 ms, so the charge came at 640 ms and not at 334 ms",
              "Each bar is one call of 300 ms, from its start to its end.",
              spans(True, aria2, rows2, 700, (0, 300, 600)), spans(False, aria2, rows2, 700, (0, 300, 600)),
              "One run of `CombineDemo` in each mode on the test Mac. Three runs gave 331 to 334 ms side by side, and 636 to 649 ms in the chain.")

# ------------------------------------------------------------------ part 4
S3 = body("""Give `supplyAsync` a pool for each call that waits. With no pool, the task runs on `ForkJoinPool.commonPool()`, and the whole JVM shares that pool.

@POOL@

The common pool has one thread fewer than the computer has cores: 11 on the test Mac. Each parallel stream uses it, and each library that calls `supplyAsync` with no pool. It is made for short computation.

`SharedPoolDemo` shows the cost of a slow call there. It starts 11 calls of 300 ms with no pool, one for each thread of the common pool. Then a different part of the program starts one small task, also with no pool. On the test Mac, one run printed:

```text
threads in the common pool: 11
11 slow calls of 300 ms, the first on ForkJoinPool.commonPool-worker-1
a small task with no pool waited 303 ms for a thread
```

In three runs, the small task waited 300 to 304 ms. With `-Pargs=io`, the slow calls go to their own pool, and the small task waited 1 ms in each of three runs.

A parallel stream pays in the same way. In a test on the test Mac, a parallel stream of 240 items took 155 to 157 ms. While 11 slow calls held the common pool, it took 1,025 to 1,027 ms.

A small container makes this worse, and the JDK version changes how. In a container with 2 CPUs, the common pool has one thread. `WhoRunsItDemo` with `-Pargs=1cpu` sets that size:

- On JDK 25, the three calls with no pool ran on `ForkJoinPool.commonPool-worker-1`, one after the other.
- On JDK 21.0.13 on the same Mac, they ran on `Thread-0`, `Thread-1` and `Thread-2`: a new thread for each task, with no limit.

Neither is correct for a call that waits.

The pool that you give can be a fixed pool, with a size from "Sizing a pool: CPU-bound, IO-bound and Little's law". It can also be `Executors.newVirtualThreadPerTaskExecutor()`. In a test, a task that got this executor ran on a virtual thread.

Next action: run the box below with no argument and with `io`, and compare the last line.""",
 POOL=pair('''CompletableFuture.supplyAsync(() -> prices.priceEur(cart));        // no pool: the common pool of the JVM
CompletableFuture.supplyAsync(() -> prices.priceEur(cart), io);    // your pool, for calls that wait''',
           '''CompletableFuture.supplyAsync { prices.priceEur(cart) }            // no pool: the common pool of the JVM
CompletableFuture.supplyAsync({ prices.priceEur(cart) }, io)       // your pool, for calls that wait'''))

rows3 = [("Slow calls on the common pool", 303, "303 ms", "sky"), ("Slow calls on their own pool", 1, "1 ms", "mint")]
aria3 = ("Bars: the time that a small task with no pool waited for a thread while 11 calls of 300 milliseconds ran. "
         "Slow calls on the common pool: 303 milliseconds. Slow calls on their own pool: 1 millisecond.")
FIG3 = figure("While 11 slow calls held the common pool, a small task waited 303 ms for a thread",
              "The wait of one small task with no pool, in milliseconds. Each slow call takes 300 ms.",
              fig2.bars(rows3, 320, aria3, accent=0), fig2.bars(rows3, 320, aria3, accent=0, wide=False),
              "One run of `SharedPoolDemo` in each mode on the test Mac. Three runs gave 300 to 304 ms, and 1 ms with the pool `io`.")

# ------------------------------------------------------------------ part 5
S4 = """Keep a plain step short. `thenApply`, `thenCompose`, `thenCombine` and `thenAccept` take no pool, so the step runs on a thread that you do not choose.

Two cases decide the thread:

- The stage before still runs when you add the step. Then the thread that completes that stage runs the step.
- The stage before is already complete. Then the thread that adds the step runs it at once.

`WhichThreadDemo` shows the two cases, and the two `Async` variants. On the test Mac, three runs printed the same lines:

```text
1. thenApply on a finished future:    main
2. thenApply attached while running:  io-1
3. thenApplyAsync(fn):                ForkJoinPool.commonPool-worker-1
4. thenApplyAsync(fn, cpu):           cpu-1
```

In line 1, the future was complete, so `main` ran the step. In line 2, the task still slept on `io-1`. When it returned, `io-1` ran the step.

For a short step, that is correct: no queue and no change of thread. A multiplication of a price by a rate is such a step. In a test, the function of `thenCombine` ran on `io-2`, the thread of the call that ended last.

The problem is a slow step on a thread that is not yours. A client library can complete its futures on its own thread, and that thread serves many requests. In a test on the test Mac, a thread with the name `bank-callback-1` called `complete()`, and the plain step ran on `bank-callback-1`. With a plain step of 250 ms, `complete()` returned after 260 ms. For that time, the thread of the library did no other work.

The `Async` variants move the step:

- `thenApplyAsync(fn)` gives the step to the common pool, as `supplyAsync` with no pool does.
- `thenApplyAsync(fn, pool)` gives it to the pool that you name. Use it for a step that is slow or that waits.

In the same test, with `thenRunAsync(step, io)`, `complete()` returned after 0 ms.

Next action: run the box below, and explain why line 2 does not show `main`."""

def fig_thread(wide):
    label = ("Four calls and the thread that ran the step. thenApply on a stage that is complete: main, the caller. thenApply on a stage "
             "that still runs: io-1, the thread that completes the stage. thenApplyAsync with no pool: a thread of the common pool. "
             "thenApplyAsync with the pool cpu: cpu-1.")
    rows = ([("thenApply, the stage is complete", "main, the caller"), ("thenApply, the stage still runs", "io-1, it completes the stage"),
             ("thenApplyAsync(fn)", "a thread of the common pool"), ("thenApplyAsync(fn, cpu)", "cpu-1")] if wide else
            [("thenApply, complete", "main"), ("thenApply, still runs", "io-1"),
             ("thenApplyAsync(fn)", "common pool"), ("...Async(fn, cpu)", "cpu-1")])
    return table(wide, label, ("The call", "The thread that ran the step" if wide else "The thread"), rows, 1)

FIG4 = figure("The thread that completed the stage, `io-1`, ran the plain `thenApply` step",
              "Four ways to add a step, and the thread that ran the step in each case.",
              fig_thread(True), fig_thread(False),
              "The four lines of `WhichThreadDemo` on the test Mac, the same in three runs.")

# ------------------------------------------------------------------ part 6
S5 = body("""Wait for the result one time, at the edge of the program, with a time limit. Never call `join()` or `get()` in a step.

The edge is the place where your code gives the result to the outside: a request handler, `main` or a test.

@EDGE@

Two methods wait, and they are different in three ways:

- `get()` throws the checked `ExecutionException`, with the failure as its cause. `join()` throws the unchecked `CompletionException`, also with the failure as its cause.
- `get(timeout, unit)` has a time limit. `join()` has none.
- `get()` stops for an interrupt. In a test on the test Mac, a thread in `join()` still waited 200 ms after an interrupt.

So `get` with a time limit is the method for the edge.

In a step, a wait holds a thread of the pool. `WaitInsideDemo` has a pool `io` with one thread, and a step that calls `join()` on the rate call:

@INSIDE@

On the test Mac, one run printed:

```text
no result after 1024 ms: get(1, SECONDS) threw TimeoutException
thread io-1 is WAITING
after shutdownNow(): io-1 is WAITING
```

`io-1` runs the step, and the step waits in `join()` for the rate call. The rate call is in the queue of the pool, and it waits for `io-1`. Neither can end, and the interrupt of `shutdownNow()` changes nothing. With `-Pargs=compose`, the step uses `thenCompose`, and the result came after 226 to 240 ms in six runs.

More threads only hide the problem. In a test with a pool of 4 threads, 3 checkouts at the same time ended after 318 ms. With 4 checkouts at the same time, none ended in one second.

Next action: run the box below in the two modes, and write the state of `io-1`.""",
 EDGE=pair('''// a request thread can wait, with a limit
Receipt r = checkout.checkout(cart, "USD").get(2, TimeUnit.SECONDS);''',
           '''// a request thread can wait, with a limit
val r = checkout.checkout(cart, "USD").get(2, TimeUnit.SECONDS)'''),
 INSIDE=pair('''price.thenApply(p -> p.multiply(
        CompletableFuture.supplyAsync(WaitInsideDemo::eurToUsd, io).join()));   // io-1 waits here''',
             '''price.thenApply { p ->
    p * CompletableFuture.supplyAsync(::rateEurToUsd, io).join()                // io-1 waits here
}'''))

rows5 = [("join() in the step", 1000, "no result in 1,000 ms", "sky"), ("thenCompose", 229, "229 ms", "mint")]
aria5 = ("Bars: the time to the result of a checkout on a pool with one thread. With join() in the step: no result in 1,000 "
         "milliseconds. With thenCompose: 229 milliseconds.")
FIG5 = figure("With `join()` in a step, the pool of one thread gave no result in one second; with `thenCompose`, it took 229 ms",
              "The time to the result, in milliseconds. The price call and the rate call take 100 ms each.",
              fig2.bars(rows5, 1000, aria5, accent=0), fig2.bars(rows5, 1000, aria5, accent=0, wide=False),
              "`WaitInsideDemo` on the test Mac. With `join()`: a `TimeoutException` after 1,015 to 1,024 ms in four runs. With `compose`: 226 to 240 ms in six runs.")

# ------------------------------------------------------------------ the record
L = {
 "id": "exec-06",
 "format": 2,
 "title": "CompletableFuture: composing async steps",
 "minutes": 65,
 "goal": "By the end, you can build a pipeline with `supplyAsync`, `thenApply`, `thenCompose` and `thenCombine` that makes no thread wait. You can say which thread runs each step.",
 "before": [
  {"id": "exec-01", "idea": "A pool runs each task that you submit on one of its threads."},
  {"id": "exec-03", "idea": "Little's law: the threads in use are the arrivals in a second, times the seconds that each one holds a thread."},
  {"id": "exec-04", "idea": "`Future.get()` makes the caller wait, and a time limit on `get()` ends only the wait."}
 ],
 "warmup": {
  "q": "A price call and a rate call take 300 ms each. The code is `supplyAsync(price, io).thenCompose(p -> supplyAsync(rate, io).thenApply(p::multiply))`. After how long is the result ready?",
  "options": ["After about 300 ms: the two calls are asynchronous, so they run at the same time",
              "After about 300 ms, but only if the pool `io` has two threads or more",
              "After about 600 ms",
              "Never: a step cannot call `supplyAsync`"],
  "answer": 2,
  "why": "The rate call is in a step, and a step runs only when the stage before it is complete. So the rate call starts when the price arrives. On the test Mac, `CombineDemo` with `chain` took 636 to 649 ms in three runs. With the two calls started first, it took 331 to 334 ms."
 },
 "sections": [
  {"h": "A Future with a next step: the caller does not wait", "body": S0, "figure": FIG0,
   "refs": [{"title": "CompletableFuture (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CompletableFuture.html", "kind": "docs"}],
   "try": {"title": "See which thread waits", "minutes": 3,
    "steps": ["Run the command of the box from the `labs` folder.",
              "Find the time that `main` waited with `get()`.",
              "Find the thread that ran the next step."],
    "code": jv("NextStepDemo"),
    "expect": "`main` waits about 310 ms in `get()`. With the `CompletableFuture`, `main` is free after about 1 ms, and the step runs after about 300 ms on an `io` thread. On the test Mac, three runs gave 311 to 319 ms, 1 ms and 301 to 302 ms."}},
  {"h": "Choose the method by the step: thenApply, thenCompose, thenCombine", "body": S1, "figure": FIG1,
   "try": {"title": "Find the future in a future", "minutes": 4,
    "steps": ["Read `StagesDemo`, and write the output that you expect for each of its four lines.",
              "Run the command of the box, and compare.",
              "In the line of `flat`, change `thenCompose` to `thenApply`, and run the command again. Then undo the change."],
    "code": jv("StagesDemo"),
    "expect": "Line 2 prints `a CompletableFuture, isDone=false`: the result of the step is a future, and nobody waits for it. Line 3 prints `receipt for 42 USD`. With `thenApply` in the line of `flat`, the code does not compile: `javac` reports `incompatible types`."}},
  {"h": "Start each call first, then combine", "body": S2, "figure": FIG2,
   "try": {"title": "Side by side, or in a chain", "minutes": 4,
    "steps": ["Run `CombineDemo` with the command of the box, and read the time of each line.",
              "Write the total time that you expect when the rate call is in `thenCompose`.",
              "Add `-Pargs=chain` to the command, and run it again."],
    "code": jv("CombineDemo"),
    "expect": "Side by side, the price and the rate arrive at about 325 ms, and the charge follows. In the chain, the rate arrives at about 640 ms. On the test Mac, three runs gave 331 to 334 ms and 636 to 649 ms for the charge."}},
  {"h": "With no pool, the work runs on the common pool of the JVM", "body": S3, "figure": FIG3,
   "refs": [{"title": "ForkJoinPool.commonPool (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ForkJoinPool.html#commonPool()", "kind": "docs"}],
   "try": {"title": "Fill the common pool", "minutes": 3,
    "steps": ["Run `SharedPoolDemo` with the command of the box, and read the last line.",
              "Add `-Pargs=io` to the command, and run it again.",
              "Compare the wait of the small task in the two runs."],
    "code": jv("SharedPoolDemo"),
    "expect": "With no pool, the slow calls hold each thread of the common pool, and the small task waits about 300 ms. With `io`, it waits about 1 ms. On the test Mac, three runs gave 300 to 304 ms and 1 ms. Your first line shows one thread fewer than your cores."}},
  {"h": "A plain step runs on the thread that completes the stage before it", "body": S4, "figure": FIG4,
   "try": {"title": "Predict four thread names", "minutes": 3,
    "steps": ["Read `WhichThreadDemo`, and write the thread that you expect for each line.",
              "Run the command of the box, and compare.",
              "Explain why line 2 does not show `main`."],
    "code": jv("WhichThreadDemo"),
    "expect": "`main`, `io-1`, `ForkJoinPool.commonPool-worker-1` and `cpu-1`, as in three runs on the test Mac. Line 2 shows `io-1` because `main` added the step while the task still slept. In a test, `main` added a step 50 ms after the stage was complete, and `main` ran that step."}},
  {"h": "Wait one time, at the edge, with a time limit", "body": S5, "figure": FIG5,
   "try": {"title": "Wait in a step, then compose", "minutes": 3,
    "steps": ["Run `WaitInsideDemo` with the command of the box. The run takes about one second.",
              "Write the state of `io-1`, and say what it waits for.",
              "Add `-Pargs=compose` to the command, and run it again."],
    "code": jv("WaitInsideDemo"),
    "expect": "The first run prints `no result` after about 1,020 ms, and `io-1` is `WAITING` before and after `shutdownNow()`. With `compose`, the result `108.42 USD` comes after about 230 ms. On the test Mac: 1,015 to 1,024 ms in four runs, and 226 to 240 ms in six runs."}}
 ],
 "analogy": "A kitchen gets an order for table 4: steak with pepper sauce. The steak goes on the grill and the sauce on the stove, at the same time. The ticket of the order carries the next step: when the steak and the sauce are ready, put them on a plate. No cook stands at the grill and waits. The cook who completes the last part reads the ticket and does the next step.\n\nThe picture breaks at a slow step. A real cook gives a slow job to a colleague. A plain `thenApply` does not: the thread that completes the stage runs the step.",
 "in_your_world": "You meet `CompletableFuture` at each client that does not make its caller wait. The HTTP client of the JDK is one example: `HttpClient.sendAsync` returns a `CompletableFuture`. You also meet it in a service that calls two or three other services for one request, such as a checkout or a product page. There, two rules of this lesson decide the response time and the number of threads. Start the independent calls first, and give each call that waits a pool.",
 "mistake": "The usual mistake is `supplyAsync` with one argument for a call that waits. It passes each test, because one call on the common pool is fast. Under load, the slow calls hold the threads of the common pool, and each parallel stream of the program waits. Search your code for `supplyAsync(` and `runAsync(` with one argument. Give each one a pool, or make sure that its task only computes.",
 "compare": {
  "title": "Two calls side by side, in Java and Kotlin",
  "java": {"title": "CombineDemo.java (the pipeline)", "src": "CompletableFuture<BigDecimal> price = CompletableFuture.supplyAsync(CombineDemo::priceEur, io);\nCompletableFuture<BigDecimal> rate = CompletableFuture.supplyAsync(CombineDemo::eurToUsd, io);\nCompletableFuture<BigDecimal> usd = price.thenCombine(rate, BigDecimal::multiply);\n\nlog(\"charge \" + usd.join().setScale(2, RoundingMode.HALF_EVEN) + \" USD\");\n"},
  "kotlin": {"title": "CombineDemo.kt (the pipeline)", "src": "val price = CompletableFuture.supplyAsync(::priceEur, io)\nval rate = CompletableFuture.supplyAsync(::eurToUsd, io)\nval usd = price.thenCombine(rate) { p, r -> p * r }\n\nlog(\"charge ${usd.join().setScale(2, RoundingMode.HALF_EVEN)} USD\")\n"},
  "note": "The two versions ran on the test Mac. The Java version printed the charge after 331 to 334 ms in three runs, and the Kotlin version after 363 ms in one run. The class and its rules are the same from the two languages.\n\nThree details are different in Kotlin. The function of `thenCombine` is the last parameter, so the lambda stands after the parentheses. The pool is the last parameter of `supplyAsync`, so a lambda goes in the parentheses: `supplyAsync({ ... }, io)`. And `p * r` calls `multiply`, because Kotlin has operators for `BigDecimal`."
 },
 "worked": {
  "title": "Change a delivery order that waits into a pipeline",
  "steps": [
   {"say": "A food delivery shop confirms each order. It reads the address of the customer (40 ms) and the time that the kitchen needs (60 ms). Then it books a rider with a client that returns a `CompletableFuture` (120 ms). In a test on the test Mac, this version took 234 to 241 ms, and one thread waited all that time. Before you read on, mark each call that needs the result of a different call.",
    "code": "String confirm(String orderId) {\n    Address address = customers.address(orderId);            // 40 ms\n    Duration cooking = kitchen.cookTime(orderId);            // 60 ms\n    Ride ride = riders.book(new RideRequest(address, cooking)).join();   // 120 ms\n    return \"Your food arrives at \" + ride.eta();\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "fun confirm(orderId: String): String {\n    val address = customers.address(orderId)                 // 40 ms\n    val cooking = kitchen.cookTime(orderId)                  // 60 ms\n    val ride = riders.book(RideRequest(address, cooking)).join()   // 120 ms\n    return \"Your food arrives at ${ride.eta}\"\n}"},
   {"say": "The address and the kitchen time are independent. The rider needs the two, and the message needs the rider. So the shortest time is the longer of 40 and 60 ms, plus 120 ms: 180 ms. Start the two lookups first, on the pool `io`, because they wait.",
    "code": "// 1. start the independent lookups\nCompletableFuture<Address> address = CompletableFuture.supplyAsync(() -> customers.address(orderId), io);\nCompletableFuture<Duration> cooking = CompletableFuture.supplyAsync(() -> kitchen.cookTime(orderId), io);", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "// 1. start the independent lookups\nval address = CompletableFuture.supplyAsync({ customers.address(orderId) }, io)\nval cooking = CompletableFuture.supplyAsync({ kitchen.cookTime(orderId) }, io)"},
   {"say": "Combine the two with `thenCombine`: the request for a rider is plain code. The rider client returns its own future, so add it with `thenCompose`. End with `thenApply` for the message.",
    "code": "return address\n        .thenCombine(cooking, (a, t) -> new RideRequest(a, t))      // 2. the two results\n        .thenCompose(riders::book)                                  // 3. a call that returns a future\n        .thenApply(ride -> \"Your food arrives at \" + ride.eta());   // 4. plain code", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "return address\n    .thenCombine(cooking) { a, t -> RideRequest(a, t) }         // 2. the two results\n    .thenCompose(riders::book)                                  // 3. a call that returns a future\n    .thenApply { ride -> \"Your food arrives at ${ride.eta}\" }   // 4. plain code"},
   {"say": "The method now returns a `CompletableFuture<String>`, and it waits for nothing. The request handler waits one time, with a limit. In the same test, the pipeline was built after 0 to 1 ms, and the message came after 193 to 200 ms.",
    "code": "String message = confirm(orderId).get(2, TimeUnit.SECONDS);   // 5. one wait, at the edge", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "val message = confirm(orderId).get(2, TimeUnit.SECONDS)       // 5. one wait, at the edge"}
  ]
 },
 "lab": {
  "title": "Build a checkout that does not wait",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/Checkout.java", f"{lab}/main/{P}/PaymentGateway.java", f"{lab}/main/{P}/Receipt.java"],
  "run": "./gradlew :executors:test --tests 'workbench.executors.l06.*'",
  "steps": [
   "Run the tests, and read the Javadoc of `Checkout.checkout`. On the test Mac, all six tests failed before the work.",
   "Start the two slow calls first: `supplyAsync` for `prices.priceEur(cartId)` and for `fx.rate(\"EUR\", currency)`, each on `io`.",
   "Combine them with `thenCombine`. The amount is `price.multiply(rate).setScale(2, RoundingMode.HALF_EVEN)`.",
   "Add the charge with `thenCompose`, because `gateway.charge` returns a `CompletableFuture<String>`. Make the `Receipt` from the amount and the charge id.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "`fetchesInParallel` makes each call wait at a barrier for the other call. If it fails, your rate call starts only after the price.",
   "`composesTheCharge` gives the checkout a pool with one thread. If it fails, a step calls `join()` or `get()` on the future of the gateway.",
   "The receipt needs the amount, and the amount is only in the lambda of `thenCompose`. In that lambda, add `.thenApply(chargeId -> new Receipt(...))` to the future of the gateway."
  ],
  "done_when": "All six tests in `CheckoutTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Two lookups and one send",
  "minutes": 5,
  "prompt": "Close this page. Write `CompletableFuture<Void> sendPointsReminder(String customerId)`. It gets the name of the customer (`customers.name(id)`) and the loyalty points (`loyalty.points(id)`) side by side on `io`: the two calls wait. It makes a line such as `\"Ana: 1250 points\"`, and sends it with `mailer.send(line)`, which returns a `CompletableFuture<Void>`. No thread waits. Then compare your code with the answer.",
  "answer": {"lang": "java", "title": "Reminder.java", "src": "CompletableFuture<Void> sendPointsReminder(String customerId) {\n    CompletableFuture<String> name = CompletableFuture.supplyAsync(() -> customers.name(customerId), io);\n    CompletableFuture<Integer> points = CompletableFuture.supplyAsync(() -> loyalty.points(customerId), io);\n    return name\n            .thenCombine(points, (n, p) -> n + \": \" + p + \" points\")   // plain code for the two results\n            .thenCompose(mailer::send);                                 // a call that returns a future\n}",
   "alt": {"lang": "kotlin", "title": "Reminder.kt", "src": "fun sendPointsReminder(customerId: String): CompletableFuture<Void> {\n    val name = CompletableFuture.supplyAsync({ customers.name(customerId) }, io)\n    val points = CompletableFuture.supplyAsync({ loyalty.points(customerId) }, io)\n    return name\n        .thenCombine(points) { n, p -> \"$n: $p points\" }    // plain code for the two results\n        .thenCompose(mailer::send)                         // a call that returns a future\n}"}}
 },
 "recap": [
  "A `CompletableFuture` takes a next step, so no thread waits in `get()` for the result.",
  "`thenApply` is for plain code, `thenCompose` for a step that returns a future, and `thenCombine` for two futures.",
  "Work starts at the call of `supplyAsync`. Start the independent calls first, and then combine them.",
  "With no pool, a task runs on the common pool that the whole JVM shares. Give each call that waits a pool.",
  "A plain step runs on the thread that completes the stage before it, or on the caller if that stage is complete.",
  "Wait one time, at the edge, with `get` and a time limit. A `join()` in a step holds a thread of the pool."
 ],
 "quiz": [
  {"q": "`menu.findAsync(name)` returns `CompletableFuture<Dish>`, and `kitchen.cookAsync(dish)` returns `CompletableFuture<Plate>`. What is the type of `menu.findAsync(name).thenApply(kitchen::cookAsync)`?",
   "options": ["`CompletableFuture<Plate>`",
               "`CompletableFuture<CompletableFuture<Plate>>`",
               "`Plate`, because `thenApply` waits for the two futures and returns the value",
               "No type: the compiler refuses a method that returns a future in `thenApply`"],
   "answer": 1,
   "why": "`thenApply` puts the result of its function into a new future, and this function returns a future. In `StagesDemo`, `join()` on such a result gave a `CompletableFuture` that was not complete. `thenCompose` gives `CompletableFuture<Plate>`."},
  {"q": "`price()` and `rate()` each wait 300 ms for a service. Which version has its result after about 300 ms?",
   "options": ["`supplyAsync(() -> price(), io).thenCompose(p -> supplyAsync(() -> rate(), io).thenApply(p::multiply))`",
               "`supplyAsync(() -> price().multiply(rate()), io)`",
               "`supplyAsync(() -> price(), io).thenApply(p -> p.multiply(rate()))`",
               "`supplyAsync(() -> price(), io).thenCombine(supplyAsync(() -> rate(), io), BigDecimal::multiply)`"],
   "answer": 3,
   "why": "Only the last version calls `supplyAsync` for the two calls before a step runs. Each other version starts `rate()` after `price()` returned. In `CombineDemo`, side by side took 331 to 334 ms, and the chain took 636 to 649 ms."},
  {"q": "The future `f` is already complete. The request thread `http-7` calls `f.thenApply(this::render)`. Which thread runs `render`?",
   "options": ["`http-7`, at once",
               "A thread of the common pool",
               "The thread that completed `f`, when it is free again",
               "A new thread that `thenApply` starts for the step"],
   "answer": 0,
   "why": "When the stage before is complete, a plain `thenApply` runs its function at once, on the thread that calls it. Line 1 of `WhichThreadDemo` printed `main` for this case. Only `thenApplyAsync` gives the step to a pool."},
  {"q": "A service on JDK 25 runs in a container with 2 CPUs. It calls `supplyAsync(() -> slowLookup())` with no pool, 300 times in a second. Where do the lookups run?",
   "options": ["On a new thread for each lookup, with no limit",
               "On the one thread of the common pool",
               "On the threads that call `supplyAsync`",
               "On virtual threads, one for each lookup"],
   "answer": 1,
   "why": "With 2 CPUs, the common pool has one thread. On the test Mac, with this pool size and JDK 25, three calls ran on `ForkJoinPool.commonPool-worker-1`, one after the other. JDK 21 started a new thread for each task. The fix is the same for the two versions: give the call a pool."},
  {"q": "A request handler calls `checkout(cart).get(2, SECONDS)`, and `get` throws `TimeoutException`. The charge step did not start yet. What occurs with the pipeline?",
   "options": ["It stops: the time limit cancels each stage",
               "It runs on, and the charge can still occur",
               "It starts again from the first stage",
               "It fails with `TimeoutException` in each stage"],
   "answer": 1,
   "why": "A time limit on `get()` ends only the wait of the caller. In a test on the test Mac, `get` with a limit of 100 ms threw after 105 ms, and the task ended at 402 ms. \"Callable, Future, cancellation and interruption\" showed the same for a `Future`: the task ran on.",
   "from": "exec-04"}
 ],
 "flashcards": [
  {"front": "`thenApply` or `thenCompose`?", "back": "`thenApply` for plain code (`T -> U`). `thenCompose` for a step that returns a future, so that you get one future."},
  {"front": "What does `a.thenCombine(b, fn)` do?", "back": "It runs `fn` with the two results when `a` and `b` are complete. It starts nothing: `a` and `b` must already run."},
  {"front": "Where does `supplyAsync(task)` run with no pool?", "back": "On `ForkJoinPool.commonPool()`, which the whole JVM shares. On JDK 21, a common pool of one thread meant a new thread for each task."},
  {"front": "Which thread runs a plain `thenApply` step?", "back": "The thread that completes the stage before it, or the caller if that stage is already complete."},
  {"front": "`join()` and `get()` on a future that failed?", "back": "`get()` throws the checked `ExecutionException`, and `join()` the unchecked `CompletionException`. Each has the failure as its cause."},
  {"front": "Why not call `join()` in a step?", "back": "The step holds a pool thread while it waits. If the other task needs the same pool, neither can end."}
 ],
 "terms": [
  {"term": "CompletableFuture", "plain": "A `Future` that takes a next step, and that code can complete with `complete(value)`."},
  {"term": "Stage", "plain": "One future together with the step that completes it."},
  {"term": "thenCompose", "plain": "Adds a step that returns a future, and gives you one future for its result."},
  {"term": "thenCombine", "plain": "Runs one function with the results of two futures when the two are complete."},
  {"term": "Common pool", "plain": "One `ForkJoinPool` for the whole JVM, with one thread fewer than the cores."},
  {"term": "Edge", "plain": "The place where your code gives a result to the outside: a request handler, `main` or a test."}
 ],
 "explain_back": {
  "prompt": "A teammate wrote `supplyAsync(() -> prices.price(cart)).thenCompose(p -> supplyAsync(() -> fx.rate(cur)).thenApply(p::multiply))`. Explain what is slow, what is a risk, and what you change.",
  "answer": "It is slow because the rate call starts in a step, after the price arrived. So the time is the sum of the two calls, and not the longer one. I start the two calls with `supplyAsync` first, and combine them with `thenCombine`. The risk is that no `supplyAsync` has a pool. Two calls that wait run on the common pool, which the whole JVM shares, and which has one thread fewer than the cores. Under load, they hold its threads, and each parallel stream waits. I give the two calls a pool that is made for calls that wait."
 },
 "deeper": {
  "minutes": 8,
  "body": "A future keeps the steps that you add in a stack. The thread that completes the future takes them from the top, so the step that you added last runs first. In a test on the test Mac, one future got a slow step of 300 ms and then a fast step. The fast step ran at 103 ms, and the slow step ended at 414 ms. With the fast step added first, the slow step ran first, and the fast step ran at 412 ms. So one slow plain step can delay each other plain step of the same future.\n\n`cancel(true)` does not interrupt the task of a `CompletableFuture`: the API page says that the parameter has no effect. In a test, a `Future` from `submit` and a `CompletableFuture` each had a task of 400 ms, and `cancel(true)` came at 100 ms. The task of the `Future` got an interrupt at 112 ms. The task of the `CompletableFuture` ran to its end at 402 ms, and `isCancelled()` was `true`.\n\n`thenCombine` waits for its two futures, also when one of them fails early. In a test, the rate call threw after 100 ms, and the price call took 300 ms. The combined future failed after 303 ms, and the price call ran to its end.\n\n`CompletableFuture` has two interfaces. `Future` has `get` and `cancel`. `CompletionStage` has the `then` methods, and no method that completes the future or waits for it. A caller can change a `CompletableFuture` that you return: in a test, `obtrudeValue` changed the result of a complete future. `minimalCompletionStage()` gives a view that the caller cannot complete. In the test, `complete` and `join` on that view threw `UnsupportedOperationException`."
 },
 "sources": [
  {"title": "CompletableFuture (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CompletableFuture.html"},
  {"title": "CompletableFuture (Java SE 21 API): a new thread for each task when the common pool has one thread", "url": "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/CompletableFuture.html"},
  {"title": "CompletionStage (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/CompletionStage.html"},
  {"title": "ForkJoinPool (Java SE 25 API): the common pool", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ForkJoinPool.html"},
  {"title": "HttpClient.sendAsync (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.net.http/java/net/http/HttpClient.html"}
 ]
}
out = ROOT / "content/lessons/exec-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
